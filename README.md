# DIRESA Áncash · Dengue IA (prototipo académico)

Aplicación web gratuita con Streamlit, motor de reglas de seguridad, IA local opcional mediante Ollama, paneles de revisión y métricas de uso.

## 1. Requisitos
- Python 3.10 o superior.
- Git (para publicar).
- Opcional: Ollama y un modelo local compatible, por ejemplo `llama3.2:3b`.

## 2. Ejecutar en Windows
Abre PowerShell dentro de esta carpeta:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:ADMIN_PASSWORD="una-clave-larga"
streamlit run app.py
```

Si PowerShell bloquea la activación, puedes ejecutar directamente:
```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

En Linux/macOS:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export ADMIN_PASSWORD='una-clave-larga'
streamlit run app.py
```

Abre la URL local que indique Streamlit (normalmente http://localhost:8501).

## 3. Activar IA local (opcional)
Instala Ollama desde https://ollama.com/ y descarga un modelo:
```bash
ollama pull llama3.2:3b
ollama serve
```
En otra terminal inicia la aplicación con:
```powershell
$env:OLLAMA_HOST="http://localhost:11434"
$env:OLLAMA_MODEL="llama3.2:3b"
streamlit run app.py
```
La IA local requiere memoria y capacidad de procesamiento. Si Ollama no responde, la app utiliza el motor informativo basado en reglas. En Streamlit Cloud, Ollama local de tu PC no estará disponible: la app seguirá funcionando con reglas y contenido local.

## 4. Publicar gratis en Streamlit Community Cloud
1. Crea una cuenta en https://github.com/ y un repositorio nuevo.
2. Sube todos los archivos de esta carpeta (incluye `app.py`, `engine.py`, `database.py`, `requirements.txt`, `data/` y `.streamlit/`).
3. Entra a https://share.streamlit.io/ e inicia sesión con GitHub.
4. Selecciona el repositorio, la rama y `app.py`.
5. En Advanced settings / Secrets agrega:
```toml
ADMIN_PASSWORD = "usa-una-clave-larga-y-única"
```
6. Despliega. Comparte el enlace como demostración académica, indicando claramente que no es un servicio oficial.

## 5. Paneles
- Panel médico: requiere `ADMIN_PASSWORD`; muestra registros de prueba y bandeja de sugerencias.
- Panel administrativo: métricas de uso, categorías, alertas detectadas y descarga CSV.
- La cola de revisión no modifica el conocimiento automáticamente. Un profesional debe revisar y aprobar cualquier cambio antes de incorporarlo a `data/knowledge.json`.

## 6. Seguridad, privacidad y uso responsable
- No ingreses datos personales, DNI, direcciones, teléfonos, nombres ni historias clínicas.
- No uses información real de pacientes para probar o presentar la demo.
- Usa únicamente datos ficticios y pruebas controladas.
- El archivo SQLite es local y el almacenamiento en Streamlit Community Cloud puede ser efímero. No es una base de datos clínica ni un repositorio seguro para información sanitaria.
- La autenticación incluida es una protección básica para prototipo, no un sistema institucional de identidad o control de acceso.
- No recolectes ni compartas datos de salud sin evaluación legal, consentimiento, medidas de seguridad y autorización institucional.
- No afirmes que las consultas son casos confirmados, probables u oficiales de dengue. Son interacciones autodeclaradas del chatbot.
- No uses logotipos, nombre institucional como aval ni identidad gráfica oficial sin autorización de DIRESA Áncash.

## 7. Alcance clínico
Este prototipo no diagnostica, no descarta dengue, no calcula riesgo clínico y no prescribe medicamentos. Las reglas de palabras clave son incompletas y no sustituyen un protocolo oficial de triaje. Toda la información debe contrastarse con la normativa vigente del MINSA y validarse con profesionales de salud antes de cualquier piloto.

## 8. Pruebas recomendadas
- Consulta general: "¿Cómo puedo prevenir el dengue?"
- Síntomas sin alarma: "Tengo fiebre y dolor de cabeza."
- Posible alarma: "Tengo dolor abdominal intenso y vómitos persistentes."
Comprueba que el caso con posible alarma indique atención urgente sin depender de Ollama.

## 9. Estructura
```
diresa_ancash_dengue_ia/
├── app.py
├── engine.py
├── database.py
├── requirements.txt
├── README.md
├── .env.example
├── .gitignore
├── .streamlit/config.toml
└── data/knowledge.json
```
