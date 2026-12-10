import streamlit as st
import tema
from orientador import render_orientador

st.set_page_config(page_title=tema.NOMBRE, page_icon=tema.icono_pagina(), layout="centered")
tema.aplicar_tema()
render_orientador()
st.markdown(tema.pie_html(), unsafe_allow_html=True)
