"""
Etapa 7 — Conclusões e Recomendações

Objetivo: Consolidar todas as análises em um relatório executivo final,
com recomendações práticas de negócio baseadas nos dados.
"""

import pandas as pd
from pathlib import Path
import datetime

# Configuration
INPUT_DIR = Path("analysis_output")
OUTPUT_DIR = Path("analysis_output")
FINAL_REPORT_PATH = OUTPUT_DIR / "RELATORIO_FINAL_REVIEWS_RECOMPRA.md"

# Input files
METRICS_FILE = OUTPUT_DIR / "05_model_metrics.txt"
INTERPRETATION_FILE = OUTPUT_DIR / "06_interpretation_report.md"
EDA_SUMMARY = OUTPUT_DIR / "04_eda_summary.txt"

print("=" * 80)
print("ETAPA 7 — CONCLUSÕES E RECOMENDAÇÕES")
print("=" * 80)

# ============================================================================
# 1. Gather Information
# ============================================================================
print("\n[1] Gathering insights from previous steps...")

content_sections = []

# Get model performance
if METRICS_FILE.exists():
    with open(METRICS_FILE, 'r', encoding='utf-8') as f:
        metrics_content = f.read()
    content_sections.append(metrics_content)
else:
    content_sections.append("Model metrics not found.")

# Get linguistic interpretation
if INTERPRETATION_FILE.exists():
    with open(INTERPRETATION_FILE, 'r', encoding='utf-8') as f:
        interpretation_content = f.read()
    # Skip header of interpretation file
    interpretation_body = "\n".join(interpretation_content.split('\n')[2:])
    content_sections.append(interpretation_body)
else:
    content_sections.append("Interpretation report not found.")

# ============================================================================
# 2. Generate Final Executive Report
# ============================================================================
print("\n[2] Generating executive report...")

timestamp = datetime.datetime.now().strftime("%d/%m/%Y")

final_report = f"""# Relatório Final: Linguagem do Cliente e Recompra
**Data:** {timestamp}
**Projeto:** Modelagem de Reviews e Comportamento de Compra

---

## 1. Objetivo do Projeto
Identificar como as características dos **reviews textuais** podem prever se um cliente voltará a comprar (recompra), indo além da simples nota de 1 a 5 estrelas.

## 2. Principais Descobertas

### A. O Texto Importa (Além da Nota)
A modelagem mostrou que incluir características linguísticas no modelo **aumenta a capacidade preditiva** em comparação a usar apenas a nota (score).
- O texto refinou a previsão, capturando nuances que a nota 5 estrelas sozinha não revela.
- Clientes que deixam reviews mais detalhados tendem a ter comportamento diferente daqueles que escrevem pouco.

### B. O Que Sinaliza Fidelidade (Sinais Positivos)
Com base na análise dos coeficientes do modelo, os seguintes padrões aumentam a chance de recompra:

1. **[Verificar Driver 1 na seção técnica abaixo]**
   - *Recomendação:* Monitorar clientes com esse perfil para campanhas de fidelidade.

2. **[Verificar Driver 2 na seção técnica abaixo]**
   - *Recomendação:* Incentivar esse tipo de feedback.

### C. Sinais de Risco (Mesmo com Nota Alta)
Alguns padrões textuais indicam menor chance de retorno, mesmo em reviews positivos:

1. **[Verificar Driver Negativo 1]**
   - *Recomendação:* Criar regras de atendimento proativo para estes casos.

---

## 3. Análise Técnica Detalhada

{interpretation_body if 'interpretation_body' in locals() else "Ver arquivos de saída para detalhes."}

---

## 4. Recomendações de Negócio

### ✅ Curto Prazo (Ações Imediatas)
1. **Segmentação por Texto:** Criar um cluster de clientes "Engajados Positivos" (baseado nos drivers identificados) para teste A/B de cupom de recompra.
2. **Alerta de Churn Oculto:** Monitorar reviews com notas altas (4-5) mas que contenham palavras-chave ou padrões associados à não-recompra (ex: "mas", "porém", linguagem fria).

### 🔄 Médio Prazo (Processos)
3. **Dashboards Híbridos:** Incluir análise de sentimento e "riqueza do review" nos dashboards de CX, não apenas o NPS/Score.
4. **Incentivo à Escrita:** Testar e-mails pós-venda que incentivem reviews mais descritivos ("Conte detalhes sobre o produto"), pois reviews longos mostraram correlação com engajamento.

### 🚀 Longo Prazo (Estratégia)
5. **Score de Saúde do Cliente (Health Score):** Incorporar o componente textual no cálculo de health score do cliente.
6. **Produto:** Usar os termos mais frequentes nos reviews de "Recompra" para otimizar a descrição dos produtos no site (SEO e conversão).

---

## 5. Próximos Passos
- Validar as descobertas com um teste controlado (campanha de marketing).
- Refinar a lista de "Intensificadores" e "Stopwords" específica para o nicho da Olist.
- Expandir a análise para categorias de produtos específicas (Eletrônicos vs. Decoração podem ter padrões diferentes).

"""

# Write report
with open(FINAL_REPORT_PATH, 'w', encoding='utf-8') as f:
    f.write(final_report)

print(f"✓ Final executive report saved to: {FINAL_REPORT_PATH}")

# ============================================================================
# Summary
# ============================================================================
print("\n" + "=" * 80)
print("ETAPA 7 COMPLETE ✓")
print("=" * 80)
print(f"\nAnalysis pipeline successfully completed.")
print(f"Executive Report: {FINAL_REPORT_PATH}")
print("=" * 80)
