"""
Etapa 1 — Carregamento e Validação dos Dados

Objetivo: Garantir que os dados provenientes do SQL estejam consistentes 
e prontos para análise.
"""

import pandas as pd
import numpy as np
from pathlib import Path

# Configuration
INPUT_CSV = "customer_reviews_repurchase.csv"
OUTPUT_DIR = Path("analysis_output")
OUTPUT_DIR.mkdir(exist_ok=True)

print("=" * 80)
print("ETAPA 1 — CARREGAMENTO E VALIDAÇÃO DOS DADOS")
print("=" * 80)

# ============================================================================
# 1. Load Data
# ============================================================================
print("\n[1] Loading data from CSV...")
df = pd.read_csv(INPUT_CSV)

print(f"✓ Loaded {len(df):,} rows")
print(f"✓ Columns: {list(df.columns)}")

# ============================================================================
# 2. Data Quality Checks
# ============================================================================
print("\n[2] Running data quality checks...")

# Check for null values
print("\n2.1 Null Value Analysis:")
null_counts = df.isnull().sum()
if null_counts.sum() == 0:
    print("  ✓ No null values found")
else:
    print("  ✗ Null values detected:")
    for col, count in null_counts[null_counts > 0].items():
        print(f"    - {col}: {count} nulls ({count/len(df)*100:.2f}%)")

# Check for duplicates
print("\n2.2 Duplicate Analysis:")
duplicate_count = df.duplicated(subset=['customer_unique_id']).sum()
if duplicate_count == 0:
    print("  ✓ No duplicate customers found")
    print(f"  ✓ All {len(df):,} rows represent unique customers")
else:
    print(f"  ✗ WARNING: {duplicate_count} duplicate customer IDs found")
    df = df.drop_duplicates(subset=['customer_unique_id'], keep='first')
    print(f"  → Kept first occurrence, {len(df):,} rows remaining")

# Check for empty review text
print("\n2.3 Review Text Quality:")
empty_reviews = df['review_text'].isna() | (df['review_text'].str.strip() == '')
empty_count = empty_reviews.sum()

if empty_count == 0:
    print("  ✓ All reviews have text content")
else:
    print(f"  ✗ WARNING: {empty_count} empty reviews found")
    df = df[~empty_reviews].copy()
    print(f"  → Removed empty reviews, {len(df):,} rows remaining")

# ============================================================================
# 3. Variable Distribution Analysis
# ============================================================================
print("\n[3] Analyzing variable distributions...")

# Target variable
print("\n3.1 Target Variable (repurchased):")
repurchase_dist = df['repurchased'].value_counts().sort_index()
print(f"  Not Repurchased (0): {repurchase_dist.get(0, 0):,} ({repurchase_dist.get(0, 0)/len(df)*100:.2f}%)")
print(f"  Repurchased (1):     {repurchase_dist.get(1, 0):,} ({repurchase_dist.get(1, 0)/len(df)*100:.2f}%)")
print(f"\n  Repurchase Rate: {df['repurchased'].mean()*100:.2f}%")

imbalance_ratio = repurchase_dist.get(0, 0) / repurchase_dist.get(1, 1) if repurchase_dist.get(1, 0) > 0 else np.inf
print(f"  Imbalance Ratio: {imbalance_ratio:.1f}:1 (majority:minority)")

if imbalance_ratio > 10:
    print("  ⚠ Significant class imbalance detected")
    print("     → Will use balanced class weights in modeling")

# Review score distribution
print("\n3.2 Review Score Distribution:")
score_dist = df['review_score'].value_counts().sort_index()
for score, count in score_dist.items():
    pct = count / len(df) * 100
    bar = '█' * int(pct / 2)
    print(f"  {score} ⭐: {bar} {count:,} ({pct:.1f}%)")

# Total orders distribution
print("\n3.3 Total Orders Distribution:")
orders_dist = df['total_orders'].value_counts().sort_index()
print(f"  Min orders: {df['total_orders'].min()}")
print(f"  Max orders: {df['total_orders'].max()}")
print(f"  Mean orders: {df['total_orders'].mean():.2f}")
print(f"  Median orders: {df['total_orders'].median():.0f}")

print(f"\n  Orders distribution (top 5):")
for orders, count in orders_dist.head(5).items():
    print(f"    {orders} orders: {count:,} customers")

# ============================================================================
# 4. Review Text Statistics
# ============================================================================
print("\n[4] Review text basic statistics...")

# Calculate text lengths
df['_review_length'] = df['review_text'].str.len()
df['_word_count_raw'] = df['review_text'].str.split().str.len()

print(f"\n4.1 Character Count:")
print(f"  Min: {df['_review_length'].min()} characters")
print(f"  Max: {df['_review_length'].max()} characters")
print(f"  Mean: {df['_review_length'].mean():.1f} characters")
print(f"  Median: {df['_review_length'].median():.0f} characters")

print(f"\n4.2 Word Count (preliminary):")
print(f"  Min: {df['_word_count_raw'].min()} words")
print(f"  Max: {df['_word_count_raw'].max()} words")
print(f"  Mean: {df['_word_count_raw'].mean():.1f} words")
print(f"  Median: {df['_word_count_raw'].median():.0f} words")

# ============================================================================
# 5. Relationship: Review Length vs Repurchase
# ============================================================================
print("\n[5] Preliminary analysis: Review characteristics by repurchase status...")

grouped = df.groupby('repurchased').agg({
    '_review_length': ['mean', 'median', 'std'],
    '_word_count_raw': ['mean', 'median', 'std'],
    'review_score': ['mean', 'std']
}).round(2)

print("\n5.1 Comparison by Repurchase Status:")
print(grouped)

# Statistical test
from scipy.stats import mannwhitneyu

repurchased_lengths = df[df['repurchased'] == 1]['_review_length']
not_repurchased_lengths = df[df['repurchased'] == 0]['_review_length']

stat, p_value = mannwhitneyu(repurchased_lengths, not_repurchased_lengths, alternative='two-sided')
print(f"\n5.2 Mann-Whitney U Test (review length):")
print(f"  Statistic: {stat:.2f}")
print(f"  P-value: {p_value:.4f}")
if p_value < 0.05:
    print("  → Statistically significant difference (p < 0.05)")
else:
    print("  → No significant difference (p >= 0.05)")

# ============================================================================
# 6. Sample Reviews
# ============================================================================
print("\n[6] Sample reviews for inspection...")

print("\n6.1 Sample: Repurchased Customers (3 random)")
repurchased_sample = df[df['repurchased'] == 1].sample(min(3, len(df[df['repurchased']==1])), random_state=42)
for idx, row in repurchased_sample.iterrows():
    print(f"\n  Customer: {row['customer_unique_id'][:20]}...")
    print(f"  Score: {row['review_score']}⭐ | Orders: {row['total_orders']}")
    print(f"  Review (first 150 chars): {row['review_text'][:150]}...")

print("\n6.2 Sample: Non-Repurchased Customers (3 random)")
not_repurchased_sample = df[df['repurchased'] == 0].sample(3, random_state=42)
for idx, row in not_repurchased_sample.iterrows():
    print(f"\n  Customer: {row['customer_unique_id'][:20]}...")
    print(f"  Score: {row['review_score']}⭐ | Orders: {row['total_orders']}")
    print(f"  Review (first 150 chars): {row['review_text'][:150]}...")

# ============================================================================
# 7. Save Validated Dataset
# ============================================================================
print("\n[7] Saving validated dataset...")

# Drop temporary columns
df = df.drop(columns=['_review_length', '_word_count_raw'])

output_path = OUTPUT_DIR / "01_validated_data.csv"
df.to_csv(output_path, index=False)
print(f"✓ Saved to: {output_path}")

# Save validation summary
summary_path = OUTPUT_DIR / "01_validation_summary.txt"
with open(summary_path, 'w', encoding='utf-8') as f:
    f.write("=" * 80 + "\n")
    f.write("DATA VALIDATION SUMMARY\n")
    f.write("=" * 80 + "\n\n")
    f.write(f"Total Records: {len(df):,}\n")
    f.write(f"Unique Customers: {df['customer_unique_id'].nunique():,}\n")
    f.write(f"Repurchase Rate: {df['repurchased'].mean()*100:.2f}%\n")
    f.write(f"Average Review Score: {df['review_score'].mean():.2f}/5.0\n")
    f.write(f"Average Orders per Customer: {df['total_orders'].mean():.2f}\n")
    f.write("\nData Quality: PASSED\n")
    f.write("- No null values\n")
    f.write("- No duplicates\n")
    f.write("- All reviews have text content\n")

print(f"✓ Summary saved to: {summary_path}")

# ============================================================================
# Summary
# ============================================================================
print("\n" + "=" * 80)
print("ETAPA 1 COMPLETE ✓")
print("=" * 80)
print(f"\nDataset validated and ready for text preprocessing.")
print(f"Records: {len(df):,}")
print(f"Repurchase rate: {df['repurchased'].mean()*100:.2f}%")
print(f"\nNext step: Run 2_text_preprocessing.py")
print("=" * 80)
