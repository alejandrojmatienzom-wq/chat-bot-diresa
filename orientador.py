# orientador.py
# Módulo de orientación personalizada para DIRESA Áncash Dengue IA.
# Motor determinista: no diagnostica ni prescribe. No guarda datos personales.

import streamlit as st

FUENTES = [
    {
        "nombre": "MINSA – NTS N.° 211-MINSA/DGIESP-2024",
        "url": "https://www.gob.pe/institucion/minsa/normas-legales/5323501-175-2024-minsa",
        "detalle": "Norma nacional para la atención integral de pacientes con dengue."
    },
    {
        "nombre": "EsSalud – Información Dengue (IETSI)",
        "url": "https://ietsi.essalud.gob.pe/info-dengue/",
        "detalle": "Materiales y flujogramas de orientación sobre dengue."
    },
    {
        "nombre": "MINSA – Atención por sospecha de dengue",
        "url": "https://www.gob.pe/63165-solicitar-atencion-por-sospecha-de-dengue-en-establecimientos-de-salud-en-el-peru",
        "detalle": "Indica acudir a un establecimiento de salud y ofrece la Línea 113 Salud."
    },
]

SINTOMAS = [
    "Fiebre o sensación de fiebre",
    "Dolor de cabeza",
    "Dolor detrás de los ojos",
    "Dolor muscular",
    "Dolor en articulaciones",
    "Náuseas",
    "Vómitos",
    "Sarpullido o manchas en la piel",
    "Cansancio o debilidad",
    "Diarrea",
]

# Signos que requieren evaluación urgente según la norma MINSA.
ALARMAS = [
    "Dolor abdominal intenso y continuo",
    "Vómitos persistentes (3 o más en 1 hora, o 4 o más en 6 horas)",
    "Sangrado de nariz o encías, sangre en vómito u heces, u otro sangrado",
    "Somnolencia inusual, confusión, irritabilidad intensa o desmayo",
    "Dificultad para respirar",
    "Manos o pies fríos, debilidad extrema o sensación de desvanecimiento",
]

def _orientacion(nombre, edad, dias, sintomas, alarmas, factores):
    nombre_corto = nombre.strip().split()[0] if nombre.strip() else "usuario"
    saludo = f"{nombre_corto}, " if nombre_corto != "usuario" else ""

    # Nunca se debe esperar a completar el formulario si hay una emergencia.
    if alarmas:
        detalle = "; ".join(alarmas)
        return {
            "nivel": "URGENTE",
            "titulo": "Necesitas evaluación médica inmediata",
            "mensaje": (
                f"{saludo}has indicado una señal que puede corresponder a una complicación "
                f"y requiere valoración presencial urgente: {detalle}. "
                "Acude ahora al servicio de emergencia o al establecimiento de salud más cercano. "
                "No esperes a que aparezcan más síntomas ni a que el chatbot responda otras preguntas. "
                "Si la persona se desmaya, está confundida, tiene dificultad respiratoria o sangrado importante, "
                "solicita ayuda de emergencia."
            ),
            "accion": "Busca atención presencial inmediata. No conduzcas si te sientes débil o mareado.",
        }

    if not sintomas:
        return {
            "nivel": "INCOMPLETO",
            "titulo": "Necesito conocer tus síntomas",
            "mensaje": (
                f"{saludo}todavía no has seleccionado síntomas. Si tienes fiebre o malestar, "
                "indica qué estás sintiendo para ofrecerte orientación más útil. "
                "Si presentas alguna señal de alarma, no esperes: acude inmediatamente a un servicio de salud."
            ),
            "accion": "Selecciona los síntomas que presentas y vuelve a generar la orientación.",
        }

    riesgo = []
    if edad < 1:
        riesgo.append("menor de 1 año")
    if edad >= 60:
        riesgo.append("persona de 60 años o más")
    if factores:
        riesgo.extend(factores)

    tiene_fiebre = "Fiebre o sensación de fiebre" in sintomas
    tiene_vomitos = "Vómitos" in sintomas
    tiene_debilidad = "Cansancio o debilidad" in sintomas

    if riesgo:
        return {
            "nivel": "EVALUACIÓN PRIORITARIA",
            "titulo": "Es importante que te evalúe un profesional de salud hoy",
            "mensaje": (
                f"{saludo}reportas {', '.join(sintomas).lower()}. "
                f"Además, señalas un factor que requiere especial precaución: {', '.join(riesgo)}. "
                "El dengue puede evolucionar y necesita seguimiento clínico; por eso no es adecuado "
                "que este chatbot determine un tratamiento o descarte complicaciones. "
                "Acude hoy a un establecimiento de salud para evaluación."
            ),
            "accion": "Busca evaluación médica hoy. Si aparece cualquier signo de alarma, acude de inmediato a emergencia.",
        }

    if tiene_fiebre:
        texto = (
            f"{saludo}reportas fiebre y {', '.join([s.lower() for s in sintomas if s != 'Fiebre o sensación de fiebre']) or 'otros malestares'}. "
            f"Indicas que llevas aproximadamente {dias} día(s) con síntomas. "
            "Estos síntomas pueden aparecer en dengue, pero también en otras enfermedades; "
            "no permiten confirmar la causa mediante un chatbot. Se recomienda acudir a un establecimiento "
            "de salud para evaluación, especialmente si vives o estuviste en una zona con transmisión."
        )
    else:
        texto = (
            f"{saludo}reportas {', '.join(s.lower() for s in sintomas)} desde hace aproximadamente "
            f"{dias} día(s). Estos síntomas por sí solos no confirman dengue. "
            "Si persisten, empeoran o se acompañan de fiebre, solicita evaluación en un establecimiento de salud."
        )

    if tiene_vomitos:
        texto += (
            " Como también reportas vómitos, presta atención a si puedes retener líquidos. "
            "Si los vómitos se vuelven persistentes (3 o más en una hora, o 4 o más en seis horas), "
            "acude inmediatamente a un servicio de salud."
        )

    if tiene_debilidad:
        texto += " Si la debilidad es intensa, aparece desmayo, somnolencia inusual o sensación de desvanecimiento, busca atención urgente."

    return {
        "nivel": "ORIENTACIÓN Y VIGILANCIA",
        "titulo": "Te recomendamos evaluación y vigilancia de síntomas",
        "mensaje": texto,
        "accion": (
            "Mantén una hidratación oral frecuente si estás consciente y puedes beber. "
            "No te automediques ni uses aspirina o antiinflamatorios por tu cuenta. "
            "Consulta con un profesional de salud sobre cualquier medicamento."
        ),
    }


def render_orientador():
    st.subheader("Atención personalizada")
    st.write(
        "Cuéntanos qué estás sintiendo. Esta herramienta brinda orientación inicial, "
        "no realiza diagnósticos ni reemplaza una evaluación médica."
    )

    with st.form("formulario_orientacion_dengue"):
        nombre = st.text_input("¿Cómo te llamas?", max_chars=80, placeholder="Escribe tu nombre")
        edad = st.number_input("¿Cuántos años tienes?", min_value=0, max_value=120, value=25, step=1)
        dias = st.number_input("¿Desde hace cuántos días tienes estos síntomas?", min_value=0, max_value=30, value=1, step=1)

        sintomas = st.multiselect(
            "¿Qué síntomas presentas?",
            options=SINTOMAS,
            help="Puedes seleccionar más de uno."
        )

        st.markdown("**¿Presentas alguna de estas señales de alarma?**")
        st.warning(
            "Si ya tienes una de estas señales, busca atención médica inmediata. "
            "No esperes a terminar el formulario."
        )
        alarmas = st.multiselect("Selecciona las señales que presentas", options=ALARMAS)

        st.markdown("**¿Tienes alguna condición que requiera especial precaución?**")
        factores = st.multiselect(
            "Selecciona si corresponde",
            options=[
                "Embarazo",
                "Diabetes",
                "Hipertensión",
                "Enfermedad renal o cardíaca",
                "Enfermedad crónica importante",
                "Inmunosupresión"
            ]
        )

        consentimiento = st.checkbox(
            "Entiendo que esta herramienta ofrece orientación y no reemplaza la atención médica."
        )
        enviar = st.form_submit_button("Generar mi orientación", type="primary")

    if enviar:
        if not consentimiento:
            st.error("Debes confirmar que comprendes el alcance de esta herramienta.")
            return

        resultado = _orientacion(nombre, int(edad), int(dias), sintomas, alarmas, factores)

        st.divider()
        st.markdown(f"### {resultado['titulo']}")

        if resultado["nivel"] == "URGENTE":
            st.error(resultado["mensaje"])
        elif resultado["nivel"] == "EVALUACIÓN PRIORITARIA":
            st.warning(resultado["mensaje"])
        elif resultado["nivel"] == "INCOMPLETO":
            st.info(resultado["mensaje"])
        else:
            st.info(resultado["mensaje"])

        st.markdown("**Qué hacer ahora**")
        st.write(resultado["accion"])

        st.markdown("**Fuentes de orientación**")
        for fuente in FUENTES:
            st.markdown(f"- [{fuente['nombre']}]({fuente['url']}) — {fuente['detalle']}")

        st.caption(
            "Privacidad: este módulo no guarda el nombre ni las respuestas. "
            "No ingreses DNI, dirección, teléfono ni otros datos identificatorios."
        )
