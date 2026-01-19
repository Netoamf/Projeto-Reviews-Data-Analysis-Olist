"""
Load CSV files from Olist dataset into SQLite database.

This script handles:
- Creating staging tables with appropriate schema
- Importing CSV data with proper encoding and null handling
- Basic data quality checks
"""

import sqlite3
import pandas as pd
from pathlib import Path
import sys

# Configuration
DATA_DIR = Path("data")
DB_PATH = Path("olist_analytics.db")

# CSV file mapping to table names
CSV_FILES = {
    "olist_customers_dataset.csv": "stg_customers",
    "olist_orders_dataset.csv": "stg_orders",
    "olist_order_reviews_dataset.csv": "stg_order_reviews",
    "olist_order_items_dataset.csv": "stg_order_items",
    "olist_order_payments_dataset.csv": "stg_order_payments",
    "olist_products_dataset.csv": "stg_products",
    "olist_sellers_dataset.csv": "stg_sellers",
    "olist_geolocation_dataset.csv": "stg_geolocation",
    "product_category_name_translation.csv": "stg_product_category_translation"
}

def create_database_connection():
    """Create SQLite database connection."""
    print(f"Creating database: {DB_PATH}")
    conn = sqlite3.connect(DB_PATH)
    return conn

def import_csv_to_table(csv_path, table_name, conn):
    """Import a single CSV file to SQLite table."""
    print(f"\nImporting {csv_path.name} -> {table_name}")
    
    try:
        # Read CSV with proper encoding and handle nulls
        df = pd.read_csv(
            csv_path,
            encoding='utf-8',
            low_memory=False,
            na_values=['', 'NA', 'NULL', 'null', 'NaN']
        )
        
        # Print info
        print(f"  Rows: {len(df):,}")
        print(f"  Columns: {len(df.columns)}")
        
        # Import to SQLite
        df.to_sql(
            table_name,
            conn,
            if_exists='replace',
            index=False,
            chunksize=10000
        )
        
        print(f"  ✓ Successfully imported to {table_name}")
        
        # Verify import
        cursor = conn.cursor()
        cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
        count = cursor.fetchone()[0]
        print(f"  ✓ Verified {count:,} rows in database")
        
        return True
        
    except Exception as e:
        print(f"  ✗ Error importing {csv_path.name}: {e}")
        return False

def main():
    """Main execution function."""
    print("=" * 60)
    print("Olist Dataset → SQLite Database Import")
    print("=" * 60)
    
    # Check data directory exists
    if not DATA_DIR.exists():
        print(f"Error: Data directory '{DATA_DIR}' not found!")
        sys.exit(1)
    
    # Create database connection
    conn = create_database_connection()
    
    # Import each CSV file
    success_count = 0
    failed_count = 0
    
    for csv_file, table_name in CSV_FILES.items():
        csv_path = DATA_DIR / csv_file
        
        if not csv_path.exists():
            print(f"\n⚠ Warning: {csv_file} not found, skipping...")
            failed_count += 1
            continue
        
        if import_csv_to_table(csv_path, table_name, conn):
            success_count += 1
        else:
            failed_count += 1
    
    # Summary
    print("\n" + "=" * 60)
    print("Import Summary")
    print("=" * 60)
    print(f"Successfully imported: {success_count}/{len(CSV_FILES)} tables")
    if failed_count > 0:
        print(f"Failed/Skipped: {failed_count}")
    
    # List all tables
    print("\nTables in database:")
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
    for row in cursor.fetchall():
        cursor.execute(f"SELECT COUNT(*) FROM {row[0]}")
        count = cursor.fetchone()[0]
        print(f"  - {row[0]}: {count:,} rows")
    
    conn.close()
    print(f"\n✓ Database saved to: {DB_PATH.absolute()}")
    print("=" * 60)

if __name__ == "__main__":
    main()
