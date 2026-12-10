import os, json, sqlite3, hashlib, secrets
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

from engine import assess_message, local_ai_answer, load_knowledge
from database import init_db, save_consultation, fetch_consultations, add_review_item, fetch_review_items

APP_DIR = Path(__file__).parent
DATA_DIR = APP_DIR / "data"
DB_PATH = DATA_DIR / "dengue_demo.db"
KNOWLEDGE_PATH = DATA_DIR / "knowledge.json"

import tema

st.set_page_config(page_title=tema.NOMBRE, page_icon=tema.icono_pagina(), layout="wide")
init_db(DB_PATH)

# ---- Identidad visual (colores, logo y encabezado: ver tema.py) ----
tema.aplicar_tema()

knowledge = load_knowledge(KNOWLEDGE_PATH)

with st.sidebar:
    if tema.LOGO.exists():
        st.image(str(tema.LOGO), width=250)
    st.markdown('<div class="mini-stripe"></div>', unsafe_allow_html=True)
    st.subheader("Navegación")
    page = st.radio("Ir a", ["Orientación ciudadana", "Panel médico", "Panel administrativo", "Acerca del proyecto"])
    st.divider()
    st.caption("Versión académica · No es un canal oficial de DIRESA Áncash.")
    st.caption("No ingreses nombres, DNI, teléfonos ni datos clínicos identificables.")

def get_admin_password():
    try:
        return st.secrets.get("ADMIN_PASSWORD", os.getenv("ADMIN_PASSWORD", ""))
    except Exception:
        return os.getenv("ADMIN_PASSWORD", "")

def gate_panel():
    configured = get_admin_password()
    if not configured:
        # Modo demostración: sin contraseña configurada, el panel es de acceso libre.
        # Para protegerlo, define ADMIN_PASSWORD (variable de entorno o Streamlit Secrets).
        st.caption("Modo demostración: acceso libre. Estos paneles muestran solo indicadores de uso, sin el texto de las consultas.")
        return True
    password = st.text_input("Contraseña del panel", type="password")
    if password and secrets.compare_digest(password, configured):
        return True
    if password:
        st.error("Contraseña incorrecta.")
    return False

if page == "Orientación ciudadana":
    st.subheader("Cuéntanos qué necesitas saber")
    st.info("No escribas datos personales. Si tú o alguien presenta signos de alarma, busca atención médica urgente; no esperes una respuesta del chatbot.")
    with st.form("consultation_form"):
        message = st.text_area("Describe tus síntomas o tu consulta", placeholder="Ejemplo: Tengo fiebre y dolor de cabeza desde ayer...", height=120)
        age_group = st.selectbox("Grupo de edad (opcional)", ["Prefiero no indicar", "Menor de 1 año", "1 a 5 años", "6 a 17 años", "18 a 59 años", "60 años a más"])
        pregnancy = st.selectbox("¿Embarazo? (opcional)", ["Prefiero no indicar", "Sí", "No"])
        consent = st.checkbox("Entiendo que esta herramienta solo brinda orientación general y no reemplaza la evaluación de un profesional de salud.")
        submitted = st.form_submit_button("Consultar orientación", type="primary")
    if submitted:
        if not message.strip():
            st.warning("Escribe una consulta para continuar.")
        elif not consent:
            st.warning("Confirma el aviso para continuar.")
        else:
            assessment = assess_message(message, knowledge)
            ai_mode = "Reglas de seguridad"
            answer = assessment["response"]
            # Las respuestas validadas (alarma, saludo, síntomas, FAQ) no pasan por la IA local.
            # Ollama solo se usa cuando el motor no encontró una respuesta específica.
            if not assessment["urgent"] and assessment.get("source") == "fallback":
                local_answer = local_ai_answer(message, knowledge)
                if local_answer:
                    answer = local_answer
                    ai_mode = "Reglas + IA local (Ollama)"
                else:
                    answer = assessment["response"]
            save_consultation(DB_PATH, {
                "created_at": datetime.utcnow().isoformat(timespec="seconds"),
                "message": "[Texto de consulta no almacenado por privacidad]",
                "age_group": age_group,
                "pregnancy": "No recopilado",
                "urgent": int(assessment["urgent"]),
                "category": assessment["category"],
                "engine": ai_mode
            })
            if assessment["urgent"]:
                st.error("POSIBLE SIGNO DE ALARMA: busca atención médica urgente.")
            else:
                st.success("Orientación generada.")
            st.markdown(answer)
            st.caption(f"Motor utilizado: {ai_mode}")
            st.caption("Esta respuesta no confirma ni descarta dengue. Un profesional de salud debe evaluar el caso.")
            with st.expander("¿Cómo se generó esta orientación?"):
                st.write("Primero se ejecutan reglas locales para reconocer expresiones relacionadas con signos de alarma. La IA local solo se considera si no se detecta una alerta. No se usa una API de pago.")
            st.markdown("**Si hay empeoramiento o signos de alarma, acude inmediatamente a un establecimiento de salud.**")
    st.divider()
    st.subheader("Signos de alarma")
    st.markdown("""
    - Dolor abdominal intenso y continuo.
    - Vómitos persistentes.
    - Sangrado de encías, nariz, vómito o heces.
    - Somnolencia marcada, desmayo, confusión o irritabilidad intensa.
    - Dificultad para respirar, piel fría o debilidad intensa.
    """)
    st.warning("Ante cualquiera de estos signos, no esperes al chatbot: busca atención de emergencia.")

elif page == "Panel médico":
    st.subheader("Panel médico · Revisión de orientaciones")
    if gate_panel():
        rows = fetch_consultations(DB_PATH, limit=500)
        if rows:
            df = pd.DataFrame(rows)
            st.metric("Consultas registradas (demo)", len(df))
            st.metric("Consultas con alerta detectada", int(df["urgent"].sum()))
            st.dataframe(df[["created_at","age_group","pregnancy","category","urgent","engine"]], use_container_width=True)
            st.caption("El personal autorizado puede revisar tendencias agregadas. No usar estos datos como historias clínicas.")
        else:
            st.info("Aún no hay consultas registradas.")
        st.divider()
        st.markdown("**Bandeja de revisión de conocimiento**")
        items = fetch_review_items(DB_PATH)
        if items:
            st.dataframe(pd.DataFrame(items), use_container_width=True)
        else:
            st.info("No hay sugerencias pendientes.")
        with st.form("review_form"):
            suggestion = st.text_area("Propuesta de mejora o pregunta frecuente detectada (sin datos personales)")
            submitted_review = st.form_submit_button("Enviar a revisión")
            if submitted_review and suggestion.strip():
                add_review_item(DB_PATH, suggestion.strip()[:1000])
                st.success("Enviado a la bandeja de revisión. No modifica automáticamente la base de conocimiento.")
    else:
        st.info("Acceso restringido.")

elif page == "Panel administrativo":
    st.subheader("Panel administrativo · Indicadores de uso")
    if gate_panel():
        rows = fetch_consultations(DB_PATH, limit=1000)
        if rows:
            df = pd.DataFrame(rows)
            c1,c2,c3 = st.columns(3)
            c1.metric("Interacciones", len(df))
            c2.metric("Alertas identificadas", int(df["urgent"].sum()))
            c3.metric("Alertas (%)", f"{(df['urgent'].mean()*100):.1f}%")
            st.markdown("**Consultas por categoría**")
            st.bar_chart(df["category"].value_counts())
            st.markdown("**Interacciones por fecha**")
            df["fecha"] = pd.to_datetime(df["created_at"], errors="coerce").dt.date
            st.line_chart(df.groupby("fecha").size())
            st.download_button("Descargar datos de demostración CSV", df.to_csv(index=False).encode("utf-8"), "consultas_demo.csv", "text/csv")
            st.caption("Indicadores de uso del chatbot, no vigilancia epidemiológica ni conteo de casos confirmados.")
        else:
            st.info("Aún no existen datos. Realiza consultas de prueba.")
    else:
        st.info("Acceso restringido.")

elif page == "Acerca del proyecto":
    st.subheader("Alcance y límites")
    st.markdown("""
    **Objetivo:** ofrecer orientación preventiva sobre dengue y facilitar la revisión de preguntas frecuentes en un prototipo académico.

    **Arquitectura híbrida**
    1. Reglas deterministas de seguridad en Python.
    2. IA local opcional mediante Ollama, sin API comercial.
    3. Base documental local editable (`data/knowledge.json`).
    4. SQLite para demostración y paneles.

    **Limitaciones importantes**
    - No diagnostica, no estima probabilidades clínicas y no prescribe medicamentos.
    - No reemplaza evaluación médica, triaje oficial ni canales de emergencia.
    - No se conecta a los sistemas epidemiológicos de DIRESA/MINSA.
    - No debe desplegarse como servicio sanitario real sin autorización institucional, revisión clínica, evaluación de seguridad y cumplimiento de protección de datos.
    - En Streamlit Community Cloud el almacenamiento local puede ser efímero. Esta demo no debe guardar información sensible ni datos reales de pacientes.
    """)
    st.markdown("**Fuentes para validación del contenido:** consultar la normativa vigente del MINSA sobre prevención, diagnóstico y tratamiento del dengue, y validar todo el contenido con profesionales de salud de DIRESA Áncash antes de cualquier uso público.")

st.markdown(tema.pie_html(), unsafe_allow_html=True)
