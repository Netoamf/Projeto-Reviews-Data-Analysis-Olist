"""
Explain Linguistic Model Predictions

This script selects random reviews and breaks down:
1. The raw text
2. The extracted linguistic features
3. How each feature contributes to the Repurchase Probability based on the trained model.
"""

import pandas as pd
import numpy as np
import joblib
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

# Configuration
INPUT_DIR = Path("analysis_output")
OUTPUT_DIR = Path("analysis_output")
FEATURES_CSV = INPUT_DIR / "03_features_extracted.csv"
MODEL_DIR = INPUT_DIR / "models"
COEF_CSV = INPUT_DIR / "05_model_coefficients.csv"


def log_output(message, file_handle=None):
    """Print to console and optional file."""
    print(message)
    if file_handle:
        file_handle.write(message + "\n")

def explain_prediction(features_df, model, scaler, coefficients, sample_idx, file_handle=None):
    """Detailed breakdown for a single prediction."""
    
    # Get the row
    row = features_df.loc[sample_idx]
    
    log_output("\n" + "="*80, file_handle)
    log_output(f"ANÁLISE DETALHADA - CLIENTE {row['customer_unique_id'][:8]}...", file_handle)
    log_output("="*80, file_handle)
    
    # 1. Show Review Text
    log_output("\n📝 TEXTO DO REVIEW:", file_handle)
    log_output(f"\"{row['review_text']}\"", file_handle)
    log_output(f"(Nota: {row['review_score']} ⭐)", file_handle)
    
    # 2. Extract Features used in model
    # Matches feature list from 5_interpretable_modeling.py
    model_features = [
        'word_count', 'avg_sentence_length', 'type_token_ratio', 'long_words_ratio',
        'adjective_ratio', 'adverb_ratio', 'noun_ratio', 'verb_ratio',
        'sentiment_polarity', 'sentiment_subjectivity', 'intensifier_ratio',
        'exclamation_ratio', 'question_ratio', 'uppercase_ratio'
    ]
    
    # Get values and scale them
    raw_values = row[model_features].values.reshape(1, -1)
    scaled_values = scaler.transform(raw_values)[0]
    
    # Calculate baseline probability (intercept + score contribution)
    intercept = model.intercept_[0]
    score_coef = model.coef_[0][0] # First coef is Score
    score_val = row['review_score']
    
    base_score_impact = score_val * score_coef
    current_logit = intercept + base_score_impact
    
    # 3. Calculate Contribution of each Linguistic Feature
    contributions = []
    
    # Linguistic coefs start from index 1
    ling_coefs = model.coef_[0][1:]
    
    log_output("\n🔍 DECOMPOSIÇÃO DA ANÁLISE (IMPACTO NA PROBABILIDADE):", file_handle)
    log_output(f"{'Feature':<25} | {'Valor Real':<10} | {'Impacto (Log-Odds)':<20} | {'Interpretação'}", file_handle)
    log_output("-" * 80, file_handle)
    
    # Show Score first
    log_output(f"{'Review Score':<25} | {score_val:<10} | {base_score_impact:+.4f}{' '*13} | (Base do modelo)", file_handle)
    
    for i, feature in enumerate(model_features):
        raw_val = raw_values[0][i]
        scaled_val = scaled_values[i]
        coef = ling_coefs[i]
        impact = scaled_val * coef
        
        contributions.append({
            'feature': feature,
            'raw': raw_val,
            'impact': impact,
            'coef': coef
        })
        
    # Sort by absolute impact
    contributions.sort(key=lambda x: abs(x['impact']), reverse=True)
    
    for item in contributions:
        # Only show relevant impacts
        if abs(item['impact']) > 0.01:
            direction = "🟢 AJUDA" if item['impact'] > 0 else "🔴 ATRAPALHA"
            log_output(f"{item['feature']:<25} | {item['raw']:<10.4f} | {item['impact']:+.4f} {direction:<12}", file_handle)
            current_logit += item['impact']
            
    # Final Probability
    final_prob = 1 / (1 + np.exp(-current_logit))
    
    log_output("-" * 80, file_handle)
    log_output(f"\n📊 CONCLUSÃO DO MODELO:", file_handle)
    log_output(f"Probabilidade Calculada de Recompra: {final_prob:.2%}", file_handle)
    log_output(f"Classificação Real: {'RECOMPROU ✅' if row['repurchased']==1 else 'NÃO RECOMPROU ❌'}", file_handle)
    
    if (final_prob > 0.5) == row['repurchased']:
        log_output(">> O Modelo ACERTOU a previsão!", file_handle)
    else:
        log_output(">> O Modelo errou, mas explicou os motivos.", file_handle)

def main():
    # Load resources
    print("Carregando dados e modelo...")
    df = pd.read_csv(FEATURES_CSV)
    
    try:
        model = joblib.load(MODEL_DIR / "model_combined.pkl")
        scaler = joblib.load(MODEL_DIR / "scaler.pkl")
    except:
        print("Erro: Modelos não encontrados. Execute o pipeline primeiro.")
        return

    output_file_path = OUTPUT_DIR / "exemplos_explicados.txt"
    print(f"\nGerando análises e salvando em: {output_file_path}...")
    
    with open(output_file_path, 'w', encoding='utf-8') as f:
        log_output("RELATÓRIO DE EXEMPLOS - MODELAGEM DE REVIEWS", f)
        log_output("Este documento mostra como o modelo interpreta reviews individuais.", f)
        
        # Case 1: Positive Example (Repurchased = 1)
        pos_examples = df[df['repurchased'] == 1].sample(2)
        for idx in pos_examples.index:
            explain_prediction(df, model, scaler, None, idx, f)
        
        # Case 2: Negative Example (Repurchased = 0, Low Score)
        neg_examples = df[(df['repurchased'] == 0) & (df['review_score'] <= 3)].sample(2)
        for idx in neg_examples.index:
            explain_prediction(df, model, scaler, None, idx, f)
        
        # Case 3: Mixed bag (High score but Repurchased=0)
        mixed_examples = df[(df['repurchased'] == 0) & (df['review_score'] == 5)].sample(2)
        for idx in mixed_examples.index:
            explain_prediction(df, model, scaler, None, idx, f)
            
    print(f"\n✓ Arquivo gerado com sucesso: {output_file_path}")


if __name__ == "__main__":
    main()
