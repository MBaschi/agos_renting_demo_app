"""
Agos Renting — Mobilità Flessibile
Mockup interattivo (Streamlit) del Piano Strategico "Formule e Sostituzione Veicoli".

Mostra la user experience su due lati:
  • CLIENTE  -> Switch 1.0 (crediti + veicolo temporaneo) e Switch 2.0 (rinnovo anticipato)
  • GESTORE  -> Fondo accantonamento, gestione richieste, remarketing veicoli rientrati, KPI

Avvio:  streamlit run app.py
"""
import os
import streamlit as st

import theme as T
from data import init_state
from views_client import render_client
from views_manager import render_manager

st.set_page_config(page_title="Agos Renting · Mobilità Flessibile",
                   page_icon="🚗", layout="wide")
st.markdown(T.CSS, unsafe_allow_html=True)
init_state()

# ---------------------------------------------------------------- Sidebar
with st.sidebar:
    if os.path.exists(T.LOGO_PATH):
        st.image(T.LOGO_PATH, width=150)
    st.markdown("### Mobilità Flessibile")
    st.caption("Prototipo — Piano Strategico Formule & Switch")

    st.markdown("---")
    role = st.radio("Punto di vista", ["👤 Cliente", "🛠️ Gestore del servizio"])

    st.markdown("---")
    if role.startswith("👤"):
        page = st.radio("Sezioni Cliente", [
            "🏠 La mia mobilità",
            "🔄 Switch 1.0 · Veicolo temporaneo",
            "♻️ Switch 2.0 · Rinnovo anticipato",
        ])
    else:
        page = st.radio("Sezioni Gestore", [
            "📊 Cruscotto & KPI",
            "🏦 Fondo accantonamento",
            "📥 Richieste Switch 1.0",
            "♻️ Remarketing Switch 2.0",
            "🤝 Partner gara (breve termine)",
        ])

    st.markdown("---")
    st.caption("Colori e identità: logo Agos Renting")

# ---------------------------------------------------------------- Routing
if role.startswith("👤"):
    render_client(page)
else:
    render_manager(page)
