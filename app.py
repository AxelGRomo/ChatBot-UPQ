"""UPQ Assistant (Streamlit). Carga el modelo, recibe el input, aplica fallback y responde."""
import base64
import html
import json
import os
import re
import time
from datetime import datetime

import joblib
import streamlit as st
import streamlit.components.v1 as components
from preprocesamiento import limpiar_texto
import dialogo

def _umbral():
    """Umbral calibrado por entrenar.py (modelo/config.json); 0.45 si el archivo no existe."""
    try:
        return float(json.load(open("modelo/config.json", encoding="utf-8"))["umbral"])
    except Exception:
        return 0.45

UMBRAL = _umbral()              # confianza mínima; por debajo se activa el fallback
LOGO = "assets/logo_upq.png"    # opcional: logo de la UPQ
SITIO = "https://www.upq.mx"
PAUSA_ESCRIBIENDO = 1.2         # segundos de la animación "Preparando respuesta"
FALLBACK = ("Solo puedo responder preguntas sobre la UPQ: admisión, oferta educativa, posgrados, costos, becas, "
            "reinscripción, calendario, contacto, servicio social/estadías, titulación, deporte y cultura, "
            "idiomas, transparencia y servicios estudiantiles. ¿Podrías reformularla?")

ETIQUETAS = {
    "saludo": "Saludo", "despedida": "Despedida", "ubicacion": "Ubicación", "carreras": "Oferta educativa",
    "admision": "Admisión", "costos": "Costos", "becas": "Becas", "inscripcion": "Inscripciones",
    "calendario": "Calendario escolar", "contacto": "Contacto", "servicio_estadia": "Servicio social y estadías",
    "titulacion": "Titulación", "servicios_estudiantiles": "Servicios estudiantiles", "posgrado": "Posgrado",
    "institucion": "Institución", "deporte_cultura": "Deporte y cultura", "idiomas": "Lengua extranjera",
    "transparencia": "Transparencia",
}
# Las intenciones carrera_* comparten etiqueta y tarjeta de fuente con "carreras"
ETIQUETAS.update({k: "Oferta educativa" for k in (
    "carrera_im", "carrera_itiid", "carrera_ita", "carrera_ima",
    "carrera_idia", "carrera_la", "carrera_lcia")})
ETIQUETAS.update({"estacionamiento": "Estacionamiento", "rectoria": "Rectoría", "modalidades": "Modalidades",
                  "duracion_carreras": "Duración de carreras"})
SIN_FUENTE = {"saludo", "despedida", "fallback", "ack"}   # intenciones sin tarjeta de fuente oficial
NAVEGACION = [  # (icono Material, texto, pregunta enviada al clasificador)
    (":material/task_alt:", "Admisiones", "¿Cómo puedo ingresar a la universidad?"),
    (":material/menu_book:", "Oferta educativa", "¿Qué carreras ofrece la UPQ?"),
    (":material/assignment:", "Inscripciones", "¿Cómo me reinscribo?"),
    (":material/star:", "Becas", "¿Qué becas están disponibles?"),
    (":material/description:", "Servicios escolares", "¿Qué servicios para estudiantes hay?"),
    (":material/workspace_premium:", "Titulación", "¿Cómo me titulo?"),
    (":material/mail:", "Contacto", "¿Cuál es el teléfono de la UPQ?"),
]
SUGERENCIAS = [
    ("¿Qué carreras ofrece la UPQ?", "Conoce la oferta educativa", ":material/menu_book:"),
    ("¿Cómo puedo ingresar a la universidad?", "Proceso de admisión", ":material/task_alt:"),
    ("¿Qué becas están disponibles?", "Apoyos para estudiantes", ":material/star:"),
    ("¿Dónde consulto el calendario escolar?", "Fechas y periodos importantes", ":material/calendar_month:"),
]

# ---------------------------------------------------------------- iconos SVG (estilo Lucide)
def svg(paths, size=18, color="#0a2a7a", fill="none"):
    # Construye un icono SVG reutilizable con las rutas proporcionadas.
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="{fill}" '
            f'stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{paths}</svg>')

P_CAP = '<path d="M22 10 12 5 2 10l10 5 10-5z"/><path d="M6 12v5c3 3 9 3 12 0v-5"/>'
P_FACE = ('<rect x="3" y="4" width="18" height="16" rx="5"/><circle cx="9" cy="11" r="1.1" fill="#c8102e" stroke="none"/>'
          '<circle cx="15" cy="11" r="1.1" fill="#c8102e" stroke="none"/><path d="M9 15c1.5 1.2 4.5 1.2 6 0"/>')
P_SPARK = '<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"/>'
P_DOC = '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/><path d="M9 13h6M9 17h6"/>'
P_EXT = '<path d="M14 4h6v6"/><path d="M20 4l-9 9"/><path d="M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/>'
P_OK = '<circle cx="12" cy="12" r="9"/><path d="M8 12l3 3 5-6"/>'

# ---------------------------------------------------------------- modelo
@st.cache_resource
def cargar():
    # Carga una sola vez el modelo, el vectorizador y las respuestas.
    modelo = joblib.load("modelo/modelo.pkl")
    vec = joblib.load("modelo/vectorizador.pkl")
    with open("modelo/respuestas.json", encoding="utf-8") as f:      # generado por entrenar.py
        resp = json.load(f)
    return modelo, vec, resp

modelo, vec, respuestas = cargar()

def clasificar(texto):
    # Limpia el texto y calcula la intención con mayor probabilidad.
    probs = modelo.predict_proba(vec.transform([limpiar_texto(texto)]))[0]
    i = probs.argmax()
    return modelo.classes_[i], float(probs[i]), probs

def responder(texto, mem):
    """Clasifica, aplica el fallback por umbral y devuelve (texto, intención, confianza, sugerencias)."""
    especial = dialogo.regla(texto, mem)                   # nombre, repetir, acuses, "más información"
    if especial:
        return especial
    intencion, conf, probs = clasificar(texto)
    if intencion == "fuera_de_tema" or conf < UMBRAL:
        alterno = dialogo.con_contexto(texto, mem)         # frase corta: se reintenta con el tema anterior
        if alterno:
            i2, c2, p2 = clasificar(alterno)
            if i2 != "fuera_de_tema" and c2 >= UMBRAL:
                intencion, conf, probs = i2, c2, p2
    if intencion == "fuera_de_tema" or conf < UMBRAL:
        return dialogo.componer("fallback", FALLBACK, conf, mem, probs, modelo.classes_)
    return dialogo.componer(intencion, respuestas[intencion], conf, mem, probs, modelo.classes_)

# ---------------------------------------------------------------- estado
# Configura la página y crea el estado compartido de la interfaz.
st.set_page_config(page_title="UPQ Assistant", page_icon=":material/school:", layout="wide",
                   initial_sidebar_state="collapsed")
ss = st.session_state

def ahora():
    # Devuelve la hora actual para marcar los mensajes.
    return datetime.now().strftime("%H:%M")

def conv_vacia(nombre=None):
    # Crea una conversación nueva con memoria independiente.
    return {"titulo": "Nueva conversación", "msgs": [], "hora": ahora(), "mem": dialogo.memoria_nueva(nombre)}

ss.setdefault("convs", [conv_vacia()])
ss.setdefault("actual", 0)
ss.setdefault("responder_a", None)
ss.setdefault("menu", False)             # cajón de navegación (solo pantallas chicas)

def abrir_menu():
    # Muestra el menú lateral en pantallas pequeñas.
    ss.menu = True

def cerrar_menu():
    # Oculta el menú lateral en pantallas pequeñas.
    ss.menu = False

def nueva():
    # Abre una conversación vacía o crea una nueva.
    ss.menu = False
    for i, c in enumerate(ss.convs):          # reutiliza una conversación vacía si ya existe
        if not c["msgs"]:
            ss.actual = i
            return
    ss.convs.insert(0, conv_vacia(ss.convs[ss.actual].get("mem", {}).get("nombre")))   # conserva el nombre
    ss.actual = 0

def abrir(i):
    # Selecciona una conversación del historial.
    ss.actual = i
    ss.menu = False

def borrar_historial():
    # Reinicia las conversaciones y el estado de respuesta.
    ss.convs = [conv_vacia()]
    ss.actual = 0
    ss.responder_a = None
    ss.menu = False

def enviar(pregunta):
    # Guarda la pregunta pendiente y cierra el menú.
    ss.pending = pregunta
    ss.menu = False

# ---------------------------------------------------------------- recibir pregunta
# Lee el texto escrito o una pregunta enviada desde un botón.
prompt = st.chat_input("Escribe tu pregunta sobre la UPQ...")
pregunta = prompt or ss.pop("pending", None)
conv = ss.convs[ss.actual]
if pregunta:
    # Asigna el título y agrega el mensaje del usuario al historial.
    if not conv["msgs"]:
        conv["titulo"] = pregunta if len(pregunta) <= 34 else pregunta[:33] + "…"
        conv["hora"] = ahora()
    conv["msgs"].append({"rol": "user", "txt": pregunta, "hora": ahora()})
    ss.responder_a = pregunta            # la respuesta se genera al final, tras mostrar la animación

# ---------------------------------------------------------------- HTML de los mensajes
URL = re.compile(r"(https?://[^\s<)]*[^\s<).,;:!?])")

def texto_html(txt):
    # Convierte texto seguro a HTML y transforma enlaces en etiquetas clicables.
    seguro = html.escape(txt)
    seguro = URL.sub(r'<a href="\1" target="_blank">\1</a>', seguro)
    return "".join(f'<div class="para">{p}</div>' for p in re.split(r"\n+", seguro) if p.strip())

AV_BOT = f'<div class="av-b">{svg(P_FACE, 22)}</div>'

def html_usuario(m):
    # Genera la burbuja HTML del mensaje enviado por el usuario.
    return (f'<div class="row u"><div class="bub-u">{html.escape(m["txt"])}<span class="t">{m["hora"]}</span></div>'
            f'<div class="av-u">TÚ</div></div>')

def html_bot(m):
    # Construye la tarjeta visual de una respuesta del asistente.
    ok = m["intencion"] != "fallback"
    pill = (f'<span class="pill-ok">{svg(P_OK, 12, "#0f7a43")} Respuesta lista</span>' if ok
            else '<span class="pill-warn">Sin coincidencia</span>')
    fuente = ""
    if m["intencion"] not in SIN_FUENTE:
        fuente = (f'<div class="src"><div class="src-i">{svg(P_DOC, 20, "#c8102e")}</div>'
                  f'<div class="src-t"><small>Fuente oficial</small><b>{ETIQUETAS.get(m["intencion"], "Información")} · Portal oficial UPQ</b></div>'
                  f'<a class="src-l" href="{SITIO}" target="_blank">Consultar fuente {svg(P_EXT, 13, "#0f172a")}</a></div>'
                  f'<div class="fn">{svg(P_OK, 13, "#0f7a43")} Información basada en páginas públicas oficiales de la UPQ.</div>')
    etiqueta = ETIQUETAS.get(m["intencion"], "Sin reconocer")
    if m["intencion"] == "ack":
        meta = m["hora"]
    elif m["conf"] is None:                       # respuesta por reglas (repetir, "más información")
        meta = f'{etiqueta} · {m["hora"]}'
    else:
        meta = f'{etiqueta} · confianza {m["conf"]:.0%} · {m["hora"]}'
    return (f'<div class="row b">{AV_BOT}<div class="card-b">'
            f'<div class="bh"><span class="nm">{svg(P_SPARK, 14)} UPQ Assistant</span>{pill}</div>'
            f'<div class="bt">{texto_html(m["txt"])}</div>{fuente}'
            f'<div class="tm">{meta}</div></div></div>')

TYPING = (f'<div class="row b">{AV_BOT}<div class="typing"><span class="d d1"></span><span class="d d2"></span>'
          '<span class="d d3"></span><span class="tl">Preparando respuesta</span></div></div>')

# ---------------------------------------------------------------- estilos
# Define la apariencia adaptable del menú, el chat y los mensajes.
st.markdown("""
<style>
#MainMenu, footer, header[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stAppDeployButton"],
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], [data-testid="collapsedControl"] {display:none !important;}
.stApp {background:#f7f8fc;}

/* ================= BARRA DE NAVEGACIÓN (fija en escritorio, cajón en pantallas chicas) ================= */
:is(.st-key-nav, .st-key-nav_open) {position:fixed; top:0; left:0; bottom:0; width:260px; z-index:1000; overflow-y:auto;
   background:linear-gradient(180deg,#0a2a7a 0%,#0b1f5e 55%,#3a1236 100%); padding:1.1rem .9rem 6rem; transition:transform .25s ease;}
:is(.st-key-nav, .st-key-nav_open) * {color:#e8edff;}
:is(.st-key-nav, .st-key-nav_open) .stButton>button {background:transparent; border:none; box-shadow:none; width:100%;
   justify-content:flex-start; padding:.5rem .7rem; font-weight:500; border-radius:10px; min-height:0;}
:is(.st-key-nav, .st-key-nav_open) .stButton>button>div {justify-content:flex-start; width:100%; text-align:left;}
:is(.st-key-nav, .st-key-nav_open) .stButton>button:hover {background:rgba(255,255,255,.10);}
:is(.st-key-nav, .st-key-nav_open) .stButton>button:focus {outline:none; box-shadow:none;}
:is(.st-key-nav, .st-key-nav_open) .st-key-nueva_side button {background:#c8102e; font-weight:700; padding:.75rem;
   border-radius:12px; box-shadow:0 6px 16px rgba(200,16,46,.35);}
:is(.st-key-nav, .st-key-nav_open) .st-key-nueva_side button>div {justify-content:center;}
:is(.st-key-nav, .st-key-nav_open) .st-key-nueva_side button:hover {background:#a80d26;}
:is(.st-key-nav, .st-key-nav_open) .st-key-hist_m button[data-testid="stBaseButton-primary"] {background:rgba(255,255,255,.16);}
:is(.st-key-nav, .st-key-nav_open) .st-key-hist_m button p:last-child:not(:first-child) {font-size:.72rem; opacity:.65;}
.st-key-navclose {position:absolute; top:.8rem; right:.7rem; width:auto !important;}
.st-key-navclose button {width:38px !important; padding:.3rem !important; min-height:0; justify-content:center !important;}
.logo {display:flex; align-items:center; gap:.7rem; margin-bottom:1.1rem;}
.logo .lg {width:46px; height:46px; border-radius:12px; background:#fff; display:flex; align-items:center;
   justify-content:center; overflow:hidden;}
.logo .lg img {width:100%; height:100%; object-fit:contain;}
.logo b {font-size:1.25rem; letter-spacing:.08em; display:block; line-height:1.1; color:#fff;}
.logo small {color:#ff6b81 !important; letter-spacing:.22em; font-weight:700; font-size:.65rem;}
.sec {font-size:.68rem; letter-spacing:.14em; font-weight:700; color:#9fb0e8 !important; margin:1.2rem 0 .3rem .5rem;}
.st-key-about {position:absolute; left:14px; right:14px; bottom:14px;}
.st-key-about button {background:rgba(255,255,255,.07) !important; border:1px solid rgba(255,255,255,.16) !important;
   border-radius:14px !important; padding:.7rem .8rem !important;}
.st-key-about button p {margin:0; line-height:1.25;}
.st-key-about button p:last-child:not(:first-child) {font-size:.72rem; opacity:.7;}

/* botón hamburguesa (solo pantallas chicas) */
.st-key-menubtn {position:fixed; top:.9rem; left:1rem; z-index:900; width:auto !important;}
.st-key-menubtn button {background:#fff; border:1px solid #e2e8f0; border-radius:12px; width:42px; height:42px; min-height:0;
   padding:0; box-shadow:0 2px 8px rgba(15,23,42,.06); justify-content:center;}
.st-key-menubtn button>div {justify-content:center;}
.st-key-menubtn button span {color:#0f172a;}

/* ================= ESCRITORIO ANCHO: 3 columnas ================= */
@media (min-width: 1180px) {
  .st-key-navclose, .st-key-menubtn, .st-key-hist_m {display:none !important;}
  .st-key-hist {position:fixed; top:0; bottom:0; left:260px; width:280px; background:#fff; z-index:20;
     border-right:1px solid #e2e8f0; padding:1.2rem 1rem; overflow-y:auto;}
  [data-testid="stMainBlockContainer"] {max-width:none; padding:1.2rem 3rem 7rem calc(540px + 3rem);}
  [data-testid="stBottom"] > div {padding-left:calc(540px + 3rem) !important; padding-right:3rem !important;}
}

/* ================= PANTALLAS MEDIANAS Y CHICAS: cajón ================= */
@media (max-width: 1179px) {
  :is(.st-key-nav, .st-key-nav_open) {width:min(300px, 86vw);}
  .st-key-nav {transform:translateX(-105%);}
  .st-key-nav_open {transform:none; box-shadow:0 0 0 100vmax rgba(15,23,42,.5);}
  .st-key-hist {display:none !important;}
  [data-testid="stMainBlockContainer"] {max-width:none; padding:1.1rem 1rem 7rem 1rem;}
  [data-testid="stBottom"] > div {padding-left:1rem !important; padding-right:1rem !important;}
  .top {padding-left:3.4rem; min-height:42px;}
  .top .pre {display:none;}
}
@media (max-width: 700px) {
  .top .pt, .top a.site {display:none;}
  .pill {padding:.3rem .5rem;}
  .hero h1 {font-size:1.9rem;}
  .bub-u {max-width:86%;}
  .st-key-cards [data-testid="stHorizontalBlock"] {flex-direction:column;}
}

/* ================= PANEL DE CONVERSACIONES ================= */
.st-key-hist .esp {font-size:.62rem; letter-spacing:.14em; font-weight:700; color:#94a3b8; margin:0;}
.st-key-hist .tit {font-size:1.15rem; color:#0f172a; margin:0;}
.st-key-hist .hdr {font-size:.66rem; letter-spacing:.12em; font-weight:700; color:#64748b; margin:.4rem 0;}
.st-key-hist .stButton>button {background:transparent; border:1px solid transparent; box-shadow:none; color:#0f172a;
   width:100%; justify-content:flex-start; text-align:left; border-radius:12px; padding:.6rem .7rem;}
.st-key-hist .stButton>button:hover {background:#f1f5f9;}
.st-key-hist .stButton>button p {margin:0; line-height:1.3; color:#0f172a;}
.st-key-hist .stButton>button p:last-child:not(:first-child) {font-size:.72rem; color:#94a3b8;}
.st-key-hist button[data-testid="stBaseButton-primary"] {background:#eef2ff; border:1px solid #c7d2fe; color:#0f172a;}
.st-key-nueva_hist button {background:#111827 !important; color:#fff !important; border-radius:10px !important;
   padding:.35rem .7rem !important; font-weight:700 !important; justify-content:center !important;}
.st-key-nueva_hist button p {color:#fff !important;}

/* ================= ÁREA PRINCIPAL ================= */
[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] {max-width:880px; margin:0 auto;}
.top {display:flex; align-items:center; justify-content:space-between; padding-bottom:.8rem;
   border-bottom:1px solid #e2e8f0; margin-bottom:1rem;}
.top .bc {color:#64748b; font-size:.9rem;} .top .bc b {color:#0f172a;}
.pill {display:inline-flex; align-items:center; gap:.4rem; background:#e8f8ef; color:#0f7a43; border:1px solid #bfe9d1;
   padding:.3rem .8rem; border-radius:999px; font-size:.78rem; font-weight:600;}
.pill i {width:8px; height:8px; background:#22c55e; border-radius:50%; display:inline-block;}
.top a.site {border:1px solid #e2e8f0; background:#fff; color:#0f172a !important; text-decoration:none;
   padding:.3rem .8rem; border-radius:8px; font-size:.78rem; font-weight:600; margin-left:.6rem;}
.top .av {display:inline-flex; width:32px; height:32px; border-radius:50%; background:#0a2a7a; margin-left:.8rem;
   align-items:center; justify-content:center; vertical-align:middle;}

.hero {text-align:center; padding:2.2rem 0 1.5rem;}
.hero .bot {width:84px; height:84px; margin:0 auto 1rem; background:#fff; border-radius:24px;
   display:flex; align-items:center; justify-content:center; box-shadow:0 10px 30px rgba(15,23,42,.10);}
.hero .tag {color:#0a2a7a; font-size:.7rem; font-weight:800; letter-spacing:.15em; display:inline-flex; gap:.4rem; align-items:center;}
.hero h1 {font-size:2.6rem; font-weight:500; margin:.3rem 0; color:#0f172a; padding:0;}
.hero h1 span {color:#c8102e;}
.hero p {color:#64748b; max-width:420px; margin:0 auto;}

.st-key-cards .stButton>button {background:#fff; border:1px solid #e2e8f0; border-radius:14px; width:100%;
   min-height:78px; padding:.9rem 1.1rem; justify-content:flex-start; text-align:left; color:#0f172a;
   box-shadow:0 2px 8px rgba(15,23,42,.04); transition:.15s;}
.st-key-cards .stButton>button:hover {border-color:#c8102e; transform:translateY(-1px);}
.st-key-cards .stButton>button p {margin:0; color:#0f172a; line-height:1.35;}
.st-key-cards .stButton>button p:last-child:not(:first-child) {color:#64748b; font-size:.78rem;}
.st-key-cards .stButton>button span[data-testid="stIconMaterial"] {color:#0a2a7a; font-size:1.4rem; margin-right:.5rem;}

/* ================= CHAT ================= */
.chat-head {display:flex; align-items:center; gap:.8rem; padding:.2rem 0 1rem; border-bottom:1px solid #e2e8f0;}
.chat-head .who b {display:block; color:#0f172a; font-size:.95rem;} .chat-head .who small {color:#94a3b8; font-size:.72rem;}
.chat-head .disp {margin-left:auto; color:#64748b; font-size:.72rem; display:flex; align-items:center; gap:.35rem;}
.chat-head .disp i {width:7px; height:7px; border-radius:50%; background:#22c55e; display:inline-block;}
.sep {display:flex; align-items:center; gap:.8rem; margin:1.1rem 0; color:#94a3b8; font-size:.66rem; letter-spacing:.14em;}
.sep:before, .sep:after {content:""; flex:1; height:1px; background:#e2e8f0;}
.row {display:flex; gap:.7rem; margin:0 0 1.1rem; align-items:flex-start;}
.row.u {justify-content:flex-end;}
.av-b {flex:0 0 auto; width:38px; height:38px; border-radius:12px; background:#eaf2fb; border:1px solid #d4e3f5;
   display:flex; align-items:center; justify-content:center;}
.av-u {flex:0 0 auto; width:28px; height:28px; border-radius:9px; background:#0a2a7a; color:#fff !important; font-size:.62rem;
   font-weight:800; display:flex; align-items:center; justify-content:center; margin-top:auto;}
.bub-u {max-width:70%; background:linear-gradient(135deg,#0a2a7a,#0d3a9e); color:#fff !important; padding:.8rem 1.1rem .5rem;
   border-radius:18px 18px 4px 18px; box-shadow:0 6px 16px rgba(10,42,122,.25); line-height:1.45; word-wrap:break-word;}
.bub-u .t {display:block; text-align:right; font-size:.62rem; opacity:.7; margin-top:.2rem; color:#fff !important;}
.card-b {flex:1; min-width:0; background:#fff; border:1px solid #e2e8f0; border-radius:6px 18px 18px 18px;
   padding:.9rem 1.1rem .6rem; box-shadow:0 4px 14px rgba(15,23,42,.05);}
.bh {display:flex; justify-content:space-between; align-items:center; margin-bottom:.6rem; gap:.5rem; flex-wrap:wrap;}
.nm {display:inline-flex; align-items:center; gap:.35rem; font-weight:700; font-size:.74rem; color:#0a2a7a;}
.pill-ok {display:inline-flex; align-items:center; gap:.3rem; background:#e8f8ef; color:#0f7a43; border:1px solid #bfe9d1;
   border-radius:999px; padding:.15rem .6rem; font-size:.66rem; font-weight:700;}
.pill-warn {background:#fff6e5; color:#9a6200; border:1px solid #f5dca6; border-radius:999px; padding:.15rem .6rem;
   font-size:.66rem; font-weight:700;}
.bt .para {color:#0f172a; line-height:1.55; margin:0 0 .5rem; font-size:.93rem; word-wrap:break-word;}
.bt a {color:#1d4ed8;}
.src {display:flex; align-items:center; gap:.8rem; background:#f4f8fc; border:1px solid #d9e6f2; border-radius:12px;
   padding:.7rem .9rem; margin:.7rem 0 .5rem;}
.src-i {width:38px; height:38px; border-radius:10px; background:#fde8ec; display:flex; align-items:center; justify-content:center; flex:0 0 auto;}
.src-t {flex:1; min-width:0;} .src-t small {display:block; color:#94a3b8; font-size:.62rem;}
.src-t b {color:#0f172a; font-size:.82rem;}
.src-l {display:inline-flex; align-items:center; gap:.35rem; font-weight:700; font-size:.74rem; color:#0f172a !important; text-decoration:none;}
.fn {display:flex; align-items:center; gap:.4rem; color:#0f7a43; font-size:.68rem; margin-bottom:.3rem;}
.tm {text-align:right; color:#94a3b8; font-size:.66rem; margin-top:.2rem;}

/* animación "escribiendo" */
.typing {display:inline-flex; align-items:center; gap:.45rem; background:#fff; border:1px solid #e2e8f0;
   border-radius:6px 18px 18px 18px; padding:.9rem 1.1rem; box-shadow:0 4px 14px rgba(15,23,42,.05);}
.typing .d {width:8px; height:8px; border-radius:50%; background:#c8102e; animation:pulso 1.2s infinite ease-in-out;}
.typing .d2 {background:#e58a99; animation-delay:.2s;} .typing .d3 {background:#f2bcc6; animation-delay:.4s;}
.typing .tl {margin-left:.4rem; color:#64748b; font-size:.8rem;}
@keyframes pulso {0%,80%,100% {transform:scale(.7); opacity:.35;} 40% {transform:scale(1.15); opacity:1;}}

.nota {text-align:center; color:#94a3b8; font-size:.72rem; margin-top:.6rem;}

/* ================= CAJA DE TEXTO ================= */
[data-testid="stBottom"], [data-testid="stBottom"] > div {background:#f7f8fc !important;}
[data-testid="stChatInput"] {max-width:880px; margin:0 auto; background:#fff !important; border:1px solid #e2e8f0;
   border-radius:14px; box-shadow:0 2px 8px rgba(15,23,42,.05);}
[data-testid="stChatInput"] * {background-color:transparent;}
[data-testid="stChatInput"] textarea {color:#0f172a !important;}
[data-testid="stChatInputSubmitButton"] {background:#c8102e !important; color:#fff !important; border-radius:10px;}
[data-testid="stDialog"] div[role="dialog"] {border-radius:20px; padding:.6rem;}

/* ajustes finales */
.top {flex-wrap:nowrap; white-space:nowrap; gap:.5rem;}
.top .bc {overflow:hidden; text-overflow:ellipsis;}
.src {flex-wrap:wrap;}
.src-t {min-width:150px;}
.src-t b {overflow-wrap:anywhere;}
.card-b, .bub-u {overflow-wrap:anywhere;}
.st-key-hist .stButton>button>div, .st-key-cards .stButton>button>div {justify-content:flex-start; width:100%; text-align:left;}
.st-key-nueva_hist button>div {justify-content:center !important;}
.st-key-sugs {margin:-.3rem 0 .8rem 3rem;}
.st-key-sugs .stButton>button {background:#fff; border:1px solid #c7d2fe; color:#0a2a7a; border-radius:999px; min-height:0;
   padding:.3rem .9rem; font-size:.8rem; font-weight:600;}
.st-key-sugs .stButton>button:hover {border-color:#c8102e; color:#c8102e;}
.st-key-sugs .stButton>button p {margin:0; color:inherit;}
@media (max-width: 700px) {.st-key-sugs {margin-left:0;}}
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------- modal "Acerca del asistente"
@st.dialog("Acerca de UPQ Assistant")
def acerca():
    # Explica brevemente cómo clasifica y responde el asistente.
    st.write("Asistente universitario local para resolver preguntas frecuentes de la Universidad Politécnica de "
             "Querétaro. Usa aprendizaje supervisado con scikit-learn: vectoriza tu pregunta con TF-IDF y un "
             f"clasificador entrenado la asigna a una de {len(modelo.classes_) - 1} intenciones, de las que obtiene la respuesta.")
    st.write(f"Si la confianza del modelo es menor a {UMBRAL:.0%}, el asistente te pedirá reformular la pregunta. "
             "Recuerda el contexto de la conversación (tu nombre y el último tema) para responder de forma más natural. "
             "Todo se ejecuta en tu equipo, sin APIs ni servicios en la nube.")
    if st.button("Entendido", type="primary"):
        st.rerun()

def lista_historial(prefijo):
    # Muestra las conversaciones con mensajes y permite abrirlas.
    hay = False
    for i, c in enumerate(ss.convs):
        if c["msgs"]:
            hay = True
            sub = "Ahora" if i == ss.actual else f"Hoy · {c['hora']}"
            st.button(f"**{c['titulo']}**\n\n{sub}", icon=":material/chat_bubble:", key=f"{prefijo}_{i}",
                      on_click=abrir, args=(i,), type="primary" if i == ss.actual else "secondary",
                      use_container_width=True)
    if not hay:
        st.caption("Aún no hay conversaciones.")

# ---------------------------------------------------------------- navegación (fija en escritorio, cajón en celular)
with st.container(key="nav_open" if ss.menu else "nav"):
    # Contiene el menú lateral y sus accesos rápidos.
    with st.container(key="navclose"):
        st.button("", icon=":material/close:", key="btn_cerrar", on_click=cerrar_menu)
    if os.path.exists(LOGO):
        b64 = base64.b64encode(open(LOGO, "rb").read()).decode()
        icono = f'<img src="data:image/png;base64,{b64}">'
    else:
        icono = svg(P_CAP, 26)
    st.markdown(f'<div class="logo"><div class="lg">{icono}</div><div><b>UPQ</b><small>ASSISTANT</small></div></div>',
                unsafe_allow_html=True)
    st.button("Nueva conversación", icon=":material/add:", key="nueva_side", on_click=nueva, use_container_width=True)
    st.button("Inicio del asistente", icon=":material/auto_awesome:", key="inicio", on_click=nueva, use_container_width=True)

    st.markdown('<div class="sec">INFORMACIÓN UPQ</div>', unsafe_allow_html=True)
    # Convierte cada opción del menú en una pregunta enviada al asistente.
    for ico, texto, preg in NAVEGACION:
        st.button(texto, icon=ico, key=f"go_{texto}", on_click=enviar, args=(preg,), use_container_width=True)

    with st.container(key="hist_m"):          # el historial vive aquí solo en pantallas chicas
        st.markdown('<div class="sec">HISTORIAL RECIENTE</div>', unsafe_allow_html=True)
        lista_historial("convm")

    with st.container(key="about"):
        if st.button("**Acerca del asistente**\n\nConoce cómo funciona", icon=":material/info:", key="btn_about",
                     use_container_width=True):
            acerca()

# ---------------------------------------------------------------- panel de conversaciones (escritorio ancho)
with st.container(key="hist"):
    # Muestra el historial completo en pantallas grandes.
    c1, c2 = st.columns([3, 1.4], vertical_alignment="center")
    c1.markdown('<p class="esp">TU ESPACIO</p><p class="tit">Conversaciones</p>', unsafe_allow_html=True)
    c2.button("Nueva", key="nueva_hist", on_click=nueva)
    h1, h2 = st.columns([4, 1], vertical_alignment="center")
    h1.markdown('<p class="hdr">HISTORIAL RECIENTE</p>', unsafe_allow_html=True)
    h2.button("", icon=":material/delete:", key="borrar", on_click=borrar_historial, help="Borrar historial")
    lista_historial("conv")

# ---------------------------------------------------------------- botón hamburguesa (pantallas chicas)
with st.container(key="menubtn"):
    # Muestra el botón para abrir el menú en pantallas pequeñas.
    st.button("", icon=":material/menu:", key="btn_menu", on_click=abrir_menu)

# ---------------------------------------------------------------- pantalla principal
# Renderiza la barra superior y decide si muestra inicio o conversación.
st.markdown(
    f'<div class="top"><div class="bc"><span class="pre">UPQ Assistant &nbsp;/&nbsp; </span><b>Asistente universitario</b></div>'
    f'<div><span class="pill"><i></i><span class="pt">Sistema local activo</span></span>'
    f'<a class="site" href="{SITIO}" target="_blank">Sitio oficial ↗</a>'
    f'<span class="av">{svg(P_CAP, 18, "#ffffff")}</span></div></div>',
    unsafe_allow_html=True)

conv = ss.convs[ss.actual]
if not conv["msgs"]:
    # Presenta el asistente y sus preguntas sugeridas.
    st.markdown(
        f'<div class="hero"><div class="bot">{svg(P_FACE, 46)}</div>'
        f'<div class="tag">{svg(P_CAP, 14)} TU GUÍA UNIVERSITARIA</div>'
        '<h1>¡Hola! Soy <span>UPQ Assistant</span></h1>'
        '<p>Estoy aquí para ayudarte a encontrar información sobre la Universidad Politécnica de Querétaro.</p></div>',
        unsafe_allow_html=True)
    with st.container(key="cards"):
        cols = st.columns(2)
        for k, (q, sub, ico) in enumerate(SUGERENCIAS):
            with cols[k % 2]:
                st.button(f"**{q}**\n\n{sub}", icon=ico, key=f"sug_{k}", on_click=enviar, args=(q,),
                          use_container_width=True)
else:
    # Renderiza el encabezado y todos los mensajes del chat.
    st.markdown('<div class="chat-head">' + AV_BOT +
                '<div class="who"><b>UPQ Assistant</b><small>Información institucional verificada</small></div>'
                '<div class="disp"><i></i>Disponible</div></div>'
                '<div class="sep">CONVERSACIÓN DE HOY</div>', unsafe_allow_html=True)
    cuerpo = "".join(html_usuario(m) if m["rol"] == "user" else html_bot(m) for m in conv["msgs"])
    st.markdown(cuerpo, unsafe_allow_html=True)

    ultimo = conv["msgs"][-1]
    if ultimo["rol"] == "assistant" and ultimo.get("sugs"):     # temas relacionados / "¿quisiste decir...?"
        with st.container(key="sugs"):
            # Crea botones con temas relacionados a la respuesta.
            cols = st.columns(len(ultimo["sugs"]))
            for k, (etiqueta, pregunta_s) in enumerate(ultimo["sugs"]):
                cols[k].button(etiqueta, key=f"sg_{ss.actual}_{len(conv['msgs'])}_{k}", on_click=enviar,
                               args=(pregunta_s,), use_container_width=True)

    if ss.responder_a:                                   # animación "preparando respuesta"
        # Genera la respuesta después de mostrar la animación de escritura.
        espacio = st.empty()
        espacio.markdown(TYPING, unsafe_allow_html=True)
        time.sleep(PAUSA_ESCRIBIENDO)
        texto, intencion, conf, sugs = responder(ss.responder_a, conv.setdefault("mem", dialogo.memoria_nueva()))
        conv["msgs"].append({"rol": "assistant", "txt": texto, "intencion": intencion, "conf": conf,
                             "sugs": sugs, "hora": ahora()})
        ss.responder_a = None
        st.rerun()

    components.html(
        "<script>const m=window.parent.document.querySelector('[data-testid=\"stMain\"]')||"
        "window.parent.document.querySelector('section.main');"
        "if(m){m.scrollTo({top:m.scrollHeight,behavior:'smooth'});}</script>", height=0)

st.markdown('<div class="nota">Las respuestas se basan en información institucional disponible.</div>',
            unsafe_allow_html=True)