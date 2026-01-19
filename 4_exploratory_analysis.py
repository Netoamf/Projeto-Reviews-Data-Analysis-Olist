"""
Etapa 4 — Análise Exploratória dos Dados (EDA)

Objetivo: Identificar padrões e relações entre características linguísticas 
e comportamento de recompra através de visualizações e testes estatísticos.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from scipy.stats import mannwhitneyu, chi2_contingency
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

# Configuration
INPUT_DIR = Path("analysis_output")
INPUT_CSV = INPUT_DIR / "03_features_extracted.csv"
OUTPUT_DIR = Path("analysis_output")
VIZ_DIR = OUTPUT_DIR / "visualizations"
VIZ_DIR.mkdir(exist_ok=True)

# Set plotting style
sns.set_style("whitegrid")
sns.set_palette("husl")
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['font.size'] = 10

print("=" * 80)
print("ETAPA 4 — ANÁLISE EXPLORATÓRIA DOS DADOS (EDA)")
print("=" * 80)

# ============================================================================
# 1. Load Data with Features
# ============================================================================
print("\n[1] Loading data with extracted features...")
df = pd.read_csv(INPUT_CSV)
print(f"✓ Loaded {len(df):,} rows with {len(df.columns)} columns")

# ============================================================================
# 2. Identify Feature Columns
# ============================================================================
print("\n[2] Identifying feature columns...")

# Linguistic features (exclude metadata)
exclude_cols = [
    'customer_unique_id', 'review_text', 'review_text_original',
    'review_text_clean', 'review_date', 'repurchased', 'total_orders',
    'has_uppercase_emphasis', 'period_count'  # These are intermediate
]

feature_cols = [col for col in df.columns if col not in exclude_cols]

print(f"✓ Found {len(feature_cols)} feature columns")

# Separate into categories for analysis
structural_features = [c for c in feature_cols if any(x in c for x in ['char', 'word', 'sentence', 'length'])]
lexical_features = [c for c in feature_cols if any(x in c for x in ['unique', 'type_token', 'hapax', 'long_word'])]
style_features = [c for c in feature_cols if any(x in c for x in ['adjective', 'adverb', 'noun', 'verb'])]
sentiment_features = [c for c in feature_cols if 'sentiment' in c or 'positive' in c or 'negative' in c]
emphasis_features = [c for c in feature_cols if any(x in c for x in ['exclamation', 'question', 'uppercase'])]
intensifier_features = [c for c in feature_cols if 'intensifier' in c]

print(f"\nFeature categories:")
print(f"  Structural: {len(structural_features)}")
print(f"  Lexical: {len(lexical_features)}")
print(f"  Style: {len(style_features)}")
print(f"  Sentiment: {len(sentiment_features)}")
print(f"  Emphasis: {len(emphasis_features)}")
print(f"  Intensifier: {len(intensifier_features)}")

# ============================================================================
# 3. Distribution Comparison: Repurchased vs Not Repurchased
# ============================================================================
print("\n[3] Comparing feature distributions by repurchase status...")

# Select key features for detailed comparison
key_features_to_compare = [
    'word_count',
    'sentence_count',
    'type_token_ratio',
    'sentiment_polarity',
    'adjective_ratio',
    'adverb_ratio',
    'intensifier_ratio',
    'exclamation_ratio',
    'review_score'
]

# Filter to features that exist
key_features_to_compare = [f for f in key_features_to_compare if f in df.columns]

# Statistical tests
statistical_results = []

print("\nMann-Whitney U Tests (comparing repurchased vs not):")
print("-" * 80)

for feature in key_features_to_compare:
    repurchased_vals = df[df['repurchased'] == 1][feature].dropna()
    not_repurchased_vals = df[df['repurchased'] == 0][feature].dropna()
    
    if len(repurchased_vals) > 0 and len(not_repurchased_vals) > 0:
        stat, p_value = mannwhitneyu(repurchased_vals, not_repurchased_vals, alternative='two-sided')
        
        mean_repurchased = repurchased_vals.mean()
        mean_not_repurchased = not_repurchased_vals.mean()
        diff_pct = ((mean_repurchased - mean_not_repurchased) / mean_not_repurchased * 100) if mean_not_repurchased != 0 else 0
        
        statistical_results.append({
            'feature': feature,
            'mean_repurchased': mean_repurchased,
            'mean_not_repurchased': mean_not_repurchased,
            'diff_percent': diff_pct,
            'p_value': p_value,
            'significant': p_value < 0.05
        })
        
        sig_marker = "***" if p_value < 0.001 else "**" if p_value < 0.01 else "*" if p_value < 0.05 else ""
        print(f"{feature:25s} | p={p_value:.4f} {sig_marker:3s} | diff={diff_pct:+7.2f}%")

# Convert to DataFrame
stats_df = pd.DataFrame(statistical_results)

# ============================================================================
# 4. Visualization: Box Plots for Key Features
# ============================================================================
print("\n[4] Creating box plot visualizations...")

fig, axes = plt.subplots(3, 3, figsize=(15, 12))
axes = axes.flatten()

for idx, feature in enumerate(key_features_to_compare[:9]):
    ax = axes[idx]
    
    df_plot = df[[feature, 'repurchased']].copy()
    df_plot['Repurchase'] = df_plot['repurchased'].map({0: 'Não', 1: 'Sim'})
    
    sns.boxplot(data=df_plot, x='Repurchase', y=feature, ax=ax)
    ax.set_title(f'{feature}', fontsize=11, fontweight='bold')
    ax.set_xlabel('')
    
    # Add statistical significance
    if feature in stats_df['feature'].values:
        p_val = stats_df[stats_df['feature'] == feature]['p_value'].values[0]
        if p_val < 0.05:
            ax.text(0.5, 0.95, f'p={p_val:.4f}*', 
                   transform=ax.transAxes, ha='center', va='top',
                   bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.5))

plt.tight_layout()
plt.savefig(VIZ_DIR / "01_boxplots_key_features.png", dpi=300, bbox_inches='tight')
plt.close()
print(f"✓ Saved: 01_boxplots_key_features.png")

# ============================================================================
# 5. Correlation Analysis
# ============================================================================
print("\n[5] Analyzing feature correlations...")

# Calculate correlation matrix for all numeric features
numeric_features = df[feature_cols].select_dtypes(include=[np.number]).columns.tolist()
numeric_features = [f for f in numeric_features if f in df.columns]

corr_matrix = df[numeric_features].corr()

# Correlation with target
target_corr = df[numeric_features + ['repurchased']].corr()['repurchased'].drop('repurchased').sort_values(ascending=False)

print("\nTop 10 features correlated with repurchase:")
print(target_corr.head(10))

print("\nBottom 10 features (negative correlation):")
print(target_corr.tail(10))

# Visualize correlation heatmap (subset of features)
plt.figure(figsize=(14, 12))
sns.heatmap(corr_matrix, cmap='coolwarm', center=0, 
            square=True, linewidths=0.5, cbar_kws={"shrink": 0.8},
            annot=False)  # Too many features to annotate
plt.title('Feature Correlation Matrix', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig(VIZ_DIR / "02_correlation_heatmap.png", dpi=300, bbox_inches='tight')
plt.close()
print(f"✓ Saved: 02_correlation_heatmap.png")

# ============================================================================
# 6. Scatter Plots: Top Features vs Repurchase Rate
# ============================================================================
print("\n[6] Creating scatter plots for top features...")

# Get top 6 features by absolute correlation
top_features = target_corr.abs().sort_values(ascending=False).head(6).index.tolist()

fig, axes = plt.subplots(2, 3, figsize=(15, 10))
axes = axes.flatten()

for idx, feature in enumerate(top_features):
    ax = axes[idx]
    
    # Bin feature values and calculate repurchase rate per bin
    df_temp = df[[feature, 'repurchased']].copy()
    df_temp['feature_bin'] = pd.qcut(df_temp[feature], q=10, duplicates='drop')
    
    repurchase_by_bin = df_temp.groupby('feature_bin', observed=True).agg({
        'repurchased': ['mean', 'count'],
        feature: 'mean'
    }).reset_index()
    
    repurchase_by_bin.columns = ['bin', 'repurchase_rate', 'count', 'feature_mean']
    
    # Scatter plot
    scatter = ax.scatter(repurchase_by_bin['feature_mean'], 
                        repurchase_by_bin['repurchase_rate'] * 100,
                        s=repurchase_by_bin['count']/10,
                        alpha=0.6)
    
    ax.set_xlabel(feature)
    ax.set_ylabel('Repurchase Rate (%)')
    ax.set_title(f'{feature}\n(r={target_corr[feature]:.3f})', fontsize=10)
    ax.grid(alpha=0.3)

plt.tight_layout()
plt.savefig(VIZ_DIR / "03_scatter_top_features.png", dpi=300, bbox_inches='tight')
plt.close()
print(f"✓ Saved: 03_scatter_top_features.png")

# ============================================================================
# 7. Review Score Interaction Analysis
# ============================================================================
print("\n[7] Analyzing review score interactions...")

# Repurchase rate by review score
score_analysis = df.groupby('review_score').agg({
    'repurchased': ['mean', 'sum', 'count'],
    'word_count': 'mean',
    'sentiment_polarity': 'mean'
}).round(4)

print("\nRepurchase rate by review score:")
print(score_analysis)

# Visualization
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# Plot 1: Repurchase rate by score
score_repurchase = df.groupby('review_score')['repurchased'].mean() * 100
axes[0].bar(score_repurchase.index, score_repurchase.values, color='steelblue', alpha=0.7)
axes[0].set_xlabel('Review Score', fontsize=12)
axes[0].set_ylabel('Repurchase Rate (%)', fontsize=12)
axes[0].set_title('Repurchase Rate by Review Score', fontsize=13, fontweight='bold')
axes[0].set_xticks(range(1, 6))
axes[0].grid(axis='y', alpha=0.3)

# Plot 2: Word count by score and repurchase
df_plot = df.groupby(['review_score', 'repurchased'])['word_count'].mean().unstack()
df_plot.plot(kind='bar', ax=axes[1], color=['coral', 'seagreen'], alpha=0.7)
axes[1].set_xlabel('Review Score', fontsize=12)
axes[1].set_ylabel('Average Word Count', fontsize=12)
axes[1].set_title('Review Length by Score and Repurchase Status', fontsize=13, fontweight='bold')
axes[1].legend(['Not Repurchased', 'Repurchased'])
axes[1].set_xticklabels(axes[1].get_xticklabels(), rotation=0)
axes[1].grid(axis='y', alpha=0.3)

plt.tight_layout()
plt.savefig(VIZ_DIR / "04_review_score_analysis.png", dpi=300, bbox_inches='tight')
plt.close()
print(f"✓ Saved: 04_review_score_analysis.png")

# ============================================================================
# 8. Multicollinearity Check (VIF)
# ============================================================================
print("\n[8] Checking for multi collinearity (VIF)...")

from statsmodels.stats.outliers_influence import variance_inflation_factor

# Select features for modeling (will be used in next step)
modeling_features = [
    'word_count', 'sentence_count', 'type_token_ratio',
    'adjective_ratio', 'adverb_ratio', 'intensifier_ratio',
    'sentiment_polarity', 'exclamation_ratio', 'review_score'
]

modeling_features = [f for f in modeling_features if f in df.columns]

# Calculate VIF
X = df[modeling_features].dropna()

try:
    vif_data = pd.DataFrame()
    vif_data["Feature"] = modeling_features
    vif_data["VIF"] = [variance_inflation_factor(X.values, i) for i in range(len(modeling_features))]
    vif_data = vif_data.sort_values('VIF', ascending=False)
    
    print("\nVariance Inflation Factors:")
    print(vif_data.to_string(index=False))
    
    high_vif = vif_data[vif_data['VIF'] > 10]
    if len(high_vif) > 0:
        print(f"\n⚠ WARNING: {len(high_vif)} features have VIF > 10 (high multicollinearity)")
        print("Consider removing highly correlated features before modeling")
    else:
        print("\n✓ No severe multicollinearity detected (all VIF < 10)")
        
except Exception as e:
    print(f"Could not calculate VIF: {e}")

# ============================================================================
# 9. Save Analysis Results
# ============================================================================
print("\n[9] Saving analysis results...")

# Save statistical test results
stats_df.to_csv(OUTPUT_DIR / "04_statistical_tests.csv", index=False)
print(f"✓ Saved: 04_statistical_tests.csv")

# Save correlation with target
target_corr.to_csv(OUTPUT_DIR / "04_feature_target_correlation.csv", header=['correlation'])
print(f"✓ Saved: 04_feature_target_correlation.csv")

# Summary report
report_path = OUTPUT_DIR / "04_eda_summary.txt"
with open(report_path, 'w', encoding='utf-8') as f:
    f.write("=" * 80 + "\n")
    f.write("EXPLORATORY DATA ANALYSIS SUMMARY\n")
    f.write("=" * 80 + "\n\n")
    
    f.write(f"Dataset: {len(df):,} customers\n")
    f.write(f"Features analyzed: {len(feature_cols)}\n")
    f.write(f"Repurchase rate: {df['repurchased'].mean()*100:.2f}%\n\n")
    
    f.write("STATISTICALLY SIGNIFICANT FEATURES (p < 0.05):\n")
    sig_features = stats_df[stats_df['significant']].sort_values('p_value')
    for _, row in sig_features.iterrows():
        f.write(f"  - {row['feature']}: diff={row['diff_percent']:+.2f}%, p={row['p_value']:.4f}\n")
    
    f.write(f"\nTotal significant features: {len(sig_features)}/{len(stats_df)}\n")
    
    f.write("\nTOP 5 POSITIVELY CORRELATED FEATURES:\n")
    for feat, corr in target_corr.head(5).items():
        f.write(f"  - {feat}: {corr:.4f}\n")
    
    f.write("\nTOP 5 NEGATIVELY CORRELATED FEATURES:\n")
    for feat, corr in target_corr.tail(5).items():
        f.write(f"  - {feat}: {corr:.4f}\n")

print(f"✓ Saved: 04_eda_summary.txt")

# ============================================================================
# Summary
# ============================================================================
print("\n" + "=" * 80)
print("ETAPA 4 COMPLETE ✓")
print("=" * 80)
print(f"\nExploratory analysis complete with {len(sig_features)} significant features identified.")
print(f"Visualizations saved to: {VIZ_DIR}")
print(f"\nKey findings:")
print(f"  - {len(sig_features)} features show statistically significant differences")
print(f"  - Top correlation with repurchase: {target_corr.index[0]} ({target_corr.values[0]:.4f})")
print(f"\nNext step: Run 5_interpretable_modeling.py")
print("=" * 80)
