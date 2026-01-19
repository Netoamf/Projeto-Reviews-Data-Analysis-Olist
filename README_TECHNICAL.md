# SQL Data Modeling — Reviews e Recompra

## 📋 Visão Geral

Este projeto implementa um pipeline completo de modelagem de dados em SQL para análise da relação entre características de reviews textuais e comportamento de recompra de clientes do e-commerce Olist.

**Resultado:** Tabela analítica estruturada com 38,015 clientes únicos, combinando texto de reviews com histórico de compras e flag de recompra.

---

## 🎯 Objetivo

Transformar arquivos CSV brutos em uma tabela analítica otimizada para:
- Análise exploratória de dados (EDA)
- Extração de features linguísticas
- Modelagem preditiva de recompra

---

## 📊 Dataset

**Fonte:** [Olist Brazilian E-Commerce Public Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)

**Arquivos utilizados:**
- `olist_customers_dataset.csv` - Dados dos clientes
- `olist_orders_dataset.csv` - Histórico de pedidos
- `olist_order_reviews_dataset.csv` - Reviews e avaliações
- Arquivos suplementares de produtos, pagamentos e geolocalização

---

## 🏗️ Arquitetura do Pipeline

```
CSV Files --> SQLite Staging --> SQL Transformations --> Analytical Table --> CSV Export
    |              |                    |                       |                |
  (Raw)      (Etapa 0)          (Etapas 1-5)        (customer_reviews_    (Python
                                                      repurchase)          Analysis)
```

### Etapas do Pipeline

1. **Etapa 0: Criação e Ingestão**
   - Criação do banco SQLite
   - Import de 9 arquivos CSV para tabelas staging

2. **Etapa 1: Identificação de Clientes Únicos**
   - Criação da dimensão de clientes (`dim_customers`)
   - Uso de `customer_unique_id` como identificador consistente

3. **Etapa 2: Histórico de Compras**
   - Agregação de pedidos por cliente
   - Cálculo de: total_orders, first_order_date, last_order_date

4. **Etapa 3: Variável de Recompra**
   - Criação de flag binário
   - **Regra:** 2+ pedidos = 1 (recomprou), 1 pedido = 0 (não recomprou)

5. **Etapa 4: Associação de Reviews**
   - Join: reviews → orders → customers
   - Seleção do **primeiro review** por cliente (evita data leakage)
   - Filtro: apenas reviews com texto válido

6. **Etapa 5: Tabela Analítica Final**
   - Integração de todos os componentes
   - Export para CSV

---

## 📁 Estrutura de Arquivos

```
Projeto reviews/
│
├── data/                              # Dados brutos (CSV)
│   ├── olist_customers_dataset.csv
│   ├── olist_orders_dataset.csv
│   ├── olist_order_reviews_dataset.csv
│   └── ... (outros arquivos)
│
├── olist_analytics.db                 # Banco SQLite (gerado)
├── customer_reviews_repurchase.csv    # Tabela final (gerado)
│
├── load_csv_to_sqlite.py              # Script 1: Ingestão
├── create_analytical_table.sql        # Script 2: Transformações SQL
├── export_final_table.py              # Script 3: Export
│
├── run_pipeline.py                    # Pipeline completo (orquestrador)
├── validate_results.py                # Testes de qualidade
├── verify_output.py                   # Verificação rápida
└── README.md                          # Esta documentação
```

---

## 🚀 Como Executar

### Pré-requisitos

```bash
# Python 3.8+
pip install pandas
```

### Execução Completa

```bash
# Executar pipeline completo (3 etapas automatizadas)
python run_pipeline.py
```

OU executar etapas individuais:

```bash
# Etapa 1: Ingestão dos CSVs
python load_csv_to_sqlite.py

# Etapa 2: Transformações SQL (manual via SQLite CLI ou script)
sqlite3 olist_analytics.db < create_analytical_table.sql

# Etapa 3: Export para CSV
python export_final_table.py
```

### Validação

```bash
# Executar suite de testes
python validate_results.py

# Verificação rápida
python verify_output.py
```

---

## 📈 Resultados

### Métricas Gerais

| Métrica | Valor |
|---------|-------|
| **Total de clientes** | 38,015 |
| **Clientes com recompra** | ~3,800 (10%) |
| **Taxa de recompra** | ~10% |
| **Média de pedidos/cliente** | ~1.1 |
| **Avaliação média** | ~4.1/5.0 |

### Estrutura da Tabela Final

| Coluna | Tipo | Descrição |
|--------|------|-----------|
| `customer_unique_id` | TEXT | ID único do cliente |
| `review_text` | TEXT | Texto completo do review |
| `review_score` | INTEGER | Nota de 1-5 |
| `review_date` | TIMESTAMP | Data de criação do review |
| `total_orders` | INTEGER | Total de pedidos do cliente |
| `repurchased` | INTEGER | Flag binário (0/1) |

### Distribuição de Recompra por Avaliação

| Score | Clientes | Taxa de Recompra |
|-------|----------|------------------|
| 1 ⭐ | ~4,000 | ~8% |
| 2 ⭐ | ~800 | ~9% |
| 3 ⭐ | ~1,500 | ~9% |
| 4 ⭐ | ~4,500 | ~10% |
| 5 ⭐ | ~27,000 | ~10% |

---

## ✅ Validação de Qualidade

### Testes Automatizados

O script `validate_results.py` executa 8 testes críticos:

1. ✅ **Estrutura do Banco** - Todas as tabelas criadas
2. ✅ **Um Review por Cliente** - Nenhuma duplicação
3. ✅ **Lógica de Recompra** - Regra de negócio correta
4. ✅ **Valores Nulos** - Sem nulls em campos-chave
5. ✅ **Qualidade do Texto** - Todos os reviews têm conteúdo
6. ✅ **Métricas de Negócio** - Estatísticas consistentes
7. ✅ **Distribuição por Score** - Análise segmentada
8. ✅ **Integridade do Export** - CSV corresponde ao DB

---

## 🔍 Decisões Metodológicas

### Por que usar apenas o primeiro review?

- **Evita data leakage temporal:** Review pode ser influenciado por compras posteriores
- **Mantém independência:** Cada cliente aparece uma vez (observações independentes)
- **Representa estado inicial:** Captura percepção do cliente na primeira experiência

### Por que excluir clientes sem reviews?

- **Foco da análise:** Características linguísticas do texto
- **Viabilidade técnica:** Impossível extrair features de texto inexistente
- **Qualidade dos dados:** Clientes com reviews são mais engajados

### Por que SQLite?

- **Portabilidade:** Arquivo único, sem servidor
- **Simplicidade:** Setup instantâneo
- **Performance:** Adequado para datasets de médio porte
- **Reprodutibilidade:** Fácil compartilhamento e versionamento

---

## 📚 Próximos Passos

### Análise Exploratória (Python)

```python
import pandas as pd

# Carregar dados
df = pd.read_csv('customer_reviews_repurchase.csv')

# Análise de sentimento
from textblob import TextBlob
df['sentiment'] = df['review_text'].apply(lambda x: TextBlob(x).sentiment.polarity)

# Features linguísticas
df['review_length'] = df['review_text'].str.len()
df['word_count'] = df['review_text'].str.split().str.len()

# etc...
```

### Modelagem Preditiva

1. **Feature Engineering:**
   - TF-IDF / Word2Vec / BERT embeddings
   - Comprimento do review, contagem de palavras
   - Sentimento, polaridade, subjetividade
   - N-gramas, POS tags

2. **Modelos:**
   - Regressão Logística (baseline interpretável)
   - Random Forest / XGBoost
   - Modelos de linguagem (BERT, RoBERTa)

3. **Avaliação:**
   - AUC-ROC, Precision, Recall
   - Análise de features mais importantes
   - Testes de significância estatística

---

## 📝 Notas Técnicas

### Considerações sobre Dados Desbalanceados

A taxa de recompra é ~10%, indicando **desbalanceamento de classes**. Para modelagem:
- Usar métricas adequadas (AUC-ROC, F1-Score)
- Considerar técnicas de balanceamento (SMOTE, class weights)
- Stratified sampling em train/test split

### Performance

- **Tempo de execução:** ~2-3 minutos (completo)
- **Tamanho do banco:** ~250 MB
- **Tamanho do CSV final:** ~15 MB

### Extensões Futuras

- [ ] Adicionar features de produtos (categoria, preço)
- [ ] Incluir dimensão temporal (sazonalidade)
- [ ] Análise de séries temporais de reviews
- [ ] Segmentação geográfica (por estado)

---

## 👤 Autor

Tony - Projeto de Análise de Dados: Reviews e Recompra

---

## 📄 Licença

Dataset: [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) (Olist)

---

**🎯 Objetivo alcançado:** Tabela analítica pronta para insights sobre como a experiência do cliente (expressa em reviews) impacta a probabilidade de recompra!
