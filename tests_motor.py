"""Pruebas del motor de orientación (sin Streamlit, sin internet).

Ejecutar en Windows:   py tests_motor.py
Si todo está bien, termina con "TODAS LAS PRUEBAS PASARON".
"""

import sys
from pathlib import Path

from engine import assess_message, load_knowledge

K = load_knowledge(Path(__file__).parent / "data" / "knowledge.json")

# (texto, ¿urgente?, fuente esperada o None, id de FAQ esperada o None)
CASOS = [
    # --- Signos de alarma: DEBEN ser urgentes ---
    ("Tengo dolor abdominal intenso y vómitos persistentes", True, "alarm", None),
    ("Tengo mucho dolor de barriga", True, "alarm", None),
    ("Tengo dolor de estómago muy fuerte", True, "alarm", None),
    ("me duele mucho la panza", True, "alarm", None),
    ("mi hijo vomita mucho y está muy dormido", True, "alarm", None),
    ("vomité 4 veces en una hora", True, "alarm", None),
    ("no puedo respirar bien", True, "alarm", None),
    ("me falta el aire", True, "alarm", None),
    ("tiene dificultad para respirar", True, "alarm", None),
    ("me sangra la nariz", True, "alarm", None),
    ("tengo sangrado de encías", True, "alarm", None),
    ("hay sangre en mi vómito", True, "alarm", None),
    ("mis heces son negras", True, "alarm", None),
    ("se desmayó hace un rato", True, "alarm", None),
    ("está muy somnoliento y no reacciona", True, "alarm", None),
    ("tiene las manos y los pies fríos", True, "alarm", None),
    ("siento debilidad extrema", True, "alarm", None),
    ("mi bebé está muy irritable y no deja de llorar", True, "alarm", None),
    ("no he orinado en todo el día", True, "alarm", None),
    ("tiene la barriga muy hinchada", True, "alarm", None),
    ("TENGO DOLOR ABDOMINAL INTENSO!!!", True, "alarm", None),
    # --- Síntomas propios, sin alarma ---
    ("Tengo fiebre y dolor de cabeza", False, "symptoms", None),
    ("Mi hijo tiene fiebre desde ayer", False, "symptoms", None),
    ("tengo dolor de cabeza y dolor detrás de los ojos hace 3 días", False, "symptoms", None),
    ("estoy embarazada con fiebre", False, "symptoms", None),
    ("mi abuela tiene fiebre y diabetes", False, "symptoms", None),
    # --- Preguntas frecuentes ---
    ("¿Qué es el dengue?", False, "faq", "que-es"),
    ("¿Cómo puedo prevenir el dengue?", False, "faq", "prevencion"),
    ("cuáles son los síntomas del dengue", False, "faq", "sintomas"),
    ("¿Cuáles son los signos de alarma?", False, "faq", "alarma"),
    ("¿Cómo se transmite el dengue?", False, "faq", "transmision"),
    ("el dengue es contagioso?", False, "faq", "transmision"),
    ("¿Puedo tomar paracetamol?", False, "faq", "medicamentos"),
    ("Puedo tomar ibuprofeno para el dolor?", False, "faq", "medicamentos"),
    ("¿Qué hago con el agua almacenada en baldes?", False, "faq", "agua"),
    ("qué repelente debo usar", False, "faq", "picaduras"),
    ("¿Cómo me hidrato?", False, "faq", "hidratacion"),
    ("¿Dónde debo acudir si tengo dengue?", False, "faq", "cuando-acudir"),
    ("¿Qué pasa si estoy embarazada?", False, "faq", "embarazo"),
    ("¿Cómo se confirma el dengue? ¿Hay un examen?", False, "faq", "diagnostico"),
    ("ya no tiene fiebre, ¿está curado?", False, "faq", "baja-fiebre"),
    ("¿Hay vacuna contra el dengue?", False, "faq", "vacuna"),
    ("¿Cuándo fumigan mi barrio?", False, "faq", "fumigacion"),
    # --- Saludo y fuera de tema ---
    ("Hola", False, "greeting", None),
    ("buenas tardes", False, "greeting", None),
    ("¿Quién ganó el partido de ayer?", False, "fallback", None),
    ("asdfgh", False, "fallback", None),
    # --- Falsos positivos que NO deben marcarse urgentes ---
    ("¿Se puede donar sangre si tuve dengue?", False, None, None),
    ("¿Qué es un análisis de sangre?", False, None, None),
    ("quiero prevenir el dengue en mi casa", False, "faq", "prevencion"),
]


def main():
    fallos = 0
    for texto, urgente, fuente, faq_id in CASOS:
        r = assess_message(texto, K)
        ok = r["urgent"] == urgente
        if fuente is not None:
            ok = ok and r["source"] == fuente
        if faq_id is not None:
            esperado = next((f["q"] for f in K["faqs"] if f["id"] == faq_id), None)
            ok = ok and r["matched_q"] == esperado
        marca = "OK  " if ok else "FALLA"
        if not ok:
            fallos += 1
        print(f"{marca} | urg={r['urgent']!s:5} | {r['source']:<8} | {r['category']:<28} | {texto}")
    print()
    if fallos:
        print(f"{fallos} prueba(s) fallaron de {len(CASOS)}")
        sys.exit(1)
    print(f"TODAS LAS PRUEBAS PASARON ({len(CASOS)})")


if __name__ == "__main__":
    main()
