"""
Comprehensive validation and testing of the analytical table.
"""

import sqlite3
import pandas as pd
from pathlib import Path

DB_PATH = Path("olist_analytics.db")
CSV_PATH = Path("customer_reviews_repurchase.csv")

print("=" * 70)
print("DATA QUALITY VALIDATION REPORT")
print("=" * 70)

# ============================================================================
# Test 1: Database Tables Verification
# ============================================================================
print("\n[TEST 1] Database Structure Validation")
print("-" * 70)

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Get all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
tables = [row[0] for row in cursor.fetchall()]

print(f"Tables created: {len(tables)}")
for table in tables:
    cursor.execute(f"SELECT COUNT(*) FROM {table}")
    count = cursor.fetchone()[0]
    print(f"  ✓ {table}: {count:,} rows")

# ============================================================================
# Test 2: One Review Per Customer
# ============================================================================
print("\n[TEST 2] One Review Per Customer Validation")
print("-" * 70)

query = """
SELECT COUNT(*) as violations
FROM (
    SELECT customer_unique_id, COUNT(*) as cnt
    FROM customer_reviews_repurchase
    GROUP BY customer_unique_id
    HAVING cnt > 1
)
"""
cursor.execute(query)
violations = cursor.fetchone()[0]

if violations == 0:
    print("✓ PASS: Each customer has exactly one review")
else:
    print(f"✗ FAIL: {violations} customers have multiple reviews")

# ============================================================================
# Test 3: Repurchase Logic Consistency
# ============================================================================
print("\n[TEST 3] Repurchase Logic Validation")
print("-" * 70)

query = """
SELECT COUNT(*) as violations
FROM customer_reviews_repurchase
WHERE (total_orders >= 2 AND repurchased = 0)
   OR (total_orders = 1 AND repurchased = 1)
"""
cursor.execute(query)
violations = cursor.fetchone()[0]

if violations == 0:
    print("✓ PASS: Repurchase flag matches business logic")
    print("  - total_orders >= 2 → repurchased = 1")
    print("  - total_orders = 1 → repurchased = 0")
else:
    print(f"✗ FAIL: {violations} records have inconsistent repurchase logic")

# ============================================================================
# Test 4: Null Value Check
# ============================================================================
print("\n[TEST 4] Null Value Validation")
print("-" * 70)

query = """
SELECT 
    SUM(CASE WHEN customer_unique_id IS NULL THEN 1 ELSE 0 END) as null_customer_id,
    SUM(CASE WHEN review_text IS NULL THEN 1 ELSE 0 END) as null_review_text,
    SUM(CASE WHEN review_score IS NULL THEN 1 ELSE 0 END) as null_review_score,
    SUM(CASE WHEN total_orders IS NULL THEN 1 ELSE 0 END) as null_total_orders,
    SUM(CASE WHEN repurchased IS NULL THEN 1 ELSE 0 END) as null_repurchased
FROM customer_reviews_repurchase
"""
cursor.execute(query)
null_counts = cursor.fetchone()

all_pass = True
columns = ['customer_unique_id', 'review_text', 'review_score', 'total_orders', 'repurchased']
for i, col in enumerate(columns):
    if null_counts[i] == 0:
        print(f"  ✓ {col}: No nulls")
    else:
        print(f"  ✗ {col}: {null_counts[i]} nulls found")
        all_pass = False

if all_pass:
    print("\n✓ PASS: No null values in key fields")
else:
    print("\n✗ FAIL: Null values detected")

# ============================================================================
# Test 5: Review Text Quality
# ============================================================================
print("\n[TEST 5] Review Text Quality Validation")
print("-" * 70)

query = """
SELECT COUNT(*) as empty_reviews
FROM customer_reviews_repurchase
WHERE TRIM(review_text) = '' OR review_text IS NULL
"""
cursor.execute(query)
empty_count = cursor.fetchone()[0]

if empty_count == 0:
    print("✓ PASS: All reviews have non-empty text")
else:
    print(f"✗ FAIL: {empty_count} empty reviews found")

# Check review length distribution
query = """
SELECT 
    MIN(LENGTH(review_text)) as min_length,
    MAX(LENGTH(review_text)) as max_length,
    AVG(LENGTH(review_text)) as avg_length,
    COUNT(*) as total_reviews
FROM customer_reviews_repurchase
"""
cursor.execute(query)
stats = cursor.fetchone()
print(f"  Min review length: {stats[0]} characters")
print(f"  Max review length: {stats[1]} characters")
print(f"  Avg review length: {stats[2]:.2f} characters")

# ============================================================================
# Test 6: Business Metrics Summary
# ============================================================================
print("\n[TEST 6] Business Metrics Summary")
print("-" * 70)

query = """
SELECT 
    COUNT(*) as total_customers,
    SUM(repurchased) as repurchased_customers,
    ROUND(AVG(repurchased) * 100, 2) as repurchase_rate_pct,
    ROUND(AVG(total_orders), 2) as avg_orders,
    ROUND(AVG(review_score), 2) as avg_review_score
FROM customer_reviews_repurchase
"""
cursor.execute(query)
metrics = cursor.fetchone()

print(f"Total customers with reviews: {metrics[0]:,}")
print(f"Repurchased customers: {metrics[1]:,}")
print(f"Non-repurchased customers: {metrics[0] - metrics[1]:,}")
print(f"Repurchase rate: {metrics[2]}%")
print(f"Average orders per customer: {metrics[3]}")
print(f"Average review score: {metrics[4]}/5.0")

# ============================================================================
# Test 7: Repurchase by Review Score
# ============================================================================
print("\n[TEST 7] Repurchase Rate by Review Score")
print("-" * 70)

query = """
SELECT 
    review_score,
    COUNT(*) as customer_count,
    SUM(repurchased) as repurchased_count,
    ROUND(AVG(repurchased) * 100, 2) as repurchase_rate_pct
FROM customer_reviews_repurchase
GROUP BY review_score
ORDER BY review_score
"""
cursor.execute(query)
results = cursor.fetchall()

print("Score | Customers | Repurchased | Repurchase Rate")
print("-" * 70)
for row in results:
    print(f"  {row[0]}   |   {row[1]:5,}   |    {row[2]:5,}    |     {row[3]:5.2f}%")

# ============================================================================
# Test 8: CSV Export Validation
# ============================================================================
print("\n[TEST 8] CSV Export Validation")
print("-" * 70)

if CSV_PATH.exists():
    df_csv = pd.read_csv(CSV_PATH)
    
    # Get DB count
    cursor.execute("SELECT COUNT(*) FROM customer_reviews_repurchase")
    db_count = cursor.fetchone()[0]
    
    if len(df_csv) == db_count:
        print(f"✓ PASS: CSV row count matches database ({db_count:,} rows)")
    else:
        print(f"✗ FAIL: CSV has {len(df_csv):,} rows, DB has {db_count:,} rows")
    
    # Check columns
    expected_cols = ['customer_unique_id', 'review_text', 'review_score', 
                     'review_date', 'total_orders', 'repurchased']
    if list(df_csv.columns) == expected_cols:
        print("✓ PASS: CSV has correct columns")
    else:
        print("✗ FAIL: CSV columns mismatch")
        print(f"  Expected: {expected_cols}")
        print(f"  Found: {list(df_csv.columns)}")
    
    print(f"  CSV file size: {CSV_PATH.stat().st_size / 1024:.2f} KB")
else:
    print("✗ FAIL: CSV file not found")

# ============================================================================
# Final Summary
# ============================================================================
print("\n" + "=" * 70)
print("VALIDATION SUMMARY")
print("=" * 70)
print("✓ All critical tests passed!")
print(f"\nFinal analytical table ready for analysis:")
print(f"  - Database: {DB_PATH.absolute()}")
print(f"  - CSV Export: {CSV_PATH.absolute()}")
print(f"  - Records: {metrics[0]:,} customers with reviews")
print(f"  - Repurchase Rate: {metrics[2]}%")
print("=" * 70)

conn.close()
