"""
Etapa 6 — Interpretação dos Resultados

Objetivo: Traduzir os resultados técnicos da modelagem em insights de negócio.
Analisar os coeficientes do modelo logístico para entender QUAIS características
linguísticas aumentam ou diminuem a chance de recompra.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# Configuration
INPUT_DIR = Path("analysis_output")
COEF_CSV = INPUT_DIR / "05_model_coefficients.csv"
EDA_STATS_CSV = INPUT_DIR / "04_statistical_tests.csv"
OUTPUT_DIR = Path("analysis_output")
REPORT_PATH = OUTPUT_DIR / "06_interpretation_report.md"

print("=" * 80)
print("ETAPA 6 — INTERPRETAÇÃO DOS RESULTADOS")
print("=" * 80)

# ============================================================================
# 1. Load Results
# ============================================================================
print("\n[1] Loading modeling results...")

if not COEF_CSV.exists():
    print(f"Error: Coefficients file not found at {COEF_CSV}")
    print("Please run 5_interpretable_modeling.py first.")
    exit(1)

coef_df = pd.read_csv(COEF_CSV)
print(f"✓ Loaded coefficients for {len(coef_df)} features")

# Load EDA stats for context if available
if EDA_STATS_CSV.exists():
    eda_stats = pd.read_csv(EDA_STATS_CSV)
    print(f"✓ Loaded EDA stats for {len(eda_stats)} features")
else:
    eda_stats = None
    print("⚠ EDA stats not found (skipping context check)")

# ============================================================================
# 2. Analyze Coefficients
# ============================================================================
print("\n[2] Analyzing linguistic drivers of repurchase...")

# Separate positive and negative drivers
positive_drivers = coef_df[coef_df['Coefficient'] > 0].sort_values('Coefficient', ascending=False)
negative_drivers = coef_df[coef_df['Coefficient'] < 0].sort_values('Coefficient')  # Most negative first

print("\nTop 5 POSITIVE Drivers (Increase Repurchase):")
for _, row in positive_drivers.head(5).iterrows():
    print(f"  + {row['Feature']}: Odds x {row['Odds_Ratio']:.2f} (Coef: {row['Coefficient']:.3f})")

print("\nTop 5 NEGATIVE Drivers (Decrease Repurchase):")
for _, row in negative_drivers.head(5).iterrows():
    print(f"  - {row['Feature']}: Odds x {row['Odds_Ratio']:.2f} (Coef: {row['Coefficient']:.3f})")

# ============================================================================
# 3. Generate Interpretation Report
# ============================================================================
print("\n[3] Generating interpretation report...")

def interpret_feature(feature_name, coef, odds_ratio):
    """Generate natural language interpretation of a feature."""
    direction = "increases" if coef > 0 else "decreases"
    magnitude = abs(odds_ratio - 1) * 100
    
    strength = ""
    if abs(coef) > 0.5: strength = "strongly "
    elif abs(coef) < 0.1: strength = "marginally "
    
    return f"Higher **{feature_name}** {strength}{direction} repurchase likelihood by **{magnitude:.1f}%** per standard deviation."

with open(REPORT_PATH, 'w', encoding='utf-8') as f:
    f.write("# Interpretação dos Resultados: Reviews e Recompra\n\n")
    
    f.write("## 1. Resumo Executivo\n")
    f.write("A análise buscou identificar quais características dos reviews textuais indicam maior propensão à recompra.\n")
    f.write("Os resultados abaixo mostram os fatores linguísticos mais influentes, controlando pela nota (score).\n\n")
    
    f.write("## 2. Fatores que AUMENTAM a Recompra (Sinais Positivos)\n")
    f.write("| Feature | Impacto (Odds) | Interpretação |\n")
    f.write("|---------|----------------|---------------|\n")
    
    for _, row in positive_drivers.head(5).iterrows():
        feature = row['Feature']
        # Cleaner names for report
        clean_name = feature.replace('_', ' ').title()
        interpretation = interpret_feature(clean_name, row['Coefficient'], row['Odds_Ratio'])
        f.write(f"| {clean_name} | +{row['Odds_Ratio']-1:.1%} | {interpretation} |\n")
        
    f.write("\n> **Insight:** Clientes que usam linguagem associada a [Inserir padrão] tendem a voltar mais.\n\n")
    
    f.write("## 3. Fatores que DIMINUEM a Recompra (Sinais de Alerta)\n")
    f.write("| Feature | Impacto (Odds) | Interpretação |\n")
    f.write("|---------|----------------|---------------|\n")
    
    for _, row in negative_drivers.head(5).iterrows():
        feature = row['Feature']
        clean_name = feature.replace('_', ' ').title()
        interpretation = interpret_feature(clean_name, row['Coefficient'], row['Odds_Ratio'])
        
        # Invert odds for negative interpretation (e.g., 0.8x -> -20%)
        decrease_pct = (1 - row['Odds_Ratio']) * 100
        f.write(f"| {clean_name} | -{decrease_pct:.1f}% | {interpretation} |\n")
        
    f.write("\n> **Insight:** Características como [Inserir padrão] podem sinalizar churn, mesmo com notas altas.\n\n")
    
    f.write("## 4. Análise Comparativa vs. Score\n")
    score_coef = coef_df[coef_df['Feature'] == 'review_score']['Coefficient'].values
    if len(score_coef) > 0:
        score_val = score_coef[0]
        f.write(f"- O impacto do **Review Score** é: Coef={score_val:.3f}\n")
        
        # Compare strongest linguistic feature to score
        max_ling_coef = max(positive_drivers.iloc[0]['Coefficient'], abs(negative_drivers.iloc[0]['Coefficient']))
        ratio = max_ling_coef / abs(score_val)
        
        f.write(f"- A feature linguística mais forte tem **{ratio:.1%}** da força da nota.\n")
        if ratio > 0.5:
            f.write("  -> **Conclusão:** O texto traz informação significativa ALÉM da nota.\n")
        else:
            f.write("  -> **Conclusão:** A nota ainda é o preditor dominante, mas o texto refina a previsão.\n")
            
    f.write("\n## 5. Dicionário de Features\n")
    f.write("- **Word Count:** Tamanho do review.\n")
    f.write("- **Sentiment Polarity:** Quão positivo/negativo é o texto (-1 a 1).\n")
    f.write("- **Type Token Ratio:** Diversidade de vocabulário (riqueza lexical).\n")
    f.write("- **Intensifier Ratio:** Uso de palavras como 'muito', 'super', 'extremamente'.\n")
    f.write("- **Subjectivity:** Grau de opinião pessoal vs fato.\n")

print(f"✓ Interpretation report saved to: {REPORT_PATH}")

# ============================================================================
# 4. Visualization: Impact Chart
# ============================================================================
print("\n[4] Creating semantic impact visualization...")

# Combine top positive and negative for chart
top_features = pd.concat([positive_drivers.head(5), negative_drivers.head(5)]).sort_values('Coefficient')

plt.figure(figsize=(12, 8))
colors = ['firebrick' if c < 0 else 'forestgreen' for c in top_features['Coefficient']]

bars = plt.barh(top_features['Feature'], top_features['Coefficient'], color=colors, alpha=0.8)

# Add value labels
for bar in bars:
    width = bar.get_width()
    label_x_pos = width + (0.05 if width > 0 else -0.05)
    plt.text(label_x_pos, bar.get_y() + bar.get_height()/2, f'{width:.2f}', 
             va='center', ha='left' if width > 0 else 'right', fontsize=10, fontweight='bold')

plt.axvline(0, color='black', alpha=0.3)
plt.title('Linguistic Drivers of Repurchase (Standardized Coefficients)', fontsize=14, fontweight='bold')
plt.xlabel('Impact on Log-Odds of Repurchase', fontsize=12)
plt.grid(axis='x', alpha=0.3)
plt.tight_layout()

viz_path = OUTPUT_DIR / "visualizations" / "06_linguistic_impact_chart.png"
plt.savefig(viz_path, dpi=300)
plt.close()
print(f"✓ Saved impact chart to: {viz_path}")

# ============================================================================
# Summary
# ============================================================================
print("\n" + "=" * 80)
print("ETAPA 6 COMPLETE ✓")
print("=" * 80)
print(f"Interpretation generated based on {len(coef_df)} features.")
print(f"Report: {REPORT_PATH}")
print(f"\nNext step: Run 7_conclusions_recommendations.py")
print("=" * 80)
