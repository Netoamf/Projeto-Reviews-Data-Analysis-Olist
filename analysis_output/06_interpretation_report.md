# Interpretação dos Resultados: Reviews e Recompra

## 1. Resumo Executivo
A análise buscou identificar quais características dos reviews textuais indicam maior propensão à recompra.
Os resultados abaixo mostram os fatores linguísticos mais influentes, controlando pela nota (score).

## 2. Fatores que AUMENTAM a Recompra (Sinais Positivos)
| Feature | Impacto (Odds) | Interpretação |
|---------|----------------|---------------|
| Adjective Ratio | +5.7% | Higher **Adjective Ratio** marginally increases repurchase likelihood by **5.7%** per standard deviation. |
| Uppercase Ratio | +5.1% | Higher **Uppercase Ratio** marginally increases repurchase likelihood by **5.1%** per standard deviation. |
| Exclamation Ratio | +3.7% | Higher **Exclamation Ratio** marginally increases repurchase likelihood by **3.7%** per standard deviation. |
| Review Score | +3.3% | Higher **Review Score** marginally increases repurchase likelihood by **3.3%** per standard deviation. |
| Noun Ratio | +2.0% | Higher **Noun Ratio** marginally increases repurchase likelihood by **2.0%** per standard deviation. |

> **Insight:** Clientes que usam linguagem associada a [Inserir padrão] tendem a voltar mais.

## 3. Fatores que DIMINUEM a Recompra (Sinais de Alerta)
| Feature | Impacto (Odds) | Interpretação |
|---------|----------------|---------------|
| Question Ratio | -10.0% | Higher **Question Ratio** decreases repurchase likelihood by **10.0%** per standard deviation. |
| Intensifier Ratio | -6.7% | Higher **Intensifier Ratio** marginally decreases repurchase likelihood by **6.7%** per standard deviation. |
| Word Count | -6.0% | Higher **Word Count** marginally decreases repurchase likelihood by **6.0%** per standard deviation. |
| Sentiment Polarity | -4.7% | Higher **Sentiment Polarity** marginally decreases repurchase likelihood by **4.7%** per standard deviation. |
| Adverb Ratio | -3.6% | Higher **Adverb Ratio** marginally decreases repurchase likelihood by **3.6%** per standard deviation. |

> **Insight:** Características como [Inserir padrão] podem sinalizar churn, mesmo com notas altas.

## 4. Análise Comparativa vs. Score
- O impacto do **Review Score** é: Coef=0.032
- A feature linguística mais forte tem **327.3%** da força da nota.
  -> **Conclusão:** O texto traz informação significativa ALÉM da nota.

## 5. Dicionário de Features
- **Word Count:** Tamanho do review.
- **Sentiment Polarity:** Quão positivo/negativo é o texto (-1 a 1).
- **Type Token Ratio:** Diversidade de vocabulário (riqueza lexical).
- **Intensifier Ratio:** Uso de palavras como 'muito', 'super', 'extremamente'.
- **Subjectivity:** Grau de opinião pessoal vs fato.
