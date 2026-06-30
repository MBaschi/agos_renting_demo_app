"""Vista CLIENTE del mockup Agos Renting."""
from datetime import date, timedelta

import streamlit as st
import pandas as pd
import plotly.graph_objects as go

import theme as T
from data import FLEET, NEEDS, VOUCHER_PARTNERS, classify_return


def _hero(title, subtitle):
    st.markdown(f"<div class='hero'><h1>{title}</h1><p>{subtitle}</p></div>",
                unsafe_allow_html=True)


def _card(col, title, value, sub=""):
    col.markdown(
        f"<div class='card'><h3>{title}</h3><div class='big'>{value}</div>"
        f"<div class='sub'>{sub}</div></div>", unsafe_allow_html=True)


# ============================================================== Dashboard
def page_home():
    c = st.session_state.client
    sw1 = st.session_state.sw1
    _hero(f"Ciao {c['name'].split()[0]} 👋",
          "La tua mobilità Agos, sempre flessibile: scegli il veicolo giusto per ogni esigenza.")

    a, b, d, e = st.columns(4)
    _card(a, "Il tuo veicolo NLT", c["vehicle"].split(" (")[0], f"Targa {c['plate']}")
    months_left = c["contract_months"] - c["months_elapsed"]
    _card(b, "Contratto", f"{c['months_elapsed']}/{c['contract_months']} mesi",
          f"{months_left} mesi al termine")
    _card(d, "Crediti Switch 1.0", f"{sw1['balance']} €", "saldo mobilità disponibile")
    elig = "✅ Attivabile" if c["months_elapsed"] >= 36 and c["contract_months"] >= 48 else "🔒 Non ancora"
    _card(e, "Switch 2.0", elig, "rinnovo anticipato senza penale")

    st.markdown("<hr>", unsafe_allow_html=True)
    l, r = st.columns([1.3, 1])
    with l:
        st.markdown("#### Cosa puoi fare oggi")
        st.markdown(
            "- 🔄 **Switch 1.0** — Ti serve un *furgone* per un trasloco o un'auto "
            "*termica* per un viaggio lungo? Usa i tuoi crediti e prenota un veicolo "
            "temporaneo in pochi tap.\n"
            "- ♻️ **Switch 2.0** — Hai superato il 36° mese: puoi **cambiare auto ora**, "
            "senza penale di estinzione, sottoscrivendo un nuovo NLT.\n"
            "- 🎁 **Crediti che non scadono** — I crediti non usati si conservano, "
            "coprono eventuali danni alla riconsegna o diventano **voucher** (IKEA, Unieuro)."
        )
    with r:
        st.markdown("#### Andamento crediti")
        hist = pd.DataFrame(st.session_state.client_history)
        fig = go.Figure(go.Scatter(
            x=hist["data"], y=hist["saldo"], mode="lines+markers",
            line=dict(color=T.TEAL, width=3), fill="tozeroy",
            fillcolor="rgba(27,174,182,.15)"))
        fig.update_layout(height=230, margin=dict(l=0, r=0, t=10, b=0),
                          yaxis_title="Crediti (€)", plot_bgcolor="white")
        st.plotly_chart(fig, width='stretch')


# ============================================================== Switch 1.0
def page_switch1():
    sw1 = st.session_state.sw1
    _hero("🔄 Switch 1.0 · Veicolo temporaneo",
          "Mobilità on-demand a breve termine, pagata con i crediti del tuo abbonamento.")

    a, b, d = st.columns(3)
    _card(a, "Saldo crediti", f"{sw1['balance']} €", "subito spendibili")
    _card(b, "Abbonamento", f"{sw1['monthly_credit']} €/mese",
          "convertiti in crediti mobilità")
    _card(d, "Crediti usati", f"{sw1['used_total']} €", "da inizio adesione")

    st.markdown("<hr>", unsafe_allow_html=True)
    left, right = st.columns([1.15, 1])

    # ---- Flusso di prenotazione -------------------------------------
    with left:
        st.markdown("### 📅 Prenota un veicolo temporaneo")
        need = st.selectbox("Di cosa hai bisogno?", NEEDS)
        veh = st.selectbox("Veicolo", list(FLEET.keys()))
        c1, c2 = st.columns(2)
        days = c1.number_input("Giorni", 1, 60, 3)
        city = c2.selectbox("Ritiro", ["Milano Centrale", "Roma Fiumicino",
                                       "Torino Porta Nuova", "Napoli", "Bologna"])
        c3, c4 = st.columns(2)
        pickup = c3.date_input("Data di ritiro", value=date.today() + timedelta(days=2),
                               min_value=date.today())
        ret = pickup + timedelta(days=int(days))
        c4.markdown(f"<div class='small' style='margin-top:6px'>Riconsegna prevista</div>"
                    f"<b>{ret.strftime('%d/%m/%Y')}</b>", unsafe_allow_html=True)

        day_rate = FLEET[veh]["day"]
        cost = day_rate * days
        credit_used = min(cost, sw1["balance"])
        extra = max(0, cost - credit_used)

        st.markdown(
            f"<div class='card'>"
            f"<h3>{FLEET[veh]['emoji']} {veh}</h3>"
            f"<div class='small'>{day_rate} €/giorno × {days} gg · ritiro {city}</div>"
            f"<div class='small'>📅 {pickup.strftime('%d/%m/%Y')} → "
            f"{ret.strftime('%d/%m/%Y')}</div>"
            f"<hr>"
            f"<div>Costo noleggio: <b>{cost} €</b></div>"
            f"<div>Coperto dai crediti: <b style='color:{T.TEAL_DARK}'>−{credit_used} €</b></div>"
            f"<div>Integrazione a tuo carico: "
            f"<b style='color:{T.RED}'>{extra} €</b></div>"
            f"</div>", unsafe_allow_html=True)

        if st.button("✅ Conferma prenotazione", type="primary", width='stretch'):
            sw1["balance"] -= credit_used
            sw1["used_total"] += credit_used
            st.session_state.bookings.append({
                "id": f"BK-{1045 + len(st.session_state.bookings)}",
                "cliente": st.session_state.client["name"], "veicolo": veh,
                "need": need[:28], "gg": int(days), "costo": cost,
                "credito": credit_used, "extra": extra, "partner": "—",
                "ritiro": pickup.strftime("%d/%m/%Y"),
                "riconsegna": ret.strftime("%d/%m/%Y"),
                "stato": "Da approvare"})
            st.success(f"Richiesta inviata! Crediti scalati: {credit_used} €. "
                       f"Integrazione {extra} €. La trovi nello storico e in attesa "
                       f"di assegnazione partner lato gestore.")

    # ---- Crediti residui: spese auto / voucher / danni ---------------
    with right:
        st.markdown("### 🎁 Usa i crediti residui")
        st.caption("I crediti non scadono. Oltre ai voucher partner puoi usarli per i "
                   "costi vivi dell'auto: **franchigia su sinistri**, **bollo** e danni "
                   "alla riconsegna.")
        dest = st.radio("Destinazione crediti", [
            "🛡️ Franchigia su sinistro",
            "🚗 Bollo auto",
            "🔧 Danni alla riconsegna",
            "🎁 Voucher partner (IKEA, Unieuro…)",
        ])
        bal = int(st.session_state.sw1["balance"])

        if dest.startswith("🎁"):
            partner = st.selectbox("Partner", list(VOUCHER_PARTNERS.keys()))
            amount = st.slider("Crediti da convertire (€)", 0, bal, min(50, bal))
            bonus = VOUCHER_PARTNERS[partner]["bonus"]
            value = round(amount * (1 + bonus))
            st.markdown(
                f"<div class='card'>{VOUCHER_PARTNERS[partner]['emoji']} "
                f"Voucher <b>{partner}</b>"
                f"<div class='big'>{value} €</div>"
                f"<div class='sub'>{amount} € crediti + {int(bonus*100)}% bonus co-marketing</div>"
                f"</div>", unsafe_allow_html=True)
            if st.button("Genera voucher", width='stretch') and amount > 0:
                st.session_state.sw1["balance"] -= amount
                st.success(f"Voucher {partner} da {value} € generato!")
        else:
            if "Franchigia" in dest:
                label, title = "franchigia del sinistro", "🛡️ Franchigia sinistro"
            elif "Bollo" in dest:
                label, title = "bollo auto annuale", "🚗 Bollo auto"
            else:
                label, title = "copertura danni alla riconsegna", "🔧 Danni riconsegna"
            amount = st.slider("Crediti da utilizzare (€)", 0, bal, min(50, bal))
            st.markdown(
                f"<div class='card'><h3>{title}</h3>"
                f"<div class='big'>{amount} €</div>"
                f"<div class='sub'>valore pieno 1:1 · nessuna commissione</div></div>",
                unsafe_allow_html=True)
            if st.button("Applica crediti", width='stretch') and amount > 0:
                st.session_state.sw1["balance"] -= amount
                st.success(f"{amount} € di crediti applicati alla {label}.")

    # ---- Storico ----------------------------------------------------
    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("### 📜 Storico crediti")
    df = pd.DataFrame(st.session_state.client_history)
    df["delta"] = df["delta"].map(lambda x: f"+{x}" if x > 0 else str(x))
    st.dataframe(df.rename(columns={"data": "Data", "voce": "Movimento",
                                    "delta": "Δ €", "saldo": "Saldo €"}),
                 width='stretch', hide_index=True)


# ============================================================== Switch 2.0
def page_switch2():
    c = st.session_state.client
    _hero("♻️ Switch 2.0 · Rinnovo anticipato",
          "Per contratti ≥ 48 mesi: cambia veicolo dopo il 36° mese, senza penale.")

    eligible = c["months_elapsed"] >= 36 and c["contract_months"] >= 48
    a, b, d = st.columns(3)
    _card(a, "Mesi trascorsi", f"{c['months_elapsed']} mesi",
          "soglia: 36 mesi")
    _card(b, "Durata contratto", f"{c['contract_months']} mesi", "requisito: ≥ 48")
    _card(d, "Diritto al cambio", "✅ Attivo" if eligible else "🔒 Bloccato",
          "senza penale di estinzione" if eligible else "in maturazione")

    st.markdown("<hr>", unsafe_allow_html=True)

    if not eligible:
        st.info("Il diritto Switch 2.0 si attiva dal 36° mese su contratti ≥ 48 mesi.")
        return

    left, right = st.columns([1, 1])
    with left:
        st.markdown("### Il tuo veicolo attuale")
        cls = classify_return(c["age_years"], c["km"])
        st.markdown(
            f"<div class='card'><h3>🚙 {c['vehicle']}</h3>"
            f"<div class='small'>{c['age_years']} anni · {c['km']:,} km</div><hr>"
            f"<div class='badge {cls['badge']}'>{cls['cat']}</div>"
            f"<p class='small' style='margin-top:8px'>Alla riconsegna verrà destinato a:"
            f"<br><b>{cls['canale']}</b></p></div>".replace(",", "."),
            unsafe_allow_html=True)
        st.success("Nessuna penale di estinzione anticipata: sottoscrivendo un nuovo "
                   "NLT chiudi in anticipo quello attuale.")

    with right:
        st.markdown("### Configura il nuovo NLT")
        newcar = st.selectbox("Nuovo veicolo", [
            "Volkswagen ID.7 (Elettrica)", "Audi Q4 e-tron (Elettrica)",
            "Toyota Corolla Hybrid", "BMW Serie 1", "Jeep Avenger"])
        dur = st.select_slider("Durata (mesi)", [36, 48, 60], value=48)
        km = st.select_slider("Km/anno", [10000, 15000, 20000, 30000], value=15000)
        fee = {36: 540, 48: 489, 60: 459}[dur]
        st.markdown(
            f"<div class='card'><h3>Preventivo indicativo</h3>"
            f"<div class='big'>{fee} €/mese</div>"
            f"<div class='sub'>{newcar} · {dur} mesi · {km:,} km/anno</div></div>"
            .replace(",", "."), unsafe_allow_html=True)
        if st.button("🚀 Richiedi rinnovo anticipato", type="primary",
                     width='stretch'):
            st.balloons()
            st.success("Richiesta inviata! Un consulente Agos ti contatterà per "
                       "finalizzare il nuovo contratto e ritirare il veicolo attuale.")


def render_client(page):
    if page.startswith("🏠"):
        page_home()
    elif page.startswith("🔄"):
        page_switch1()
    else:
        page_switch2()
