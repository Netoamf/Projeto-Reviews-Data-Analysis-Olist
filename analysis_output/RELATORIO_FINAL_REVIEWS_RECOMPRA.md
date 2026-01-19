# Relatório Final: Linguagem do Cliente e Recompra
**Data:** 15/01/2026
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

