"""
Etapa 2 — Limpeza e Pré-processamento Textual

Objetivo: Preparar o texto dos reviews para extração de features linguísticas,
mantendo estrutura e elementos relevantes para interpretabilidade.
"""

import pandas as pd
import re
from pathlib import Path

# Configuration
INPUT_DIR = Path("analysis_output")
INPUT_CSV = INPUT_DIR / "01_validated_data.csv"
OUTPUT_DIR = Path("analysis_output")

print("=" * 80)
print("ETAPA 2 — LIMPEZA E PRÉ-PROCESSAMENTO TEXTUAL")
print("=" * 80)

# ============================================================================
# 1. Load Validated Data
# ============================================================================
print("\n[1] Loading validated data...")
df = pd.read_csv(INPUT_CSV)
print(f"✓ Loaded {len(df):,} rows")

# ============================================================================
# 2. Text Cleaning Functions
# ============================================================================
print("\n[2] Defining text cleaning functions...")

def remove_urls(text):
    """Remove URLs from text."""
    url_pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
    return re.sub(url_pattern, '', text)

def remove_emails(text):
    """Remove email addresses from text."""
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    return re.sub(email_pattern, '', text)

def normalize_whitespace(text):
    """Normalize excessive whitespace."""
    # Replace multiple spaces with single space
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def remove_excessive_punctuation(text):
    """Remove excessive repeated punctuation but keep single instances."""
    # Replace 3+ repeated punctuation with 2 (e.g., "!!!" -> "!!")
    text = re.sub(r'([!?.]){3,}', r'\1\1', text)
    return text

def preprocess_text(text):
    """
    Main preprocessing function.
    
    Strategy: MINIMAL preprocessing to preserve interpretability
    - Remove URLs and emails (noise)
    - Normalize whitespace
    - Convert to lowercase for consistency
    - Preserve punctuation (for sentence detection and emphasis analysis)
    - Preserve accents (é, ã, ç for Portuguese)
    """
    if pd.isna(text):
        return ""
    
    text = str(text)
    
    # Remove URLs and emails
    text = remove_urls(text)
    text = remove_emails(text)
    
    # Normalize whitespace
    text = normalize_whitespace(text)
    
    # Remove excessive punctuation
    text = remove_excessive_punctuation(text)
    
    # Convert to lowercase (for consistency, but preserve structure)
    text_lower = text.lower()
    
    return text_lower

print("✓ Cleaning functions defined")

# ============================================================================
# 3. Apply Preprocessing
# ==================================================================== ========
print("\n[3] Applying preprocessing to all reviews...")

# Keep original text for reference
df['review_text_original'] = df['review_text']

# Apply preprocessing
df['review_text_clean'] = df['review_text'].apply(preprocess_text)

# Count how many reviews changed
changed_count = (df['review_text'] != df['review_text_clean']).sum()
print(f"✓ Processed {len(df):,} reviews")
print(f"  {changed_count:,} reviews were modified ({changed_count/len(df)*100:.1f}%)")

# ============================================================================
# 4. Basic Text Statistics (After Cleaning)
# ============================================================================
print("\n[4] Text statistics after cleaning...")

df['char_count'] = df['review_text_clean'].str.len()
df['word_count_preliminary'] = df['review_text_clean'].str.split().str.len()

print(f"\n4.1 Character Count:")
print(f"  Mean: {df['char_count'].mean():.1f} (before: {df['review_text_original'].str.len().mean():.1f})")
print(f"  Median: {df['char_count'].median():.0f}")

print(f"\n4.2 Word Count (preliminary):")
print(f"  Mean: {df['word_count_preliminary'].mean():.1f}")
print(f"  Median: {df['word_count_preliminary'].median():.0f}")

# ============================================================================
# 5. Preserve Important Structural Elements for Feature Extraction
# ============================================================================
print("\n[5] Identifying structural elements to preserve...")

# Count punctuation before cleaning (for features)
df['exclamation_count'] = df['review_text_original'].str.count('!')
df['question_count'] = df['review_text_original'].str.count(r'\?')
df['period_count'] = df['review_text_original'].str.count(r'\.')

# Count uppercase words (emphasis indicator)
df['uppercase_word_count'] = df['review_text_original'].apply(
    lambda x: len([w for w in str(x).split() if w.isupper() and len(w) > 1])
)

# Calculate uppercase ratio (will be refined in feature extraction)
df['has_uppercase_emphasis'] = df['uppercase_word_count'] > 0

print(f"✓ Structural elements preserved:")
print(f"  Reviews with exclamations: {(df['exclamation_count'] > 0).sum():,}")
print(f"  Reviews with questions: {(df['question_count'] > 0).sum():,}")
print(f"  Reviews with uppercase emphasis: {df['has_uppercase_emphasis'].sum():,}")

# ============================================================================
# 6. Quality Check: Ensure No Empty Reviews After Cleaning
# ============================================================================
print("\n[6] Quality check after preprocessing...")

empty_after_cleaning = df['review_text_clean'].str.strip() == ''
empty_count = empty_after_cleaning.sum()

if empty_count > 0:
    print(f"  ⚠ WARNING: {empty_count} reviews became empty after cleaning")
    print(f"  → Removing these rows...")
    df = df[~empty_after_cleaning].copy()
    print(f"  → {len(df):,} rows remaining")
else:
    print("  ✓ No empty reviews after cleaning")

# ============================================================================
# 7. Sample Comparison: Before vs After
# ============================================================================
print("\n[7] Sample comparison (before vs after cleaning)...")

sample_indices = df.sample(3, random_state=42).index

for idx in sample_indices:
    original = df.loc[idx, 'review_text_original']
    cleaned = df.loc[idx, 'review_text_clean']
    
    print(f"\n  Sample {idx}:")
    print(f"  BEFORE: {original[:100]}...")
    print(f"  AFTER:  {cleaned[:100]}...")
    
    if original != cleaned:
        print(f"  → Changed: Yes")
    else:
        print(f"  → Changed: No")

# ============================================================================
# 8. Save Preprocessed Data
# ============================================================================
print("\n[8] Saving preprocessed data...")

# Drop temporary columns used only for this step
df = df.drop(columns=['char_count', 'word_count_preliminary'])

output_path = OUTPUT_DIR / "02_preprocessed_data.csv"
df.to_csv(output_path, index=False)
print(f"✓ Saved to: {output_path}")

# Save preprocessing summary
summary_path = OUTPUT_DIR / "02_preprocessing_summary.txt"
with open(summary_path, 'w', encoding='utf-8') as f:
    f.write("=" * 80 + "\n")
    f.write("TEXT PREPROCESSING SUMMARY\n")
    f.write("=" * 80 + "\n\n")
    f.write("Preprocessing Steps:\n")
    f.write("1. Removed URLs and email addresses\n")
    f.write("2. Normalized whitespace\n")
    f.write("3. Removed excessive punctuation\n")
    f.write("4. Converted to lowercase\n")
    f.write("5. Preserved: accents, single punctuation, structure\n\n")
    f.write(f"Records processed: {len(df):,}\n")
    f.write(f"Reviews modified: {changed_count:,} ({changed_count/len(df)*100:.1f}%)\n\n")
    f.write("Structural elements preserved:\n")
    f.write(f"- Exclamation marks: {(df['exclamation_count'] > 0).sum():,} reviews\n")
    f.write(f"- Question marks: {(df['question_count'] > 0).sum():,} reviews\n")
    f.write(f"- Uppercase emphasis: {df['has_uppercase_emphasis'].sum():,} reviews\n")

print(f"✓ Summary saved to: {summary_path}")

# ============================================================================
# Summary
# ============================================================================
print("\n" + "=" * 80)
print("ETAPA 2 COMPLETE ✓")
print("=" * 80)
print(f"\nText preprocessing complete with minimal, interpretable transformations.")
print(f"Records: {len(df):,}")
print(f"Structural elements preserved for feature extraction.")
print(f"\nNext step: Run 3_feature_extraction.py")
print("=" * 80)
