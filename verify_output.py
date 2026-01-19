import pandas as pd

df = pd.read_csv('customer_reviews_repurchase.csv')
print(f'Total Rows: {len(df):,}')
print(f'Columns: {list(df.columns)}')
print(f'\nRepurchase Rate: {df["repurchased"].mean()*100:.2f}%')
print(f'Repurchased Customers: {df["repurchased"].sum():,}')
print(f'Non-repurchased Customers: {(df["repurchased"]==0).sum():,}')
print(f'\nAverage Review Score: {df["review_score"].mean():.2f}')
print(f'Average Orders per Customer: {df["total_orders"].mean():.2f}')

print('\n' + '='*60)
print('Sample Data (first 3 rows):')
print('='*60)
for idx, row in df.head(3).iterrows():
    print(f"\nRow {idx+1}:")
    print(f"  Customer ID: {row['customer_unique_id']}")
    print(f"  Review Score: {row['review_score']}")
    print(f"  Total Orders: {row['total_orders']}")
    print(f"  Repurchased: {row['repurchased']}")
    print(f"  Review Text (first 100 chars): {str(row['review_text'])[:100]}...")
