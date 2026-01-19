
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# --- CONFIGURAÇÃO DA PÁGINA ---
st.set_page_config(
    page_title="Dashboard de Análise de Recompra",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- CSS PERSONALIZADO (Minimalista) ---
st.markdown("""
<style>
    .metric-card {
        background-color: #f0f2f6;
        border-radius: 10px;
        padding: 20px;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .metric-label {
        font-size: 14px;
        color: #555;
        font-weight: 600;
        text-transform: uppercase;
    }
    .metric-value {
        font-size: 32px;
        font-weight: bold;
        color: #000;
        margin: 10px 0;
    }
    div.block-container {
        padding-top: 2rem;
    }
</style>
""", unsafe_allow_html=True)

# --- FUNÇÃO DE CARREGAMENTO DE DADOS ---
@st.cache_data
def load_data():
    # Caminho relativo conforme estrutura do projeto
    file_path = "analysis_output/03_features_extracted.csv"
    try:
        df = pd.read_csv(file_path)
        
        # Mapeamento para legibilidade
        df['repurchase_label'] = df['repurchased'].map({1: 'Com Recompra', 0: 'Sem Recompra'})
        
        # Garantir tipos de dados
        df['review_score'] = df['review_score'].astype(int)
        
        return df
    except FileNotFoundError:
        st.error(f"Arquivo não encontrado: {file_path}. Verifique se o pipeline de análise foi executado.")
        return pd.DataFrame()

# --- CARREGAR DADOS ---
df_full = load_data()

if df_full.empty:
    st.stop()

# --- SIDEBAR (FILTROS) ---
st.sidebar.header("Filtros")

# Filtro 1: Status de Recompra
status_options = ["Todos", "Com Recompra", "Sem Recompra"]
selected_status = st.sidebar.radio("Status de Recompra", status_options)

# Filtro 2: Controle por Nota (Análise Incremental)
control_by_score = st.sidebar.checkbox("Controlar por Nota (Análise Incremental)", value=False)

if control_by_score:
    selected_score = st.sidebar.selectbox("Selecionar Nota para Análise", [5, 4, 3, 2, 1], index=0)
else:
    # Filtro Original: Nota Mínima
    min_score = st.sidebar.slider("Nota Mínima do Review", 1, 5, 1)

# --- APLICAR FILTROS ---
df_filtered = df_full.copy()

if selected_status == "Com Recompra":
    df_filtered = df_filtered[df_filtered['repurchased'] == 1]
elif selected_status == "Sem Recompra":
    df_filtered = df_filtered[df_filtered['repurchased'] == 0]

if control_by_score:
    df_filtered = df_filtered[df_filtered['review_score'] == selected_score]
else:
    df_filtered = df_filtered[df_filtered['review_score'] >= min_score]

# --- BLOCO 1: KPI CARDS ---
st.subheader("Visão Geral")

# Cálculos
total_clientes = len(df_filtered)
if total_clientes > 0:
    # Taxa de recompra calculada sobre o filtro atual (pode ser 100% ou 0% se filtrar por status)
    recompra_rate = (df_filtered['repurchased'].sum() / total_clientes) * 100
    avg_score = df_filtered['review_score'].mean()
    avg_length = df_filtered['word_count'].mean()
    avg_intensity = df_filtered['intensifier_ratio'].mean()
else:
    recompra_rate = 0
    avg_score = 0
    avg_length = 0
    avg_intensity = 0

col1, col2, col3, col4 = st.columns(4)

def metric_card(col, label, value, fmt="{:.1f}"):
    with col:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{fmt.format(value)}</div>
        </div>
        """, unsafe_allow_html=True)

metric_card(col1, "Taxa de Recompra", recompra_rate, "{:.1f}%")
metric_card(col2, "Nota Média do Review", avg_score, "{:.2f}")
metric_card(col3, "Comprimento Médio (palavras)", avg_length, "{:.1f}")

if control_by_score:
    label_intensity = "Intensidade (Incremental)"
else:
    label_intensity = "Intensidade Linguística"
metric_card(col4, label_intensity, avg_intensity, "{:.3f}")

st.markdown("---")

# --- BLOCO 2: DRIVERS LINGUÍSTICOS ---
st.subheader("Drivers Linguísticos de Recompra")

# Definição dos boxplots
features_config = [
    {"col": "word_count", "title": "Comprimento do Review"},
    {"col": "adjective_ratio", "title": "Uso de Adjetivos"},
    {"col": "adverb_ratio", "title": "Uso de Advérbios"},
    {"col": "intensifier_ratio", "title": "Uso de Intensificadores"},
]

# Layout em grid 2x2 ou 4 colunas (Prompt pede "exatamente quatro gráficos", layout livre mas boxplot obrigatório)
# Usaremos 4 colunas lado a lado para aproveitar o layout wide, ou 2 colunas com 2 linhas se ficar apertado.
# Como temos espaço wide, vamos tentar 4 colunas.
cols_plots = st.columns(4)

color_map = {'Com Recompra': '#2ecc71', 'Sem Recompra': '#e74c3c'}

for i, config in enumerate(features_config):
    with cols_plots[i]:
        fig = px.box(
            df_filtered, 
            x='repurchase_label', 
            y=config['col'],
            title=config['title'],
            color='repurchase_label',
            color_discrete_map=color_map,
            points=False # Remove pontos para visual mais limpo, boxplot puro
        )
        # Customização para clareza
        fig.update_layout(
            xaxis_title=None,
            yaxis_title=None,
            showlegend=False,
            margin=dict(l=20, r=20, t=40, b=20),
            height=300
        )
        st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# --- BLOCO 3: CONTEXTO (NOTA) ---
st.subheader("Contexto: Nota do Review vs Recompra")

col_ctx_text, col_ctx_plot = st.columns([1, 2])

with col_ctx_text:
        if control_by_score:
            st.info(
                f"""
                **Interpretação (Nota Fixa: {selected_score})**
                
                Mesmo entre clientes que deram a mesma nota, a linguagem pode revelar nuances comportamentais.
                Observe se há diferenças na intensidade ou no comprimento do texto entre os grupos, 
                o que indicaria sinais adicionais além da pontuação numérica.
                """
            )
        else:
            st.info(
                """
                **Interpretação**
                
                A nota do review é o principal sinal de recompra. 
                No entanto, mesmo entre clientes igualmente satisfeitos, a forma como o feedback é escrito revela nuances comportamentais que ajudam a diferenciar padrões de recompra.
                """
            )

with col_ctx_plot:
    fig_score = px.box(
        df_filtered,
        x='review_score',
        y='repurchase_label', # Orientação horizontal para variar e comparar com o texto
        orientation='h',
        title="Distribuição da Nota do Review por Status de Recompra",
        color='repurchase_label',
        color_discrete_map=color_map,
        points=False
    )
    fig_score.update_layout(
        xaxis_title="Nota (1-5)",
        yaxis_title=None,
        showlegend=False,
        height=300
    )
    st.plotly_chart(fig_score, use_container_width=True)

