"""
Export final analytical table from SQLite to CSV for Python analysis.

This script:
- Connects to the SQLite database
- Exports customer_reviews_repurchase table to CSV
- Prints summary statistics
"""

import sqlite3
import pandas as pd
from pathlib import Path
import sys

# Configuration
DB_PATH = Path("olist_analytics.db")
OUTPUT_CSV = Path("customer_reviews_repurchase.csv")
TABLE_NAME = "customer_reviews_repurchase"

def export_table_to_csv():
    """Export analytical table to CSV."""
    print("=" * 60)
    print("Exporting Analytical Table to CSV")
    print("=" * 60)
    
    # Check database exists
    if not DB_PATH.exists():
        print(f"Error: Database '{DB_PATH}' not found!")
        print("Please run load_csv_to_sqlite.py first.")
        sys.exit(1)
    
    # Connect to database
    print(f"\nConnecting to: {DB_PATH}")
    conn = sqlite3.connect(DB_PATH)
    
    try:
        # Check if table exists
        cursor = conn.cursor()
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
            (TABLE_NAME,)
        )
        
        if not cursor.fetchone():
            print(f"Error: Table '{TABLE_NAME}' not found in database!")
            print("Please run the SQL transformation pipeline first.")
            sys.exit(1)
        
        # Load table into DataFrame
        print(f"\nReading table: {TABLE_NAME}")
        df = pd.read_sql_query(f"SELECT * FROM {TABLE_NAME}", conn)
        
        # Print summary
        print(f"\n{'=' * 60}")
        print("Table Summary")
        print("=" * 60)
        print(f"Total rows: {len(df):,}")
        print(f"Total columns: {len(df.columns)}")
        print(f"\nColumns:")
        for col in df.columns:
            print(f"  - {col}")
        
        print(f"\n{'=' * 60}")
        print("Data Quality Check")
        print("=" * 60)
        print(f"Null values per column:")
        for col in df.columns:
            null_count = df[col].isnull().sum()
            if null_count > 0:
                print(f"  - {col}: {null_count:,} nulls")
            else:
                print(f"  - {col}: ✓ No nulls")
        
        # Business metrics
        print(f"\n{'=' * 60}")
        print("Business Metrics")
        print("=" * 60)
        
        repurchase_rate = df['repurchased'].mean() * 100
        print(f"Repurchase Rate: {repurchase_rate:.2f}%")
        print(f"Customers with Repurchase: {df['repurchased'].sum():,}")
        print(f"Customers without Repurchase: {(df['repurchased'] == 0).sum():,}")
        
        print(f"\nAverage Review Score: {df['review_score'].mean():.2f}")
        print(f"Average Orders per Customer: {df['total_orders'].mean():.2f}")
        
        print(f"\nReview Text Statistics:")
        df['review_length'] = df['review_text'].str.len()
        print(f"  Min length: {df['review_length'].min()} characters")
        print(f"  Max length: {df['review_length'].max()} characters")
        print(f"  Avg length: {df['review_length'].mean():.2f} characters")
        
        # Export to CSV
        print(f"\n{'=' * 60}")
        print("Exporting to CSV")
        print("=" * 60)
        
        df.to_csv(OUTPUT_CSV, index=False, encoding='utf-8')
        
        print(f"✓ Successfully exported to: {OUTPUT_CSV.absolute()}")
        print(f"  File size: {OUTPUT_CSV.stat().st_size / 1024:.2f} KB")
        
        # Sample rows
        print(f"\n{'=' * 60}")
        print("Sample Rows (first 3)")
        print("=" * 60)
        
        for idx, row in df.head(3).iterrows():
            print(f"\nCustomer {idx + 1}:")
            print(f"  ID: {row['customer_unique_id']}")
            print(f"  Review Score: {row['review_score']}/5")
            print(f"  Total Orders: {row['total_orders']}")
            print(f"  Repurchased: {'Yes' if row['repurchased'] else 'No'}")
            print(f"  Review (first 100 chars): {row['review_text'][:100]}...")
        
    except Exception as e:
        print(f"\n✗ Error during export: {e}")
        sys.exit(1)
    
    finally:
        conn.close()
    
    print(f"\n{'=' * 60}")
    print("✓ Export Complete!")
    print("=" * 60)

if __name__ == "__main__":
    export_table_to_csv()
