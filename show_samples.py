"""
Create a visual sample of the final analytical table.
"""
import pandas as pd

df = pd.read_csv('customer_reviews_repurchase.csv')

print("=" * 80)
print("FINAL ANALYTICAL TABLE - SAMPLE DATA")
print("=" * 80)
print(f"\nTotal Records: {len(df):,}")
print(f"Repurchase Rate: {df['repurchased'].mean()*100:.2f}%")
print(f"Average Review Score: {df['review_score'].mean():.2f}/5.0")

print("\n" + "=" * 80)
print("SAMPLE: 5 Customers Who Repurchased")
print("=" * 80)

repurchased = df[df['repurchased'] == 1].sample(5, random_state=42)

for idx, (i, row) in enumerate(repurchased.iterrows(), 1):
    print(f"\n{'=' * 80}")
    print(f"Customer #{idx} - REPURCHASED ✓")
    print("=" * 80)
    print(f"Customer ID: {row['customer_unique_id']}")
    print(f"Total Orders: {row['total_orders']}")
    print(f"Review Score: {'⭐' * row['review_score']} ({row['review_score']}/5)")
    print(f"Review Date: {row['review_date']}")
    print(f"\nReview Text:")
    print(f"  \"{row['review_text'][:200]}...\"")

print("\n" + "=" * 80)
print("SAMPLE: 5 Customers Who Did NOT Repurchase")
print("=" * 80)

not_repurchased = df[df['repurchased'] == 0].sample(5, random_state=42)

for idx, (i, row) in enumerate(not_repurchased.iterrows(), 1):
    print(f"\n{'=' * 80}")
    print(f"Customer #{idx} - DID NOT REPURCHASE")
    print("=" * 80)
    print(f"Customer ID: {row['customer_unique_id']}")
    print(f"Total Orders: {row['total_orders']}")
    print(f"Review Score: {'⭐' * row['review_score']} ({row['review_score']}/5)")
    print(f"Review Date: {row['review_date']}")
    print(f"\nReview Text:")
    print(f"  \"{row['review_text'][:200]}...\"")

print("\n" + "=" * 80)
print("Data is ready for linguistic analysis and predictive modeling!")
print("=" * 80)
