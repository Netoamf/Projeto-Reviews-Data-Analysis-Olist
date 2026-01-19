# Projeto: Decodificando a Voz do Cliente para Recompra
> **Transformando reviews textuais em inteligência de negócio.**

---

## 🎯 Resumo Executivo

Este projeto utiliza engenharia de dados e análise estatística para responder a uma pergunta crucial: **"O que o texto do review nos diz sobre a recompra que a nota (estrelas) não conta?"**

Processamos **~38.000 clientes** do Olist, cruzando histórico de transações com processamento de linguagem natural (NLP). O resultado é uma camada de inteligência que identifica quais palavras e padrões linguísticos sinalizam fidelidade ou risco de churn, mesmo quando a nota atribuída é alta.

**Principal Conclusão:** A linguagem é um preditor incremental poderoso. Clientes que utilizam adjetivos descritivos têm **5.7%** mais chance de recompra do que a média, enquanto o uso excessivo de perguntas ou dúvida sinaliza queda de **10%** na retenção.

---

## 💡 Principais Insights de Negócio

### 1. O "Score Paradox"
- **O que é:** A nota (1 a 5) é o sinal mais óbvio, mas é "surda" para nuances. Muitos clientes dão nota 5 mas nunca voltam.
- **A descoberta:** Ao controlar pela nota (comparando apenas clientes que deram 5 estrelas), o texto continua diferenciando quem volta.
- **Ação:** Não confie apenas no NPS/Score. Monitore a *riqueza do texto*.

### 2. Drivers de Fidelidade (Sinais Verdes ✅)
Estes elementos linguísticos aumentam a probabilidade de um cliente comprar novamente:
- **Adjetivos (+5.7%):** Descrições ricas indicam engajamento cognitivo com o produto.
- **Uso de Caixa Alta (+5.1%):** Em contextos positivos, DENOTA ENTUSIASMO genuíno.
- **Exclamações (+3.7%):** Sinalizam intensidade emocional positiva.

### 3. Sinais de Alerta (Sinais Vermelhos 🚩)
Mesmo em reviews "bons", estes padrões indicam risco:
- **Perguntas (-10.0%):** Dúvidas não resolvidas ou incerteza no pós-venda matam a recompra.
- **Linguagem Evasiva/Subjetiva:** "Eu acho", "Talvez" indicam experiência morna, insuficiente para gerar hábito.

---

## 🛠️ Visão Técnica do Pipeline

Para chegar nesses insights, construímos uma arquitetura de dados robusta e auditável.

### O Pipeline de Dados
Seguimos uma arquitetura **ELT (Extract, Load, Transform)** estruturada:

1.  **Ingestão (Data Lake):** Consolidação de 9 tabelas de dados brutos (Clientes, Pedidos, Reviews, etc.).
2.  **Staging (SQLite):** Criação de banco de dados local para transformações performáticas.
3.  **Modelagem e Limpeza:**
    - Filtragem para **clientes únicos** (evitando contagem dupla).
    - Seleção do **primeiro review** para evitar vazamento de dados futuros (Data Leakage).
    - Engenharia de Features: Cálculo de `Total Orders`, `Repurchase Flag`.
4.  **NLP (Processamento de Linguagem Natural):**
    - Extração de 20+ features textuais (Contagem de palavras, razão de adjetivos, polaridade).
    - Normalização e limpeza de texto.
5.  **Análise Estatística:** Regressão Logística para isolar o impacto marginal de cada palavra, controlando estatisticamente pelo Score.

### Estrutura do Repositório
Para a equipe técnica, o projeto mantém a seguinte organização:
- `data/`: Dados brutos.
- `analysis_output/`: Tabelas processadas e relatórios estatísticos.
- `models/`: Scripts de regressão e validação.
- `dashboard_app.py`: Aplicação interativa em Streamlit.
- `README_TECHNICAL.md`: Documentação técnica detalhada legada.

---

## 📊 Dashboard Interativo

Uma ferramenta para exploração destes dados está disponível para os times de Produto e CX.

**Funcionalidades:**
- **KPIs em Tempo Real:** Taxa de recompra e métricas linguísticas.
- **Drivers Linguísticos:** Visualização dos fatores de impacto.
- **Simulador de Cenários:** Filtro "Controle por Nota" para análise incremental.

### Como Acessar
```bash
# Instalar dependências
pip install -r requirements.txt

# Executar
streamlit run dashboard_app.py
```

---

## 🚀 Recomendações Estratégicas

1.  **Segmentação Inteligente:** Criar cluster "Cliente Descritivo" (High Adjective Ratio) para campanhas de fidelidade VIP.
2.  **Atendimento Proativo:** Automatizar alertas para reviews com **Perguntas (?)**, independentemente da nota. A dúvida é o maior inimigo da recompra.
3.  **Incentivo ao Review:** Mudar o copy do e-mail de avaliação. Em vez de "Dê uma nota", use "Conte detalhes da sua experiência". Mais texto = Mais dados = Maior predição.

---
**Status do Projeto:** Concluído e Validado (Janeiro/2026)
**Autor:** Tony
**Documentação Técnica Completa:** [Ver README Técnico](README_TECHNICAL.md)
