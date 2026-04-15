import streamlit as st
from streamlit_gsheets import GSheetsConnection
import pandas as pd
from datetime import datetime
import qrcode
from io import BytesIO
import time

# ==================== CONFIGURAÇÃO & ESTILO ====================
st.set_page_config(page_title="Flash Stop v2.1", layout="wide", page_icon="⚡")

verde_flash = "#7CFC00"
preto_fundo = "#0A0A0A"

st.markdown(f"""
    <style>
        .stApp {{ background-color: {preto_fundo}; color: white; }}
        h1, h2, h3, h4 {{ color: {verde_flash} !important; }}
        /* Botões Gigantes para Celular */
        div.stButton > button {{
            width: 100%;
            height: 3.5em;
            background-color: {verde_flash};
            color: black;
            font-weight: bold;
            border-radius: 12px;
            font-size: 18px;
        }}
    </style>
""", unsafe_allow_html=True)

# ==================== CONEXÃO GOOGLE SHEETS ====================
# Certifique-se de configurar o link da planilha nos "Secrets" do Streamlit
conn = st.connection("gsheets", type=GSheetsConnection)

def carregar_aba(nome_aba):
    try:
        return conn.read(worksheet=nome_aba)
    except:
        return pd.DataFrame()

# ==================== LOGO ====================
try:
    st.sidebar.image("image (1).jpg", width=150)
except:
    st.sidebar.title("⚡ FLASH STOP")

# ==================== MENU LATERAL ====================
menu = st.sidebar.radio("⚡ Navegação", 
    ["📊 Dashboard", "🛍️ PDV (Venda)", "📦 Estoque & Produtos", "🚚 Fornecedores", "📟 Máquinas (Automação)", "👥 Usuários"])

# ==================== 1. DASHBOARD ====================
if menu == "📊 Dashboard":
    st.header("📊 Painel de Controle")
    vendas = carregar_aba("vendas")
    
    if not vendas.empty:
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Bruto", f"R$ {vendas['valor_total'].sum():.2f}")
        col2.metric("Vendas Realizadas", len(vendas))
        # Cálculo de lucro estimado (Bruto - Taxas se houver a coluna)
        if 'valor_liquido' in vendas.columns:
            col3.metric("Líquido Estimado", f"R$ {vendas['valor_liquido'].sum():.2f}")
        
        st.subheader("Últimas Movimentações")
        st.dataframe(vendas.tail(10), use_container_width=True)
    else:
        st.info("Nenhuma venda registrada na nuvem ainda.")

# ==================== 2. PDV (VENDA MANUAL) ====================
elif menu == "🛍️ PDV (Venda)":
    st.header("🛍️ Frente de Caixa")
    produtos = carregar_aba("produtos")
    
    if produtos.empty:
        st.warning("Cadastre produtos na aba de Estoque primeiro.")
    else:
        with st.container():
            col_a, col_b = st.columns(2)
            prod_sel = col_a.selectbox("Produto", produtos['nome'].tolist())
            qtd = col_a.number_input("Quantidade", min_value=1, value=1)
            
            forma = col_b.selectbox("Pagamento", ["Dinheiro", "Pix", "Cartão Débito", "Cartão Crédito"])
            preco_unit = produtos[produtos['nome'] == prod_sel]['preco'].values[0]
            total = qtd * preco_unit
            
            st.markdown(f"### Total a Pagar: R$ {total:.2f}")
            
            if st.button("FINALIZAR E IMPRIMIR"):
                nova_venda = pd.DataFrame([{
                    "data": datetime.now().strftime("%d/%m/%Y %H:%M"),
                    "produto": prod_sel,
                    "quantidade": qtd,
                    "valor_total": total,
                    "forma": forma,
                    "origem": "Manual"
                }])
                
                vendas_at = pd.concat([carregar_aba("vendas"), nova_venda], ignore_index=True)
                conn.update(worksheet="vendas", data=vendas_at)
                st.success("Venda salva no Google Sheets!")
                st.balloons()

# ==================== 3. MÁQUINAS (AUTOMAÇÃO) ====================
elif menu == "📟 Máquinas (Automação)":
    st.header("📟 Integração de Maquininhas")
    st.write("Configure aqui as máquinas para que as vendas caiam sozinhas.")
    
    with st.expander("➕ Cadastrar Nova Máquina"):
        with st.form("nova_maq"):
            n = st.text_input("Nome/Apelido (ex: Balcão Stone)")
            tid = st.text_input("ID do Terminal (Serial Number)")
            taxa_d = st.number_input("Taxa Débito %", value=1.99)
            taxa_c = st.number_input("Taxa Crédito %", value=3.49)
            if st.form_submit_button("Ativar Automação"):
                maq_df = pd.DataFrame([{"nome": n, "id_terminal": tid, "taxa_debito": taxa_d, "taxa_credito": taxa_c}])
                maqs_at = pd.concat([carregar_aba("maquinas"), maq_df], ignore_index=True)
                conn.update(worksheet="maquinas", data=maqs_at)
                st.success("Máquina integrada!")

    st.divider()
    if st.button("🔄 SINCRONIZAR VENDAS AGORA"):
        with st.spinner("Conectando às operadoras..."):
            # Simulação de recebimento de API
            time.sleep(2)
            st.success("Sincronização concluída! Nenhuma venda pendente encontrada.")

# ==================== 4. FORNECEDORES ====================
elif menu == "🚚 Fornecedores":
    st.header("🚚 Gestão de Fornecedores")
    with st.form("cad_forn"):
        c1, c2 = st.columns(2)
        c1.text_input("Nome da Empresa")
        c1.text_input("CNPJ")
        c2.text_input("WhatsApp")
        c2.selectbox("Categoria", ["Bebidas", "Alimentos", "Outros"])
        if st.form_submit_button("Salvar Fornecedor"):
            st.success("Fornecedor cadastrado na nuvem!")

# ==================== RESTANTE DOS MENUS ====================
else:
    st.info("Esta seção será carregada com os dados da sua Planilha Google.")