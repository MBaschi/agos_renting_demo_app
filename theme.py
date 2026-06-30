"""Palette, costanti e CSS condiviso per il mockup Agos Renting.

I colori sono estratti direttamente dal logo (logo_agos_renting.jpg):
- TEAL  #1BAEB6  -> "Agos"
- RED   #E62526  -> box "Renting"
"""

# --- Palette logo ---------------------------------------------------------
TEAL = "#1BAEB6"
TEAL_DARK = "#0F7D83"
TEAL_DEEP = "#0B5B60"
RED = "#E62526"
RED_DARK = "#B81C1D"
INK = "#16292B"
MUTED = "#5B7173"
BG_SOFT = "#EFF9FA"
GOLD = "#E8A13B"
GREEN_OK = "#1B9E5A"

LOGO_PATH = "logo_agos_renting.jpg"

CSS = f"""
<style>
/* layout */
.block-container {{ padding-top: 1.4rem; max-width: 1180px; }}
[data-testid="stSidebar"] {{ background: {INK}; }}
[data-testid="stSidebar"] * {{ color: #E8F4F5; }}
[data-testid="stSidebar"] .stRadio label {{ color: #E8F4F5 !important; }}

/* hero */
.hero {{
  background: linear-gradient(120deg, {TEAL_DEEP} 0%, {TEAL} 55%, {TEAL_DARK} 100%);
  border-radius: 18px; padding: 26px 30px; color: #fff; margin-bottom: 18px;
  box-shadow: 0 10px 30px rgba(15,125,131,.25);
}}
.hero h1 {{ color:#fff; font-size: 1.7rem; margin: 0 0 4px 0; }}
.hero p {{ color: #d7f3f4; margin: 0; font-size: .98rem; }}

/* cards */
.card {{
  background:#fff; border:1px solid #E4EEEF; border-radius:16px;
  padding:18px 20px; box-shadow: 0 4px 16px rgba(16,41,43,.05); height:100%;
}}
.card h3 {{ margin:0 0 6px 0; color:{INK}; font-size:1.05rem; }}
.card .big {{ font-size:1.9rem; font-weight:700; color:{TEAL_DARK}; }}
.card .sub {{ color:{MUTED}; font-size:.85rem; }}

/* badges */
.badge {{ display:inline-block; padding:3px 12px; border-radius:999px;
  font-size:.78rem; font-weight:600; }}
.b-teal {{ background:{BG_SOFT}; color:{TEAL_DARK}; border:1px solid {TEAL}; }}
.b-red  {{ background:#FDECEC; color:{RED_DARK}; border:1px solid {RED}; }}
.b-gold {{ background:#FBF1E0; color:#9A6713; border:1px solid {GOLD}; }}
.b-green{{ background:#E7F6EE; color:{GREEN_OK}; border:1px solid {GREEN_OK}; }}

/* vehicle tile */
.vtile {{ background:#fff; border:1px solid #E4EEEF; border-radius:14px;
  padding:14px 16px; text-align:center; }}
.vtile .emoji {{ font-size:2.2rem; }}
.vtile .name {{ font-weight:600; color:{INK}; margin-top:4px; }}
.vtile .cost {{ color:{TEAL_DARK}; font-weight:700; }}

/* buttons */
.stButton>button {{ border-radius:10px; font-weight:600; }}
div[data-testid="stMetric"] {{ background:#fff; border:1px solid #E4EEEF;
  border-radius:14px; padding:12px 16px; }}
hr {{ border:none; border-top:1px solid #E4EEEF; margin:14px 0; }}
.small {{ color:{MUTED}; font-size:.85rem; }}
</style>
"""
