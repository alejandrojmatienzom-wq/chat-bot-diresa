"""Identidad visual de CHAT BOT - DIRESA.

Todos los colores y estilos viven aquí para cambiarlos en un solo lugar.
Los colores salen del logo de la Dirección Regional de Salud de Áncash.
"""

import base64
from pathlib import Path

ASSETS = Path(__file__).parent / "assets"
LOGO = ASSETS / "logo_diresa.png"
ICONO = ASSETS / "icono_diresa.png"

NOMBRE = "CHAT BOT - DIRESA"
SUBTITULO = "Orientación informativa sobre dengue"

# Paleta tomada del logo.
COLORES = {
    "azul": "#0048B8",        # principal
    "azul_osc": "#003585",
    "celeste": "#0098E0",
    "naranja": "#E88050",
    "amarillo": "#F8F000",
    "verde": "#70D000",
    "rojo": "#F82830",
    "texto": "#12233F",
    "fondo": "#F4F7FC",
    "borde": "#D9E4F5",
}


def icono_pagina():
    """Ruta del icono de la pestaña del navegador (o un emoji si falta el archivo)."""
    return str(ICONO) if ICONO.exists() else "🩺"


def _logo_base64():
    try:
        return base64.b64encode(LOGO.read_bytes()).decode("ascii")
    except Exception:
        return ""


def css():
    c = COLORES
    raiz = ":root{" + "".join(f"--{k.replace('_', '-')}:{v};" for k, v in c.items()) + "}"
    return "<style>" + raiz + """
.stApp {background: var(--fondo); color: var(--texto);}
.block-container {padding-top: 1.2rem; max-width: 1200px;}
header[data-testid="stHeader"] {background: transparent;}

/* Encabezado institucional */
.brand {background:#fff; border-radius:16px 16px 0 0; padding:.9rem 1.4rem;
        display:flex; align-items:center; justify-content:space-between; gap:1rem; flex-wrap:wrap;
        border:1px solid var(--borde); border-bottom:none;}
.brand img {height:64px; max-width:100%;}
.brand .chip {background:#fff7d6; border:1px solid #f0dc4a; color:#5c4b00; font-size:.74rem;
              font-weight:700; padding:.25rem .7rem; border-radius:999px; letter-spacing:.3px;}
.stripe {height:6px; background: linear-gradient(90deg,
        var(--azul) 0 20%, var(--naranja) 20% 40%, var(--amarillo) 40% 60%,
        var(--verde) 60% 80%, var(--rojo) 80% 100%);}
.hero {background: linear-gradient(120deg, var(--azul-osc), var(--azul) 60%, var(--celeste));
       padding:1.3rem 1.6rem 1.4rem; border-radius:0 0 16px 16px; margin-bottom:1.2rem;}
.hero h1 {color:#fff !important; margin:0; font-size:2rem; letter-spacing:.6px; padding:0;}
.hero p {color:#dce9ff; margin:.3rem 0 0 0; font-size:1rem;}

/* Títulos y bloques */
h2, h3 {color: var(--azul-osc) !important;}
[data-testid="stSidebar"] {background:#fff; border-right:1px solid var(--borde);}
[data-testid="stSidebar"] h3 {margin-top:.2rem;}
[data-testid="stMetric"] {background:#fff; border:1px solid var(--borde);
        border-left:6px solid var(--azul); border-radius:12px; padding:.7rem 1rem;}
[data-testid="stForm"] {background:#fff; border:1px solid var(--borde); border-radius:14px;}
.stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"],
button[kind="primaryFormSubmit"] {background:var(--azul); border:none; font-weight:600; border-radius:10px;}
.stButton > button[kind="primary"]:hover, .stFormSubmitButton > button[kind="primary"]:hover,
button[kind="primaryFormSubmit"]:hover {background:var(--azul-osc);}
.pie-inst {margin-top:2rem; padding-top:.8rem; border-top:3px solid var(--azul);
           font-size:.82rem; color:#52627a; text-align:center;}

/* Franja de colores reutilizable */
.mini-stripe {height:4px; border-radius:4px; margin:.4rem 0 .8rem 0; background: linear-gradient(90deg,
        var(--azul) 0 20%, var(--naranja) 20% 40%, var(--amarillo) 40% 60%,
        var(--verde) 60% 80%, var(--rojo) 80% 100%);}
</style>"""


def encabezado_html():
    logo = _logo_base64()
    img = f'<img src="data:image/png;base64,{logo}" alt="Dirección Regional de Salud Áncash">' if logo else \
        "<strong>Dirección Regional de Salud Áncash</strong>"
    return f"""
<div class="brand">{img}<span class="chip">PROTOTIPO ACADÉMICO · NO ES UN CANAL OFICIAL</span></div>
<div class="stripe"></div>
<div class="hero">
  <h1>{NOMBRE}</h1>
  <p>{SUBTITULO} · prevención, síntomas y signos de alarma</p>
</div>
"""


def pie_html():
    return (
        f'<div class="pie-inst">{NOMBRE} · Proyecto universitario. '
        "La información es orientativa y no reemplaza la evaluación de un profesional de salud.</div>"
    )


def aplicar_tema():
    """Inyecta los estilos y muestra el encabezado. Llamar justo después de set_page_config."""
    import streamlit as st
    st.markdown(css() + encabezado_html(), unsafe_allow_html=True)
