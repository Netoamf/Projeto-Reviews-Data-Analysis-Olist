"""
Master pipeline script to execute the complete SQL data modeling workflow.

This script orchestrates:
1. CSV ingestion into SQLite
2. SQL transformations (all etapas)
3. Export final table to CSV
"""

import sqlite3
import subprocess
import sys
from pathlib import Path

# Configuration
DB_PATH = Path("olist_analytics.db")
SQL_SCRIPT = Path("create_analytical_table.sql")

def run_step(step_name, command, shell=False):
    """Execute a pipeline step with error handling."""
    print("\n" + "=" * 70)
    print(f"STEP: {step_name}")
    print("=" * 70)
    
    try:
        if shell:
            result = subprocess.run(
                command,
                shell=True,
                check=True,
                capture_output=False,
                text=True
            )
        else:
            result = subprocess.run(
                command,
                check=True,
                capture_output=False,
                text=True
            )
        
        print(f"\n✓ {step_name} completed successfully")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"\n✗ {step_name} failed with error:")
        print(f"  {e}")
        return False

def execute_sql_script(db_path, sql_script_path):
    """Execute SQL script on SQLite database."""
    print("\n" + "=" * 70)
    print("STEP: Running SQL Transformation Pipeline")
    print("=" * 70)
    
    if not db_path.exists():
        print(f"Error: Database '{db_path}' not found!")
        return False
    
    if not sql_script_path.exists():
        print(f"Error: SQL script '{sql_script_path}' not found!")
        return False
    
    print(f"\nDatabase: {db_path}")
    print(f"SQL Script: {sql_script_path}")
    
    try:
        # Read SQL script
        with open(sql_script_path, 'r', encoding='utf-8') as f:
            sql_script = f.read()
        
        # Connect and execute
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Split into individual statements and execute
        # (SQLite doesn't support executescript with output well)
        statements = sql_script.split(';')
        
        for i, statement in enumerate(statements):
            statement = statement.strip()
            if not statement:
                continue
            
            try:
                cursor.execute(statement)
                
                # If it's a SELECT statement, print results
                if statement.upper().strip().startswith('SELECT'):
                    results = cursor.fetchall()
                    if results:
                        print("\n" + "-" * 60)
                        # Print column names if available
                        if cursor.description:
                            cols = [desc[0] for desc in cursor.description]
                            print(" | ".join(cols))
                            print("-" * 60)
                        
                        # Print rows
                        for row in results:
                            print(" | ".join(str(val) for val in row))
                
            except sqlite3.Error as e:
                # Some statements might fail (like DROP TABLE if not exists), that's ok
                if "no such table" not in str(e).lower():
                    print(f"Warning on statement {i}: {e}")
        
        conn.commit()
        conn.close()
        
        print(f"\n✓ SQL transformation pipeline completed successfully")
        return True
        
    except Exception as e:
        print(f"\n✗ SQL execution failed: {e}")
        return False

def main():
    """Run complete pipeline."""
    print("=" * 70)
    print("SQL DATA MODELING PIPELINE: Reviews e Recompra")
    print("=" * 70)
    print("\nThis pipeline will:")
    print("  1. Load CSV files into SQLite database")
    print("  2. Execute SQL transformations (Etapas 1-5)")
    print("  3. Export final analytical table to CSV")
    print("\n" + "=" * 70)
    
    # Step 1: Load CSV data
    success = run_step(
        "1. CSV Ingestion",
        [sys.executable, "load_csv_to_sqlite.py"]
    )
    
    if not success:
        print("\n✗ Pipeline failed at CSV ingestion")
        sys.exit(1)
    
    # Step 2: Run SQL transformations
    success = execute_sql_script(DB_PATH, SQL_SCRIPT)
    
    if not success:
        print("\n✗ Pipeline failed at SQL transformations")
        sys.exit(1)
    
    # Step 3: Export final table
    success = run_step(
        "3. Export to CSV",
        [sys.executable, "export_final_table.py"]
    )
    
    if not success:
        print("\n✗ Pipeline failed at export")
        sys.exit(1)
    
    # Pipeline complete
    print("\n" + "=" * 70)
    print("✓ PIPELINE COMPLETE!")
    print("=" * 70)
    print("\nOutput files:")
    print(f"  - Database: {DB_PATH.absolute()}")
    print(f"  - Final CSV: customer_reviews_repurchase.csv")
    print("\nNext steps:")
    print("  - Use customer_reviews_repurchase.csv for analysis in Python")
    print("  - Explore linguistic features of review_text")
    print("  - Build predictive models for repurchase behavior")
    print("=" * 70)

if __name__ == "__main__":
    main()
