"""Stato simulato (in memoria) condiviso tra vista Cliente e vista Gestore.

Tutti i dati sono fittizi e servono solo a mostrare la user experience del
Piano Strategico Formule e Sostituzione Veicoli Agos Renting.
"""
import streamlit as st
from datetime import date

# Catalogo veicoli a breve termine (Switch 1.0) -> tariffa/giorno e credito eq.
FLEET = {
    "Utilitaria (urbano)":   {"emoji": "🚗", "day": 39,  "cat": "City"},
    "Berlina termica":       {"emoji": "🚙", "day": 55,  "cat": "Comfort"},
    "SUV":                   {"emoji": "🚙", "day": 79,  "cat": "Premium"},
    "Elettrica":             {"emoji": "⚡", "day": 59,  "cat": "Green"},
    "Furgone / commerciale": {"emoji": "🚐", "day": 89,  "cat": "Cargo"},
    "Moto / scooter":        {"emoji": "🏍️", "day": 35,  "cat": "Two-wheels"},
    "Camper":                {"emoji": "🚍", "day": 129, "cat": "Travel"},
}

NEEDS = [
    "Passaggio temporaneo Elettrico → Termico (viaggio lungo)",
    "Furgone per trasloco / esigenza commerciale",
    "Utilitaria per mobilità urbana",
    "SUV per vacanza / famiglia",
    "Moto / scooter per spostamenti urbani",
    "Camper per vacanza on-the-road",
    "Auto sostitutiva (guasto/sinistro)",
]

VOUCHER_PARTNERS = {
    "IKEA":     {"emoji": "🛋️", "bonus": 0.10},   # +10% valore grazie a co-marketing
    "Unieuro":  {"emoji": "📺", "bonus": 0.08},
    "Carburante/Ricarica": {"emoji": "⛽", "bonus": 0.05},
}


def init_state():
    ss = st.session_state
    if ss.get("_init"):
        return
    ss._init = True

    # --- Profilo cliente / contratto NLT ---------------------------------
    ss.client = {
        "name": "Marco Rossi",
        "vehicle": "Volkswagen ID.4 (Elettrica)",
        "plate": "GX 482 RT",
        "contract_months": 48,
        "months_elapsed": 37,        # >36 => Switch 2.0 attivabile
        "monthly_fee": 489,
        "age_years": 1.4,
        "km": 41200,
    }

    # --- Switch 1.0: abbonamento + crediti -------------------------------
    ss.sw1 = {
        "subscribed": True,
        "monthly_credit": 30,        # quota fissa che diventa credito
        "balance": 214,              # crediti accumulati disponibili
        "accrued_total": 444,        # versato da inizio adesione
        "used_total": 230,
    }

    # Storico utilizzi crediti del cliente
    ss.client_history = [
        {"data": "12/02/2026", "voce": "Furgone 2gg (trasloco)", "delta": -178, "saldo": 92},
        {"data": "01/03/2026", "voce": "Accredito mensile",      "delta": +30,  "saldo": 122},
        {"data": "01/04/2026", "voce": "Accredito mensile",      "delta": +30,  "saldo": 152},
        {"data": "18/04/2026", "voce": "Utilitaria 1gg (città)", "delta": -39,  "saldo": 113},
        {"data": "01/05/2026", "voce": "Accredito mensile",      "delta": +30,  "saldo": 143},
        {"data": "01/06/2026", "voce": "Accredito mensile",      "delta": +30,  "saldo": 173},
        {"data": "20/06/2026", "voce": "Bonus fedeltà",          "delta": +41,  "saldo": 214},
    ]

    # --- Richieste/prenotazioni (condivise con il Gestore) ---------------
    ss.bookings = [
        {"id": "BK-1042", "cliente": "Marco Rossi", "veicolo": "Furgone / commerciale",
         "need": "Trasloco", "gg": 2, "costo": 178, "credito": 178, "extra": 0,
         "partner": "MoveFast Rent", "stato": "Completato"},
        {"id": "BK-1043", "cliente": "Laura Bianchi", "veicolo": "SUV",
         "need": "Vacanza famiglia", "gg": 5, "costo": 395, "credito": 210, "extra": 185,
         "partner": "—", "stato": "Da approvare"},
        {"id": "BK-1044", "cliente": "Studio Verdi srl", "veicolo": "Furgone / commerciale",
         "need": "Consegna merci", "gg": 1, "costo": 89, "credito": 89, "extra": 0,
         "partner": "—", "stato": "Da approvare"},
    ]

    # --- Veicoli rientrati (Switch 2.0 / remarketing) --------------------
    ss.returns = [
        {"veicolo": "Audi A3 Sportback", "anni": 2.3, "km": 48000, "stato": "Ottimo"},
        {"veicolo": "Fiat Panda", "anni": 2.8, "km": 55000, "stato": "Buono"},
        {"veicolo": "Renault Captur", "anni": 4.1, "km": 88000, "stato": "Normale"},
        {"veicolo": "Ford Focus", "anni": 5.2, "km": 132000, "stato": "Usura evidente"},
        {"veicolo": "Peugeot 208", "anni": 2.1, "km": 39000, "stato": "Ottimo"},
        {"veicolo": "Opel Astra", "anni": 4.6, "km": 101000, "stato": "Normale"},
    ]

    # --- Parametri Fondo accantonamento (Gestore) --------------------------------
    ss.fund = {
        "subscribers": 1280,        # clienti abbonati Switch 1.0
        "monthly_fee": 35,          # quota ottimizzata per ampliare il margine
        "usage_rate": 0.30,         # quota di abbonati che usa il servizio nel mese
        "avg_cost_user": 64,        # costo medio per chi usa (noleggio BT + franchigie)
        "voucher_out": 5200,        # voucher convertiti nel mese
        "balance": 128400,          # saldo accumulato del fondo
    }


def classify_return(anni: float, km: int) -> dict:
    """Matrice di destinazione veicoli rientrati (Piano Strategico §2 Switch 2.0)."""
    if anni < 3 and km < 60000:
        return {"cat": "Top Usato / Premium",
                "canale": "Re-immissione NLT Usato Agos / Dealer convenzionati",
                "badge": "b-green", "nlt_ok": True, "valore": 0.62}
    if anni <= 5 and km <= 100000:
        return {"cat": "Usato Medium",
                "canale": "Remarketing B2B / aste professionisti",
                "badge": "b-gold", "nlt_ok": False, "valore": 0.41}
    return {"cat": "Usato Basic / Export",
            "canale": "Export / piattaforme usato a minor realizzo",
            "badge": "b-red", "nlt_ok": False, "valore": 0.24}
