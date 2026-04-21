import streamlit as st
import sqlite3
from datetime import datetime, date
import pandas as pd

st.set_page_config(page_title="Caio Logística", layout="centered")

st.markdown("""
    <style>
    .stApp { background-color: #e5ddd5; }
    .chat-card { background-color: #ffffff; padding: 15px; border-radius: 10px; border-left: 5px solid #075E54; margin-bottom: 10px; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }
    .stButton>button { width: 100%; background-color: #25D366; color: white; border-radius: 20px; border: none; font-weight: bold; }
    h2 { color: #075E54; text-align: center; }
    </style>
""", unsafe_allow_html=True)

st.markdown("<h2>📦 Fluxo de Esvaziamento</h2>", unsafe_allow_html=True)

conn = sqlite3.connect('logistica_caio.db', check_same_thread=False)
c = conn.cursor()
c.execute('CREATE TABLE IF NOT EXISTS fluxo (id INTEGER PRIMARY KEY AUTOINCREMENT, data TEXT, caixa TEXT, inicio TEXT, fim TEXT, total INTEGER, motivo TEXT, tempo_parado INTEGER)')
conn.commit()

aba1, aba2 = st.tabs(["📥 Registro", "📊 Relatórios"])

with aba1:
    st.markdown("<div class='chat-card'>", unsafe_allow_html=True)
    caixa = st.text_input("Identificação da Caixa", placeholder="Ex: Caixa 01")
    h_inicio = st.time_input("Início do esvaziamento")
    h_fim = st.time_input("Fim do esvaziamento")
    st.divider()
    motivo = st.selectbox("Motivo da Parada:", ["Nenhum (Fluxo Direto)", "Carregamento de Caminhão", "Descarregamento de Caminhão", "Esvaziando outras caixas", "Outros"])
    tempo_parado = st.number_input("Minutos parado", min_value=0, step=5)
    st.markdown("</div>", unsafe_allow_html=True)

    if st.button("💾 Salvar Registro"):
        dt_inicio = datetime.combine(date.today(), h_inicio)
        dt_fim = datetime.combine(date.today(), h_fim)
        if dt_fim > dt_inicio:
            t_total = int((dt_fim - dt_inicio).total_seconds() / 60)
            c.execute("INSERT INTO fluxo (data, caixa, inicio, fim, total, motivo, tempo_parado) VALUES (?,?,?,?,?,?,?)", (str(date.today()), caixa, str(h_inicio), str(h_fim), t_total, motivo, tempo_parado))
            conn.commit()
            st.success(f"✅ Salvo! Tempo total: {t_total} min")
        else:
            st.error("❌ Erro: O fim deve ser após o início.")

with aba2:
    df = pd.read_sql_query("SELECT * FROM fluxo", conn)
    if not df.empty:
        st.dataframe(df, use_container_width=True)
        st.markdown("### 📉 Paradas por Motivo")
        st.bar_chart(df.groupby('motivo')['tempo_parado'].sum())
    else:
        st.info("Aguardando registros...")
