"""Motor de orientación sobre dengue - CHAT BOT DIRESA (prototipo académico).

Orden de decisión (determinista, sin costo y sin internet):
  1. Reglas de seguridad: signos de alarma  -> respuesta URGENTE.
  2. Saludo.
  3. Relato de síntomas propios            -> orientación con vigilancia.
  4. Pregunta frecuente (data/knowledge.json) -> respuesta validada.
  5. Respuesta general con los temas disponibles.

Este motor NO diagnostica, NO prescribe y NO indica dosis.
Las reglas prefieren equivocarse hacia el lado seguro: ante duda, recomiendan
atención médica.
"""

import json
import os
import re
import unicodedata

# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------

def normalizar(texto):
    """Minúsculas, sin tildes ni signos, con espacios simples."""
    texto = unicodedata.normalize("NFKD", str(texto or "").lower())
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    texto = re.sub(r"[^a-z0-9\s]", " ", texto)
    return re.sub(r"\s+", " ", texto).strip()


# ---------------------------------------------------------------------------
# 1. Signos de alarma (fuente única: la usan el chat y el formulario guiado)
# ---------------------------------------------------------------------------

# Lista que se muestra en el formulario guiado (orientador.py).
ALARMAS_FORMULARIO = [
    "Dolor abdominal intenso y continuo",
    "Vómitos persistentes (3 o más en 1 hora, o 4 o más en 6 horas)",
    "Sangrado de nariz o encías, sangre en vómito u heces, u otro sangrado",
    "Somnolencia inusual, confusión, irritabilidad intensa o desmayo",
    "Dificultad para respirar",
    "Manos o pies fríos, debilidad extrema o sensación de desvanecimiento",
]

_ORGANO = r"(abdominal|abdomen|barriga|estomago|panza|vientre|tripa)"

# Cada regla: (nombre mostrado al usuario, [patrones sobre texto normalizado]).
ALARM_RULES = [
    ("dolor abdominal intenso o continuo", [
        r"dolor(es)? (de(l)? )?" + _ORGANO + r"\w*.{0,40}(intens|fuert|insoportable|continu|constante|no (se )?(quita|pasa|calma)|mucho)",
        r"(intens|fuert|insoportable|mucho|terrible)\w*.{0,20}dolor(es)? (de(l)? )?" + _ORGANO,
        r"me duele (mucho|fuerte|demasiado|horrible).{0,15}" + _ORGANO,
        _ORGANO + r".{0,20}(duele|dolor).{0,20}(mucho|fuerte|intens|insoportable|constante)",
    ]),
    ("vómitos persistentes", [
        r"vomit\w*.{0,40}(persistent|muchas veces|varias veces|sin parar|todo (lo que|el tiempo)|no (para|puede|logra|retiene)|repetid|constante|cada rato|seguido)",
        r"vomit\w*.{0,15}mucho",
        r"(mucho|muchos|persistente|constante)s? vomit\w*",
        r"vomit\w*.{0,20}\b([3-9]|\d{2,}|tres|cuatro|cinco|seis|siete)\b.{0,10}veces",
        r"no (puede|logra|puedo|logro) (retener|tomar|beber).{0,20}(liquid|agua|nada)",
    ]),
    ("sangrado", [
        r"\bsangr(a|o|an|ad\w*|and\w*|ar\w*)\b",
        r"hemorrag\w*",
        r"\bsangre (en|con|por|al|de)\s+(\w+\s+){0,2}(heces|vomit\w*|orina|orinar|toser|nariz|encia\w*|boca|tos|deposicion\w*)",
        r"(heces|vomit\w*|orina|deposicion\w*|excremento\w*).{0,10}(con sangre|sangre|negra\w*|oscura\w*)",
        r"\bmelena\b",
        r"petequia\w*",
        r"moretones?.{0,20}(sin|de la nada|solos?)",
        r"manchas (moradas|rojas oscuras).{0,20}(piel|cuerpo)",
    ]),
    ("dificultad para respirar", [
        r"(dificultad|problema|trabajo|costo)s? (para|al|de) respirar",
        r"no (puedo|puede|logro|logra|me deja) respirar",
        r"(me |le )?falta(n)? (el )?(aire|aliento)",
        r"falta de (aire|aliento)",
        r"respir\w*.{0,15}(mal|dificultad|agitad|rapid|con trabajo|ruido)",
        r"\bahog\w+",
        r"no (me )?(entra|llega) (el )?aire",
    ]),
    ("desmayo, confusión o somnolencia marcada", [
        r"desmay\w*",
        r"(perdi|perdio|pierde|perdiendo)\w* (el )?(conocimiento|la conciencia|el sentido)",
        r"\bsincope\b",
        r"desvanec\w*",
        r"convuls\w*",
        r"(muy|demasiado|excesivamente|bastante) (dormid|somnolient|adormilad)\w*",
        r"somnolen\w*",
        r"letarg\w*",
        r"confus(o|a|ion)\b",
        r"desorient\w*",
        r"no (despierta|reacciona|responde)",
        r"(dificil|cuesta|cuesta mucho) despertar\w*",
        r"mareo\w*.{0,20}(fuert|intens|me voy a caer|me caigo)",
    ]),
    ("piel o extremidades frías, debilidad intensa", [
        r"(piel|manos|pies|extremidades|cuerpo).{0,15}(fria|frias|frio|helad\w*)",
        r"sudor(es)? frio",
        r"debilidad (intensa|extrema|severa|muy fuerte)",
        r"(extrema|intensa|severa) debilidad",
        r"(muy|demasiado) (debil|decaid\w*)",
        r"no (me )?(puedo|logro) (levantar|parar|pararme|mover)",
    ]),
    ("poca o ninguna orina", [
        r"\b(no|casi no|dejo de|sin)\s+(he |ha )?orin\w+",
        r"(poca|muy poca) orina",
    ]),
    ("irritabilidad o inquietud intensa", [
        r"(irritab|inquiet)\w*.{0,20}(intens|extrem|mucho|muy)",
        r"(intens|extrem|mucho|muy)\w*.{0,15}(irritab|inquiet)",
        r"(llanto|llora)\w*.{0,15}(inconsolable|sin parar|no (se )?calma)",
        r"no deja de llorar",
    ]),
    ("hinchazón del abdomen o acumulación de líquido", [
        r"(barriga|abdomen|vientre|panza)\w*.{0,15}(muy )?hinchad\w*",
        r"hinchazon.{0,15}(barriga|abdomen|vientre|panza)",
    ]),
    ("dolor de pecho u otra emergencia", [
        r"dolor (de|en el|del) pecho",
        r"presion (en el )?pecho",
    ]),
]

_ALARM_COMPILED = [
    (nombre, [re.compile(p) for p in patrones]) for nombre, patrones in ALARM_RULES
]


def detectar_alarmas(texto_normalizado):
    """Devuelve la lista de signos de alarma mencionados (vacía si no hay)."""
    return [
        nombre
        for nombre, patrones in _ALARM_COMPILED
        if any(p.search(texto_normalizado) for p in patrones)
    ]


# ---------------------------------------------------------------------------
# Conocimiento
# ---------------------------------------------------------------------------

def load_knowledge(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"faqs": [], "general_notice": "Información general sobre dengue."}


def _buscar_faq(msg, knowledge):
    """Mejor pregunta frecuente según palabras clave (coincidencia por prefijo).

    Puntaje = cantidad de palabras de cada clave encontrada, así una frase
    completa pesa más que una palabra suelta. Empata el orden del archivo.
    """
    mejor, mejor_puntaje = None, 0
    for faq in knowledge.get("faqs", []):
        puntaje = 0
        for kw in faq.get("keywords", []):
            kw_n = normalizar(kw)
            if kw_n and re.search(r"(?<![a-z0-9])" + re.escape(kw_n), msg):
                puntaje += len(kw_n.split())
        if puntaje > mejor_puntaje:
            mejor, mejor_puntaje = faq, puntaje
    return mejor, mejor_puntaje


# ---------------------------------------------------------------------------
# Detección de contexto en el texto del usuario
# ---------------------------------------------------------------------------

_SINTOMAS = [
    ("fiebre", r"fiebre|calentura|febril|temperatura alta|escalofrio"),
    ("dolor de cabeza", r"dolor de cabeza|cefalea|me duele la cabeza|le duele la cabeza"),
    ("dolor detrás de los ojos", r"(dolor|duelen|duele).{0,15}ojos"),
    ("dolores musculares o articulares", r"muscul|articulaci|dolor de huesos|dolor de cuerpo|cuerpo cortado|me duele el cuerpo"),
    ("náuseas o vómitos", r"nausea|vomit|ganas de vomitar|arcada"),
    ("sarpullido o manchas en la piel", r"sarpullido|ronchas?|manchas|erupcion|salpullido"),
    ("diarrea", r"diarrea"),
    ("cansancio o malestar general", r"cansancio|debilidad|malestar|decaimiento|fatiga"),
]
_SINTOMAS_C = [(n, re.compile(p)) for n, p in _SINTOMAS]

_PRIMERA_PERSONA = re.compile(
    r"\b(tengo|tiene|tuve|tenemos|siento|sentimos|me duele|me duelen|le duele|le duelen|"
    r"presento|presenta|estoy|esta con|amanecio|empece|empezo|desde (ayer|hace|anoche|el)|"
    r"hace \d+ dias?|mi (hijo|hija|bebe|nino|nina|esposo|esposa|mama|papa|hermano|hermana|"
    r"abuelo|abuela|familiar|pareja|vecino|vecina|companero|companera))\b"
)

_RIESGOS = [
    ("embarazo", r"embaraz|gestante|gestando"),
    ("bebé o menor de 1 año", r"\bbebe\b|recien nacido|lactante|menor de (un|1) ano|\b([1-9]|1[0-1]) (mes|meses)\b"),
    ("persona de 60 años o más", r"adulto mayor|anciano|\babuel[oa]\b|mayor de 60"),
    ("diabetes", r"diabet"),
    ("hipertensión", r"hipertens|presion alta"),
    ("enfermedad renal o cardíaca", r"renal|rinon|cardiac|corazon"),
    ("inmunosupresión", r"inmunosup|quimioterapia|trasplant"),
]
_RIESGOS_C = [(n, re.compile(p)) for n, p in _RIESGOS]

_SALUDO = re.compile(r"^(hola|holi|buenas|buenos dias|buen dia|buenas tardes|buenas noches|hey|saludos|ola)\b")


def _detectar_riesgos(msg):
    riesgos = [n for n, p in _RIESGOS_C if p.search(msg)]
    m = re.search(r"\b(\d{2,3}) anos\b", msg)
    if m and int(m.group(1)) >= 60 and "persona de 60 años o más" not in riesgos:
        riesgos.append("persona de 60 años o más")
    return riesgos


def _detectar_dias(msg):
    m = re.search(r"\b(\d{1,2}) dias?\b", msg)
    if m:
        return int(m.group(1))
    if re.search(r"desde ayer|ayer|anoche", msg):
        return 1
    if re.search(r"desde hoy|hoy", msg):
        return 0
    return None


# ---------------------------------------------------------------------------
# Textos de respuesta
# ---------------------------------------------------------------------------

PIE = (
    "\n\n*Esta orientación es informativa y no reemplaza la evaluación de un profesional de salud. "
    "Si aparece algún signo de alarma, acude de inmediato a emergencia.*"
)

TEMAS = (
    "qué es el dengue, síntomas, signos de alarma, cómo prevenirlo, cuidado del agua y los recipientes, "
    "protección contra picaduras, cómo se transmite, qué hacer si hay fiebre, medicamentos, hidratación, "
    "cuándo y dónde acudir, embarazo, niños y adultos mayores"
)


def _respuesta_alarma(signos):
    lista = "\n".join(f"- {s}" for s in signos)
    return (
        "Por lo que describes, podría existir un signo de alarma:\n\n"
        f"{lista}\n\n"
        "**Busca atención médica de emergencia ahora mismo** o acude al establecimiento de salud más cercano. "
        "No esperes a que el chatbot evalúe más síntomas. Si es posible, pide a alguien que te acompañe y "
        "no conduzcas si te sientes débil o mareado. Esta herramienta no puede determinar la causa de los síntomas."
    )


def _respuesta_sintomas(msg, riesgos):
    sintomas = [n for n, p in _SINTOMAS_C if p.search(msg)]
    dias = _detectar_dias(msg)
    tiene_fiebre = "fiebre" in sintomas

    partes = []
    if sintomas:
        partes.append("Mencionas: " + ", ".join(sintomas) + ".")
    if dias:
        partes.append(f"Indicas que llevas aproximadamente {dias} día(s) con síntomas.")
    partes.append(
        "Estos síntomas pueden aparecer en el dengue, pero también en otras enfermedades, y "
        "**no es posible confirmar dengue mediante este chat**."
    )
    if tiene_fiebre:
        partes.append(
            "Si tienes fiebre y vives o estuviste en una zona con transmisión de dengue, acude a un "
            "establecimiento de salud para evaluación."
        )
    else:
        partes.append(
            "Si los síntomas persisten, empeoran o se acompañan de fiebre, solicita evaluación en un "
            "establecimiento de salud."
        )

    if riesgos:
        nivel = "EVALUACIÓN PRIORITARIA"
        partes.insert(
            0,
            "Mencionas un factor que requiere especial precaución (" + ", ".join(riesgos) + "). "
            "**Es importante que te evalúe un profesional de salud hoy**, sin esperar a que empeore.",
        )
    else:
        nivel = "ORIENTACIÓN Y VIGILANCIA"

    if "vomit" in msg or "nausea" in msg:
        partes.append(
            "Si tienes vómitos, observa si puedes retener líquidos. Si los vómitos se vuelven persistentes "
            "(3 o más en una hora, o 4 o más en seis horas), acude de inmediato a un servicio de salud."
        )

    partes.append(
        "**Qué hacer mientras tanto:** toma líquidos con frecuencia, descansa, y no te automediques: "
        "evita aspirina y antiinflamatorios como el ibuprofeno salvo indicación de un profesional de salud."
    )
    partes.append(
        "**Vigila los signos de alarma:** dolor abdominal intenso y continuo, vómitos persistentes, sangrado, "
        "somnolencia o irritabilidad, dificultad para respirar, manos o pies fríos o debilidad intensa. "
        "Suelen aparecer cuando la fiebre baja: si aparece alguno, acude de inmediato a emergencia."
    )
    return nivel, "\n\n".join(partes)


# ---------------------------------------------------------------------------
# API principal (compatible con app.py)
# ---------------------------------------------------------------------------

def assess_message(message, knowledge):
    """Evalúa un mensaje y devuelve un diccionario.

    Claves compatibles con la versión anterior: urgent, category, response.
    Claves nuevas: source ("alarm", "greeting", "symptoms", "faq", "fallback"),
    signs, level, matched_q.
    """
    msg = normalizar(message)

    # 1) Seguridad primero.
    signos = detectar_alarmas(msg)
    if signos:
        return {
            "urgent": True,
            "category": "Posible signo de alarma",
            "response": _respuesta_alarma(signos),
            "source": "alarm",
            "signs": signos,
            "level": "URGENTE",
            "matched_q": None,
        }

    # 2) Saludo breve.
    if _SALUDO.match(msg) and len(msg.split()) <= 4:
        return {
            "urgent": False,
            "category": "Consulta general",
            "response": (
                "¡Hola! Soy el asistente informativo sobre dengue del prototipo CHAT BOT - DIRESA. "
                "Puedes preguntarme sobre: " + TEMAS + ". "
                "Si tú o alguien presenta un signo de alarma, busca atención médica de inmediato."
            ),
            "source": "greeting",
            "signs": [],
            "level": "INFORMATIVO",
            "matched_q": None,
        }

    # 3) Relato de síntomas propios.
    hay_sintoma = any(p.search(msg) for _, p in _SINTOMAS_C)
    faq, puntaje = _buscar_faq(msg, knowledge)
    # Una coincidencia fuerte (frase de 3+ palabras) con una FAQ específica,
    # por ejemplo "ya no tiene fiebre", gana al relato genérico de síntomas.
    if hay_sintoma and _PRIMERA_PERSONA.search(msg) and puntaje < 3:
        riesgos = _detectar_riesgos(msg)
        nivel, texto = _respuesta_sintomas(msg, riesgos)
        return {
            "urgent": False,
            "category": "Síntomas reportados",
            "response": texto + PIE,
            "source": "symptoms",
            "signs": [],
            "level": nivel,
            "matched_q": None,
        }

    # 4) Pregunta frecuente.
    if faq and puntaje >= 1:
        return {
            "urgent": False,
            "category": faq.get("category", "Consulta general"),
            "response": f"**{faq.get('q', '')}**\n\n{faq.get('a', '')}" + PIE,
            "source": "faq",
            "signs": [],
            "level": "INFORMATIVO",
            "matched_q": faq.get("q"),
        }

    # 5) Respuesta general.
    return {
        "urgent": False,
        "category": "Consulta general",
        "response": (
            "No encontré una respuesta específica para tu consulta. Puedo orientarte sobre: " + TEMAS + ". "
            "Prueba reformular tu pregunta, por ejemplo: «¿Cómo prevenir el dengue?» o «Tengo fiebre y dolor de cabeza». "
            "Si tienes síntomas o dudas sobre tu salud, acude a un establecimiento de salud." + PIE
        ),
        "source": "fallback",
        "signs": [],
        "level": "INFORMATIVO",
        "matched_q": None,
    }


def local_ai_answer(message, knowledge):
    """IA local opcional con Ollama. Devuelve None si no está disponible."""
    host = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    model = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
    faqs = knowledge.get("faqs", [])
    context = "\n".join([f"P: {x.get('q','')}\nR: {x.get('a','')}" for x in faqs])
    prompt = (
        "Eres un asistente educativo de orientación preventiva sobre dengue en Perú. "
        "Responde en español, brevemente y con lenguaje claro. No diagnostiques, no prescribas, "
        "no calcules probabilidades clínicas y no indiques dosis. Si hay síntomas, recomienda evaluación "
        "por un profesional. Si hay signos de alarma, recomienda emergencia. No inventes fuentes. "
        "Usa este material de referencia:\n" + context + "\nConsulta: " + message
    )
    try:
        import requests  # import local: el motor de reglas funciona aunque falte requests
        response = requests.post(
            f"{host.rstrip('/')}/api/generate",
            json={"model": model, "prompt": prompt, "stream": False},
            timeout=45,
        )
        response.raise_for_status()
        text = response.json().get("response", "").strip()
        return text or None
    except Exception:
        return None
