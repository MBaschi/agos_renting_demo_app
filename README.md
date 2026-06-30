# Agos Renting · Mobilità Flessibile — Mockup

Prototipo interattivo (Streamlit) del **Piano Strategico "Formule e Sostituzione Veicoli"**.
Mostra la user experience su due lati:

- 👤 **Cliente** — Switch 1.0 (crediti + prenotazione veicolo temporaneo — auto, **moto/scooter** e **camper** — con crediti spendibili per franchigia sinistri, bollo, danni alla riconsegna o voucher partner) e Switch 2.0 (rinnovo anticipato senza penale).
- 🛠️ **Gestore del servizio** — Fondo accantonamento auto-sostenibile, gestione richieste e assegnazione partner, remarketing dei veicoli rientrati, KPI e criteri di gara.

I colori riprendono il **logo Agos Renting** (teal `#1BAEB6`, rosso `#E62526`).

## Avvio

```bash
conda activate hack_agos_renting
cd "h:/DMO/Common/Baschieri/workspace/hackaton agos renting"
streamlit run app.py
```

Poi apri http://localhost:8501 (o la porta indicata a terminale).

Prima installazione delle dipendenze:

```bash
pip install -r requirements.txt
```

## File

| File | Contenuto |
|------|-----------|
| `app.py` | Entry point: tema, sidebar, switch ruolo Cliente/Gestore, routing |
| `views_client.py` | Pagine lato cliente |
| `views_manager.py` | Pagine lato gestore |
| `data.py` | Stato simulato in memoria + logica di classificazione veicoli |
| `theme.py` | Palette (dal logo) e CSS |
| `.streamlit/config.toml` | Tema Streamlit |

> Tutti i dati sono fittizi e a scopo dimostrativo.
