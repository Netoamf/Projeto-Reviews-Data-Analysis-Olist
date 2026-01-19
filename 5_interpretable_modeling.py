"""
Etapa 5 — Modelagem Interpretável

Objetivo: Avaliar a relação entre features linguísticas e recompra utilizando
Regressão Logística para garantir interpretabilidade dos coeficientes.

Modelos:
1. Baseline: Apenas Score do Review
2. Linguístico: Apenas Features do Texto
3. Combinado: Score + Features do Texto
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, classification_report, confusion_matrix, roc_curve, precision_recall_curve, auc
import joblib
import warnings
warnings.filterwarnings('ignore')

# Configuration
INPUT_DIR = Path("analysis_output")
INPUT_CSV = INPUT_DIR / "03_features_extracted.csv"
OUTPUT_DIR = Path("analysis_output")
MODEL_DIR = OUTPUT_DIR / "models"
MODEL_DIR.mkdir(exist_ok=True)
VIZ_DIR = OUTPUT_DIR / "visualizations"
VIZ_DIR.mkdir(exist_ok=True)

# Set plotting style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (10, 6)

print("=" * 80)
print("ETAPA 5 — MODELAGEM INTERPRETÁVEL")
print("=" * 80)

# ============================================================================
# 1. Prepare Data
# ============================================================================
print("\n[1] Preparing data for modeling...")

# Load data
df = pd.read_csv(INPUT_CSV)
print(f"✓ Loaded {len(df):,} rows")

# Define feature sets
# Exclude metadata and intermediate columns
initial_exclude = [
    'customer_unique_id', 'review_text', 'review_text_original', 'review_text_clean',
    'review_date', 'repurchased', 'total_orders', 'target_variable',
    'review_rank', 'has_uppercase_emphasis', 'period_count',
    'positive_word_count', 'negative_word_count' # Included implicitly in polarity
]

# Identify all numeric columns (candidates)
all_numeric = df.select_dtypes(include=[np.number]).columns.tolist()
candidate_features = [c for c in all_numeric if c not in initial_exclude and c != 'review_score']

# Select most interpretable features to avoid multicollinearity and complexity
# Based on EDA and domain knowledge
selected_linguistic_features = [
    # Structural
    'word_count',
    'avg_sentence_length',
    
    # Lexical
    'type_token_ratio', # Vocabulary richness
    'long_words_ratio', # Complexity
    
    # Style/POS
    'adjective_ratio',
    'adverb_ratio',
    'noun_ratio',
    'verb_ratio',
    
    # Sentiment/Intensity
    'sentiment_polarity',
    'sentiment_subjectivity',
    'intensifier_ratio',
    'exclamation_ratio',
    'question_ratio',
    'uppercase_ratio'
]

# Ensure selected features exist in dataframe
selected_linguistic_features = [f for f in selected_linguistic_features if f in df.columns]

print(f"✓ Selected {len(selected_linguistic_features)} linguistic features for modeling:")
for f in selected_linguistic_features:
    print(f"  - {f}")

# Prepare X and y
X_linguistic = df[selected_linguistic_features]
X_score = df[['review_score']]
y = df['repurchased']

# Handle missing values (impute with median)
if X_linguistic.isna().any().any():
    print("  ⚠ Handling missing values (imputing median)...")
    X_linguistic = X_linguistic.fillna(X_linguistic.median())

# ============================================================================
# 2. Train/Test Split
# ============================================================================
print("\n[2] Splitting data (80% Train, 20% Test)...")

# Use stratified split to maintain class ratio
X_train_ling, X_test_ling, y_train, y_test = train_test_split(
    X_linguistic, y, test_size=0.2, stratify=y, random_state=42
)

# Align score data indices
X_train_score = X_score.loc[X_train_ling.index]
X_test_score = X_score.loc[X_test_ling.index]

print(f"  Train set: {len(y_train):,} (Repurchase rate: {y_train.mean()*100:.2f}%)")
print(f"  Test set:  {len(y_test):,} (Repurchase rate: {y_test.mean()*100:.2f}%)")

# Standardize features (crucial for interpreting coefficients)
print("  Standardizing features...")
scaler = StandardScaler()
X_train_ling_scaled = pd.DataFrame(scaler.fit_transform(X_train_ling), columns=X_train_ling.columns)
X_test_ling_scaled = pd.DataFrame(scaler.transform(X_test_ling), columns=X_test_ling.columns)

# Combine for "Combined Model"
X_train_combined = pd.concat([X_train_score.reset_index(drop=True), X_train_ling_scaled], axis=1)
X_test_combined = pd.concat([X_test_score.reset_index(drop=True), X_test_ling_scaled], axis=1)

# ============================================================================
# 3. Model Training
# ============================================================================
print("\n[3] Training Logistic Regression models...")
print("    Strategy: class_weight='balanced' to handle imbalance")

def train_and_evaluate(X_train, X_test, y_train, y_test, name):
    print(f"\nTraining {name} Model...")
    
    # Logistic Regression
    lr = LogisticRegression(class_weight='balanced', random_state=42, max_iter=1000)
    
    # Cross-validation
    cv_scores = cross_val_score(lr, X_train, y_train, cv=5, scoring='roc_auc')
    print(f"  CV AUC: {cv_scores.mean():.4f} (+/- {cv_scores.std()*2:.4f})")
    
    # Fit model
    lr.fit(X_train, y_train)
    
    # Predictions
    y_pred = lr.predict(X_test)
    y_prob = lr.predict_proba(X_test)[:, 1]
    
    # Metrics
    auc_score = roc_auc_score(y_test, y_prob)
    print(f"  Test AUC: {auc_score:.4f}")
    
    return lr, auc_score, y_prob

# 3.1 Baseline Model (Score only)
model_baseline, auc_baseline, prob_baseline = train_and_evaluate(
    X_train_score, X_test_score, y_train, y_test, "Baseline (Score Only)"
)

# 3.2 Linguistic Model (Text features only)
model_linguistic, auc_linguistic, prob_linguistic = train_and_evaluate(
    X_train_ling_scaled, X_test_ling_scaled, y_train, y_test, "Linguistic Only"
)

# 3.3 Combined Model (Score + Text)
model_combined, auc_combined, prob_combined = train_and_evaluate(
    X_train_combined, X_test_combined, y_train, y_test, "Combined"
)

# ============================================================================
# 4. Model Comparison
# ============================================================================
print("\n[4] Comparing models...")

results_df = pd.DataFrame({
    'Model': ['Baseline (Score)', 'Linguistic (Text)', 'Combined'],
    'Test AUC': [auc_baseline, auc_linguistic, auc_combined]
})

print(results_df)

# Plot ROC Curves
plt.figure(figsize=(10, 8))

def plot_roc(y_true, y_prob, label):
    fpr, tpr, _ = roc_curve(y_true, y_prob)
    plt.plot(fpr, tpr, label=f'{label} (AUC = {auc(fpr, tpr):.3f})')

plot_roc(y_test, prob_baseline, 'Baseline')
plot_roc(y_test, prob_linguistic, 'Linguistic')
plot_roc(y_test, prob_combined, 'Combined')

plt.plot([0, 1], [0, 1], 'k--', alpha=0.5)
plt.xlabel('False Positive Rate')
plt.ylabel('True Positive Rate')
plt.title('ROC Curves: Predicting Repurchase', fontweight='bold')
plt.legend(loc='lower right')
plt.grid(alpha=0.3)
plt.savefig(VIZ_DIR / "05_model_roc_curves.png", dpi=300)
plt.close()
print(f"✓ Saved: 05_model_roc_curves.png")

# ============================================================================
# 5. Extracting Interpretable Coefficients
# ============================================================================
print("\n[5] Extracting & Interpreting Coefficients (Combined Model)...")

coefs = model_combined.coef_[0]
features = X_train_combined.columns

coef_df = pd.DataFrame({
    'Feature': features,
    'Coefficient': coefs,
    'Odds_Ratio': np.exp(coefs)
})

# Add absolute coefficient for sorting importance
coef_df['Abs_Coef'] = coef_df['Coefficient'].abs()
coef_df = coef_df.sort_values('Abs_Coef', ascending=False)

print("\nTop 10 Most Important Features:")
print(coef_df[['Feature', 'Coefficient', 'Odds_Ratio']].head(10))

# Visualize Coefficients
plt.figure(figsize=(12, 8))
top_params = coef_df.head(15).sort_values('Coefficient')
colors = ['red' if c < 0 else 'green' for c in top_params['Coefficient']]

plt.barh(top_params['Feature'], top_params['Coefficient'], color=colors, alpha=0.7)
plt.xlabel('Coefficient Value (Log-Odds)')
plt.title('Feature Importance (Logistic Regression Coefficients)', fontweight='bold')
plt.axvline(x=0, color='black', linestyle='-', alpha=0.3)
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(VIZ_DIR / "06_feature_importance.png", dpi=300)
plt.close()
print(f"✓ Saved: 06_feature_importance.png")

# ============================================================================
# 6. Save Models and Results
# ============================================================================
print("\n[6] Saving models and results...")

# Save models
joblib.dump(model_baseline, MODEL_DIR / "model_baseline.pkl")
joblib.dump(model_linguistic, MODEL_DIR / "model_linguistic.pkl")
joblib.dump(model_combined, MODEL_DIR / "model_combined.pkl")
joblib.dump(scaler, MODEL_DIR / "scaler.pkl")

# Save coefficients
coef_df.to_csv(OUTPUT_DIR / "05_model_coefficients.csv", index=False)

# Save metrics summary
metric_file = OUTPUT_DIR / "05_model_metrics.txt"
with open(metric_file, 'w', encoding='utf-8') as f:
    f.write("=" * 60 + "\n")
    f.write("MODELING RESULTS SUMMARY\n")
    f.write("=" * 60 + "\n\n")
    
    f.write("MODEL PERFORMANCE (AUC):\n")
    f.write(f"1. Baseline (Score only): {auc_baseline:.4f}\n")
    f.write(f"2. Linguistic (Text only): {auc_linguistic:.4f}\n")
    f.write(f"3. Combined (Score + Text): {auc_combined:.4f}\n\n")
    
    uplift = ((auc_combined - auc_baseline) / auc_baseline) * 100
    f.write(f"Uplift from Text Features: +{uplift:.2f}%\n\n")
    
    f.write("TOP 5 POSITIVE PREDICTORS (Increase Repurchase Odds):\n")
    pos_feats = coef_df[coef_df['Coefficient'] > 0].head(5)
    for _, row in pos_feats.iterrows():
        f.write(f"  - {row['Feature']}: +{row['Odds_Ratio']-1:.2%} odds (Coef: {row['Coefficient']:.3f})\n")
    
    f.write("\nTOP 5 NEGATIVE PREDICTORS (Decrease Repurchase Odds):\n")
    neg_feats = coef_df[coef_df['Coefficient'] < 0].head(5)
    for _, row in neg_feats.iterrows():
        f.write(f"  - {row['Feature']}: -{1-row['Odds_Ratio']:.2%} odds (Coef: {row['Coefficient']:.3f})\n")

print(f"✓ Saved models to: {MODEL_DIR}")
print(f"✓ Coefficients saved to: {OUTPUT_DIR / '05_model_coefficients.csv'}")
print(f"✓ Summary saved to: {metric_file}")

# ============================================================================
# Summary
# ============================================================================
print("\n" + "=" * 80)
print("ETAPA 5 COMPLETE ✓")
print("=" * 80)
if auc_combined > 0.5:
    print(f"Models trained successfully.")
    print(f"Combined AUC: {auc_combined:.4f}")
    print(f"Interpretation ready.")
else:
    print("⚠ Models appear weak (AUC close to 0.5). Check data.")
    
print(f"\nNext step: Run 6_results_interpretation.py")
print("=" * 80)
