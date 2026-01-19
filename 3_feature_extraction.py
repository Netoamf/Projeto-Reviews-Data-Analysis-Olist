"""
Etapa 3 — Extração de Features Linguísticas (Optimized)

Objetivo: Transformar o texto em variáveis numéricas INTERPRETÁVEIS.
OPTIMIZED: Makes use of nlp.pipe for faster batch processing.
"""

import pandas as pd
import numpy as np
from pathlib import Path
import re
import warnings
import time
warnings.filterwarnings('ignore')

# Configuration
INPUT_DIR = Path("analysis_output")
INPUT_CSV = INPUT_DIR / "02_preprocessed_data.csv"
OUTPUT_DIR = Path("analysis_output")

print("=" * 80)
print("ETAPA 3 — EXTRAÇÃO DE FEATURES LINGUÍSTICAS (OTIMIZADO)")
print("=" * 80)

# ============================================================================
# 1. Load Preprocessed Data
# ============================================================================
print("\n[1] Loading preprocessed data...")
df = pd.read_csv(INPUT_CSV)
print(f"✓ Loaded {len(df):,} rows")

# Use a subset of dataframe to handle empty strings properly before passing to spacy
# But df should already be cleaned. Let's ensure texts are strings.
df['review_text_clean'] = df['review_text_clean'].astype(str)

# ============================================================================
# 2. Initialize spaCy for Portuguese
# ============================================================================
print("\n[2] Initializing spaCy Portuguese model...")

SPACY_AVAILABLE = False
nlp = None

try:
    import spacy
    if not spacy.util.is_package("pt_core_news_sm"):
        print("Model 'pt_core_news_sm' not found. Trying to download...")
        from spacy.cli import download
        download("pt_core_news_sm")
    
    nlp = spacy.load("pt_core_news_sm", disable=["ner", "parser"]) # Disable unnecessary pipes for speed
    nlp.add_pipe("sentencizer") # Enable sentence boundary detection
    print("✓ spaCy Portuguese model loaded successfully (optimized: NER/Parser disabled)")
    SPACY_AVAILABLE = True
except Exception as e:
    print(f"⚠ WARNING: Could not load spaCy model: {e}")
    print("  → Will skip POS-based features")
    SPACY_AVAILABLE = False

# ============================================================================
# 3. Sentiment Analysis for Portuguese
# ============================================================================
print("✓ Configured sentiment analysis functions")

def get_sentiment_portuguese(text):
    # Portuguese positive/negative words (same as before)
    positive_words = {
        'bom', 'boa', 'ótimo', 'ótima', 'excelente', 'perfeito', 'perfeita',
        'maravilhoso', 'maravilhosa', 'adorei', 'amei', 'recomendo',
        'feliz', 'satisfeito', 'satisfeita', 'qualidade', 'rápido', 'rápida',
        'eficiente', 'bonito', 'bonita', 'lindo', 'linda', 'top', 'show',
        'legal', 'bacana', 'melhor', 'gostei', 'amo', 'ame', 'super',
        'positivo', 'positiva', 'agradável', 'confiável', 'confiavel'
    }
    negative_words = {
        'ruim', 'péssimo', 'péssima', 'horrível', 'horrivel', 'terrível',
        'terrivel', 'problema', 'defeito', 'quebrado', 'quebrada', 'errado',
        'errada', 'lixo', 'decepção', 'decepcionado', 'decepcionante',
        'nunca', 'nada', 'pior', 'demora', 'demorado', 'demorada', 'atraso',
        'propaganda', 'enganoso', 'enganosa', 'não', 'nao', 'mal', 'falha',
        'insatisfeito', 'insatisfeita', 'reclamar', 'reclamação', 'reclamacao'
    }
    
    words = str(text).lower().split()
    positive_count = sum(1 for word in words if word in positive_words)
    negative_count = sum(1 for word in words if word in negative_words)
    total_sentiment_words = positive_count + negative_count
    
    polarity = (positive_count - negative_count) / total_sentiment_words if total_sentiment_words > 0 else 0.0
    subjectivity = min(total_sentiment_words / len(words), 1.0) if len(words) > 0 else 0.0
    
    return polarity, subjectivity, positive_count, negative_count

# ============================================================================
# 4. Feature Extraction Functions (Non-SpaCy)
# ============================================================================
def extract_lexical_features(text):
    words = text.split()
    word_count = len(words)
    if word_count == 0: return {k:0 for k in ['unique_words', 'type_token_ratio', 'hapax_legomena_ratio', 'long_words_ratio', 'very_long_words_ratio']}
    
    unique_words = set(words)
    word_freq = {}
    for word in words: word_freq[word] = word_freq.get(word, 0) + 1
    
    return {
        'unique_words': len(unique_words),
        'type_token_ratio': len(unique_words) / word_count,
        'hapax_legomena_ratio': sum(1 for c in word_freq.values() if c == 1) / word_count,
        'long_words_ratio': sum(1 for w in words if len(w) > 6) / word_count,
        'very_long_words_ratio': sum(1 for w in words if len(w) > 10) / word_count
    }

def extract_emphasis_features(row):
    # Same as before
    features = {}
    features['exclamation_count'] = row['exclamation_count']
    features['question_count'] = row['question_count']
    features['uppercase_word_count'] = row['uppercase_word_count']
    word_count = len(str(row['review_text_clean']).split())
    features['exclamation_ratio'] = row['exclamation_count'] / word_count if word_count > 0 else 0
    features['question_ratio'] = row['question_count'] / word_count if word_count > 0 else 0
    features['uppercase_ratio'] = row['uppercase_word_count'] / word_count if word_count > 0 else 0
    return features

# ============================================================================
# 5. Optimized Processing Loop
# ============================================================================
print("\n[5] Extracting features with optimized pipeline...")
start_time = time.time()

# Prepare lists
results = []
texts = df['review_text_clean'].tolist()

# Define batch processing with nlp.pipe if available
if SPACY_AVAILABLE:
    print("   Using nlp.pipe() for fast batch processing...")
    # Use nlp.pipe yielding docs
    batch_docs = nlp.pipe(texts, batch_size=2000, n_process=1) # n_process=1 safe for Windows
else:
    print("   SpaCy not available. Using simple fallback...")
    batch_docs = [None] * len(texts)

# Iterate
count = 0
total = len(df)

for idx, (row_idx, row) in enumerate(df.iterrows()):
    text = str(row['review_text_clean'])
    
    # 1. Non-SpaCy Features (Fast)
    # Structural (basic)
    words = text.split()
    word_count = len(words)
    char_count = len(text)
    
    # Lexical
    lexical = extract_lexical_features(text)
    
    # Sentiment
    polarity, subjectivity, pos_count, neg_count = get_sentiment_portuguese(text)
    
    # Emphasis
    emphasis = extract_emphasis_features(row)
    
    # 2. SpaCy Features (from pipe)
    features = {
        'char_count': char_count, 'word_count': word_count,
        **lexical,
        'sentiment_polarity': polarity, 'sentiment_subjectivity': subjectivity,
        'positive_word_count': pos_count, 'negative_word_count': neg_count,
        **emphasis
    }
    
    doc = None
    if SPACY_AVAILABLE:
        try:
            # We must iterate the generator manually if using nlp.pipe
            # But here we are iterating df rows.
            # Correct approach for nlp.pipe integration with dataframe:
            # We should consume nlp.pipe separately or align lists.
            pass 
        except:
            pass
            
    # NOTE: To properly use nlp.pipe with dataframe rows, we should iterate zip(df.iterrows(), nlp.pipe(texts))
    # Let's handle this better below.
    pass

# REWRITE LOOP FOR PROPER PIPE USAGE
results = []
print("   Processing...")
if SPACY_AVAILABLE:
    doc_generator = nlp.pipe(texts, batch_size=2000)
else:
    doc_generator = (None for _ in texts)

for (idx, row), doc in zip(df.iterrows(), doc_generator):
    text = str(row['review_text_clean'])
    
    # Basic features
    words = text.split()
    word_count = len(words)
    
    # Structural
    features = {}
    features['char_count'] = len(text)
    features['word_count'] = word_count
    
    # Lexical
    features.update(extract_lexical_features(text))
    
    # Sentiment
    polarity, subjectivity, pos_count, neg_count = get_sentiment_portuguese(text)
    features['sentiment_polarity'] = polarity
    features['sentiment_subjectivity'] = subjectivity
    
    # Emphasis
    features.update(extract_emphasis_features(row))
    
    # SpaCy Dependent Features
    if doc:
        # Sentence info
        sentences = list(doc.sents)
        features['sentence_count'] = len(sentences)
        features['avg_sentence_length'] = np.mean([len(s) for s in sentences]) if sentences else 0
        
        # POS Tags
        total_tokens = len(doc)
        if total_tokens > 0:
            features['adjective_ratio'] = sum(1 for t in doc if t.pos_ == 'ADJ') / total_tokens
            features['adverb_ratio'] = sum(1 for t in doc if t.pos_ == 'ADV') / total_tokens
            features['noun_ratio'] = sum(1 for t in doc if t.pos_ in ['NOUN', 'PROPN']) / total_tokens
            features['verb_ratio'] = sum(1 for t in doc if t.pos_ == 'VERB') / total_tokens
            
            # Dynamic intensifiers (ADV modifying ADJ/VERB)
            # Since we disabled parser, we check simple proximity or just ADV count as proxy
            # But wait, we need parser for 'dep_'. 
            # If parser is disabled, we can't use dep_.
            # Simpler heuristic: just count intensifiers from list + degree adverbs
            
            # Intensifier list (fallback/hybrid)
            degree_tokens = {'muito', 'muita', 'super', 'extremamente', 'bastante', 'demais', 'totalmente', 'bem', 'tão', 'tao'}
            intensifier_count = sum(1 for t in doc if t.text.lower() in degree_tokens)
            features['intensifier_ratio'] = intensifier_count / total_tokens
        else:
             features.update({'adjective_ratio':0, 'adverb_ratio':0, 'noun_ratio':0, 'verb_ratio':0, 'intensifier_ratio':0})
    else:
        # Fallback structural
        sentences = re.split(r'[.!?]+', text)
        features['sentence_count'] = len([s for s in sentences if s.strip()])
        features['avg_sentence_length'] = word_count / max(features['sentence_count'], 1)
        
        # Fallback POS & Intensifier (simple heuristics)
        features['adverb_ratio'] = 0 # Cannot do robustly without POS
        features['adjective_ratio'] = 0
        features['noun_ratio'] = 0
        features['verb_ratio'] = 0
        
        degree_tokens = {'muito', 'muita', 'super', 'extremamente', 'bastante', 'demais', 'totalmente'}
        intensifier_count = sum(1 for w in words if w in degree_tokens)
        features['intensifier_ratio'] = intensifier_count / word_count if word_count > 0 else 0

    results.append(features)
    
    count += 1
    if count % 2000 == 0:
        print(f"   Processed {count}/{total} ({count/total*100:.1f}%)", end='\r')

# ============================================================================
# 6. Save
# ============================================================================
print(f"\n✓ Processed {total} rows in {time.time() - start_time:.1f} seconds")
print("\n[6] Combining and saving...")

features_df = pd.DataFrame(results)
df_final = pd.concat([df.reset_index(drop=True), features_df], axis=1)

output_path = OUTPUT_DIR / "03_features_extracted.csv"
df_final.to_csv(output_path, index=False)
print(f"✓ Saved to: {output_path}")

print("=" * 80)
print("ETAPA 3 COMPLETE (OPTIMIZED) ✓")
print("=" * 80)
