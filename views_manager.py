"""Vista GESTORE del servizio del mockup Agos Renting."""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go

import theme as T
from data import classify_return


def _hero(title, subtitle):
    st.markdown(f"<div class='hero'><h1>{title}</h1><p>{subtitle}</p></div>",
                unsafe_allow_html=True)


def _fund_flows(f):
    """Calcola entrate/uscite mensili del Fondo accantonamento."""
    entrate = f["subscribers"] * f["monthly_fee"]
    users = f["subscribers"] * f["usage_rate"]
    uscite_noleggi = users * f["avg_cost_user"]
    uscite = uscite_noleggi + f["voucher_out"]
    return entrate, uscite, users, uscite_noleggi


# ============================================================== Cruscotto
def page_dashboard():
    f = st.session_state.fund
    _hero("📊 Cruscotto Servizio Flessibile",
          "Salute economica delle formule Switch e attività sulla flotta.")
    entrate, uscite, users, _ = _fund_flows(f)
    margine = entrate - uscite

    a, b, d, e = st.columns(4)
    a.metric("Abbonati Switch 1.0", f"{f['subscribers']:,}".replace(",", "."))
    b.metric("Ricavi ricorrenti / mese", f"{entrate:,.0f} €".replace(",", "."))
    d.metric("Tasso di utilizzo", f"{f['usage_rate']*100:.0f}%",
             help="Abbonati che usano il servizio nel mese")
    e.metric("Margine fondo / mese", f"{margine:,.0f} €".replace(",", "."),
             delta="auto-sostenibile" if margine > 0 else "in deficit")

    st.markdown("<hr>", unsafe_allow_html=True)
    l, r = st.columns([1, 1])
    with l:
        st.markdown("#### Adesione formule")
        fig = go.Figure(go.Bar(
            x=["Switch 1.0", "Switch 2.0", "Solo NLT base"],
            y=[1280, 540, 2110],
            marker_color=[T.TEAL, T.TEAL_DARK, "#C9DBDC"]))
        fig.update_layout(height=260, margin=dict(l=0, r=0, t=10, b=0),
                          plot_bgcolor="white", yaxis_title="Clienti")
        st.plotly_chart(fig, width='stretch')
    with r:
        st.markdown("#### Richieste Switch 1.0 per esigenza")
        fig = go.Figure(go.Pie(
            labels=["Furgone/commerciale", "Termica viaggio", "Utilitaria città",
                    "SUV vacanza", "Sostitutiva"],
            values=[34, 22, 18, 14, 12], hole=.5,
            marker_colors=[T.TEAL_DEEP, T.TEAL, T.TEAL_DARK, T.GOLD, T.RED]))
        fig.update_layout(height=260, margin=dict(l=0, r=0, t=10, b=0))
        st.plotly_chart(fig, width='stretch')


# ============================================================== Fondo accantonamento
def page_fund():
    f = st.session_state.fund
    _hero("🏦 Fondo accantonamento di Mobilità",
          "Tutte le quote confluiscono in un'unica cassa: chi non usa il servizio "
          "finanzia chi lo usa. Così la formula si auto-sostiene.")

    st.markdown("#### Simula i parametri del fondo")
    c1, c2, c3, c4 = st.columns(4)
    f["subscribers"] = c1.slider("Abbonati", 200, 5000, f["subscribers"], step=20)
    f["monthly_fee"] = c2.slider("Quota €/mese", 10, 60, f["monthly_fee"])
    f["usage_rate"] = c3.slider("Tasso utilizzo", 0.05, 0.80, f["usage_rate"])
    f["avg_cost_user"] = c4.slider("Costo medio utente €", 30, 160, f["avg_cost_user"])

    entrate, uscite, users, uscite_noleggi = _fund_flows(f)
    margine = entrate - uscite

    st.markdown("<hr>", unsafe_allow_html=True)
    a, b, d, e = st.columns(4)
    a.metric("Entrate (premi)", f"{entrate:,.0f} €".replace(",", "."))
    b.metric("Uscite totali", f"{uscite:,.0f} €".replace(",", "."),
             help="Noleggi breve termine + franchigie + voucher")
    d.metric("Utenti attivi/mese", f"{users:,.0f}".replace(",", "."))
    e.metric("Risultato mensile", f"{margine:,.0f} €".replace(",", "."),
             delta="✅ sostenibile" if margine >= 0 else "⚠️ deficit",
             delta_color="normal" if margine >= 0 else "inverse")

    # Waterfall entrate -> uscite -> margine
    st.markdown("#### Flusso del fondo")
    fig = go.Figure(go.Waterfall(
        orientation="v",
        measure=["relative", "relative", "relative", "total"],
        x=["Premi abbonamenti", "Noleggi breve termine", "Voucher partner", "Margine"],
        y=[entrate, -uscite_noleggi, -f["voucher_out"], 0],
        connector={"line": {"color": T.MUTED}},
        increasing={"marker": {"color": T.TEAL}},
        decreasing={"marker": {"color": T.RED}},
        totals={"marker": {"color": T.TEAL_DEEP}}))
    fig.update_layout(height=320, margin=dict(l=0, r=0, t=10, b=0), plot_bgcolor="white")
    st.plotly_chart(fig, width='stretch')

    st.info("💡 **Auto-sostenibilità**: con tasso di utilizzo "
            f"**{f['usage_rate']*100:.0f}%**, le quote di chi non usa il servizio "
            "coprono i costi vivi di chi lo usa, diluendo il rischio su tutta la base "
            "abbonati e proteggendo il margine Agos.")


# ============================================================== Richieste
def page_requests():
    _hero("📥 Gestione richieste Switch 1.0",
          "Approva le prenotazioni e assegna il partner di noleggio a breve termine.")

    pending = [b for b in st.session_state.bookings if b["stato"] == "Da approvare"]
    done = [b for b in st.session_state.bookings if b["stato"] != "Da approvare"]

    st.markdown(f"#### 🔔 Da approvare ({len(pending)})")
    if not pending:
        st.success("Nessuna richiesta in attesa.")
    for b in pending:
        with st.container(border=True):
            c1, c2, c3 = st.columns([2, 2, 1.2])
            ritiro = f" · 📅 dal {b['ritiro']}" if b.get("ritiro") else ""
            c1.markdown(f"**{b['id']}** · {b['cliente']}<br>"
                        f"<span class='small'>{b['veicolo']} · {b['need']} · "
                        f"{b['gg']} gg{ritiro}</span>",
                        unsafe_allow_html=True)
            c2.markdown(f"Costo **{b['costo']} €** · crediti −{b['credito']} € · "
                        f"integrazione **{b['extra']} €**")
            partner = c3.selectbox("Partner", ["MoveFast Rent", "EuropRent", "CityGo"],
                                   key=f"p_{b['id']}", label_visibility="collapsed")
            if c3.button("Approva ▶", key=f"ok_{b['id']}", width='stretch'):
                b["stato"] = "Confermato"
                b["partner"] = partner
                st.rerun()

    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("#### ✅ Storico richieste")
    df = pd.DataFrame(st.session_state.bookings)[
        ["id", "cliente", "veicolo", "gg", "costo", "credito", "extra", "partner", "stato"]]
    st.dataframe(df.rename(columns={
        "id": "ID", "cliente": "Cliente", "veicolo": "Veicolo", "gg": "Giorni",
        "costo": "Costo €", "credito": "Crediti €", "extra": "Extra €",
        "partner": "Partner", "stato": "Stato"}),
        width='stretch', hide_index=True)


# ============================================================== Remarketing
def page_remarketing():
    _hero("♻️ Remarketing Switch 2.0",
          "Matrice di destinazione dei veicoli rientrati al 36° mese, per massimizzare "
          "il valore residuo.")

    rows = []
    for v in st.session_state.returns:
        cls = classify_return(v["anni"], v["km"])
        rows.append({**v, **cls})

    a, b, d = st.columns(3)
    top = sum(1 for r in rows if r["cat"].startswith("Top"))
    med = sum(1 for r in rows if r["cat"].startswith("Usato Medium"))
    bas = len(rows) - top - med
    a.metric("Top Usato → NLT/Dealer", top)
    b.metric("Medium → Aste B2B", med)
    d.metric("Basic → Export", bas)

    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("#### Veicoli rientrati")
    for r in rows:
        with st.container(border=True):
            c1, c2, c3 = st.columns([2, 2, 1.4])
            c1.markdown(f"**🚗 {r['veicolo']}**<br>"
                        f"<span class='small'>{r['anni']} anni · "
                        f"{r['km']:,} km · {r['stato']}</span>".replace(",", "."),
                        unsafe_allow_html=True)
            c2.markdown(f"<span class='badge {r['badge']}'>{r['cat']}</span><br>"
                        f"<span class='small'>{r['canale']}</span>",
                        unsafe_allow_html=True)
            c3.markdown(f"Valore residuo stimato<br><b style='color:{T.TEAL_DARK};"
                        f"font-size:1.2rem'>{r['valore']*100:.0f}%</b>",
                        unsafe_allow_html=True)

    st.caption("Idoneità re-immissione NLT Usato: età < 3 anni **e** km < 60.000 "
               "(parametri rigidi del Piano Strategico).")


# ============================================================== Partner gara
def page_partners():
    _hero("🤝 Criteri gara · Partner breve termine",
          "Agos non possiede flotta a breve termine: il servizio è erogato da un "
          "partner selezionato tramite gara d'appalto.")

    criteria = [
        ("📍 Capillarità della rete",
         "Presenza nazionale: aeroporti, stazioni, centri urbani.", 92),
        ("🚐 Varietà e modernità flotta",
         "Elettriche, termiche (utilitarie→SUV), commerciali leggeri disponibili subito.", 85),
        ("💶 Flessibilità contrattuale e tariffe",
         "Accordi quadro, tariffe predefinite esenti da picchi stagionali.", 78),
        ("🔌 Integrazione digitale (API)",
         "API per prenotazione integrata nell'ecosistema Agos.", 88),
        ("🛟 Assistenza clienti H24",
         "Gestione sinistri e guasti semplificata, copertura 24/7.", 95),
        ("🛡️ Pacchetto assicurativo incluso",
         "Kasko, cristalli, azzeramento franchigia nella tariffa concordata.", 80),
    ]
    cols = st.columns(2)
    for i, (title, desc, score) in enumerate(criteria):
        with cols[i % 2]:
            st.markdown(f"<div class='card'><h3>{title}</h3>"
                        f"<div class='small'>{desc}</div></div>", unsafe_allow_html=True)
            st.progress(score / 100, text=f"Peso/copertura attesa: {score}%")
            st.write("")


def render_manager(page):
    if page.startswith("📊"):
        page_dashboard()
    elif page.startswith("🏦"):
        page_fund()
    elif page.startswith("📥"):
        page_requests()
    elif page.startswith("♻️"):
        page_remarketing()
    else:
        page_partners()
