"""UPQ Assistant (Streamlit). Carga el modelo, recibe el input, aplica fallback y responde."""
import base64, os
from string import Template

import joblib
import pandas as pd
import streamlit as st
from preprocesamiento import limpiar_texto

UMBRAL = 0.45  # confianza mínima; por debajo se activa el fallback
LOGO = "assets/logo_upq.png"  # opcional: coloca aquí el logo de la UPQ
SITIO = "https://www.upq.mx"
FALLBACK = ("No estoy seguro de haber entendido tu pregunta. Puedo ayudarte con admisión, oferta educativa, "
            "costos, becas, reinscripción, calendario, contacto, servicio social/estadías, titulación y "
            "servicios estudiantiles. ¿Podrías reformularla?")

ETIQUETAS = {
    "saludo": "Saludo", "despedida": "Despedida", "ubicacion": "Ubicación", "carreras": "Oferta educativa",
    "admision": "Admisión", "costos": "Costos", "becas": "Becas", "inscripcion": "Inscripciones",
    "calendario": "Calendario escolar", "contacto": "Contacto", "servicio_estadia": "Servicio social y estadías",
    "titulacion": "Titulación", "servicios_estudiantiles": "Servicios estudiantiles",
}
NAVEGACION = [  # (icono, texto del menú, pregunta que se envía al clasificador)
    ("🧭", "Admisiones", "¿Cómo puedo ingresar a la universidad?"),
    ("📘", "Oferta educativa", "¿Qué carreras ofrece la UPQ?"),
    ("📝", "Inscripciones", "¿Cómo me reinscribo?"),
    ("⭐", "Becas", "¿Qué becas están disponibles?"),
    ("🗂️", "Servicios escolares", "¿Qué servicios para estudiantes hay?"),
    ("🎓", "Titulación", "¿Cómo me titulo?"),
    ("✉️", "Contacto", "¿Cuál es el teléfono de la UPQ?"),
]
SUGERENCIAS = [
    ("¿Qué carreras ofrece la UPQ?", "Conoce la oferta educativa"),
    ("¿Cómo puedo ingresar a la universidad?", "Proceso de admisión"),
    ("¿Qué becas están disponibles?", "Apoyos para estudiantes"),
    ("¿Dónde consulto el calendario escolar?", "Fechas y periodos importantes"),
]

# ---------------------------------------------------------------- modelo
@st.cache_resource
def cargar():
    modelo = joblib.load("modelo/modelo.pkl")
    vec = joblib.load("modelo/vectorizador.pkl")
    resp = pd.read_csv("data/corpus_upq.csv").drop_duplicates("intencion").set_index("intencion")["respuesta"].to_dict()
    return modelo, vec, resp

modelo, vec, respuestas = cargar()

def responder(texto):
    probs = modelo.predict_proba(vec.transform([limpiar_texto(texto)]))[0]
    i = probs.argmax()
    intencion, conf = modelo.classes_[i], float(probs[i])
    if conf < UMBRAL:
        return FALLBACK, "fallback", conf
    return respuestas[intencion], intencion, conf

# ---------------------------------------------------------------- estado
st.set_page_config(page_title="UPQ Assistant", page_icon="🎓", layout="wide")
ss = st.session_state
ss.setdefault("convs", [{"titulo": "Nueva conversación", "msgs": []}])
ss.setdefault("actual", 0)
ss.setdefault("oscuro", False)

def nueva():
    if ss.convs[ss.actual]["msgs"]:
        ss.convs.insert(0, {"titulo": "Nueva conversación", "msgs": []})
    ss.actual = 0

def abrir(i):
    ss.actual = i

# ---------------------------------------------------------------- estilos
claro = dict(bg="#f7f8fc", card="#ffffff", txt="#0f172a", sub="#64748b", borde="#e2e8f0", input="#ffffff")
oscuro = dict(bg="#0b1220", card="#131c31", txt="#e5e7eb", sub="#94a3b8", borde="#24304a", input="#131c31")
C = oscuro if ss.oscuro else claro

CSS = Template("""
<style>
#MainMenu, footer {visibility:hidden;}
header[data-testid="stHeader"] {background:transparent;}
.stApp {background:$bg; color:$txt;}
.block-container {padding-top:1.2rem; max-width:980px;}

/* ---- barra lateral ---- */
[data-testid="stSidebar"] {background:linear-gradient(180deg,#0a2a7a 0%,#0b1f5e 55%,#3a1236 100%); min-width:270px;}
[data-testid="stSidebar"] * {color:#e8edff;}
[data-testid="stSidebar"] .stButton>button {background:transparent; border:none; justify-content:flex-start;
   text-align:left; width:100%; padding:.45rem .6rem; font-weight:500; border-radius:10px;}
[data-testid="stSidebar"] .stButton>button:hover {background:rgba(255,255,255,.10);}
[data-testid="stSidebar"] .stButton>button[kind="primary"],
[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"] {background:#c8102e; color:#fff; justify-content:center;
   font-weight:700; padding:.7rem; box-shadow:0 6px 16px rgba(200,16,46,.35);}
.logo {display:flex; align-items:center; gap:.7rem; margin-bottom:1rem;}
.logo .lg {width:46px; height:46px; border-radius:12px; background:#fff; display:flex; align-items:center;
   justify-content:center; font-size:26px; overflow:hidden;}
.logo .lg img {width:100%; height:100%; object-fit:contain;}
.logo b {font-size:1.25rem; letter-spacing:.08em; display:block; line-height:1;}
.logo small {color:#ff6b81 !important; letter-spacing:.2em; font-weight:700; font-size:.65rem;}
.sec {font-size:.68rem; letter-spacing:.14em; font-weight:700; color:#9fb0e8 !important; margin:1.1rem 0 .3rem .4rem;}

/* ---- barra superior ---- */
.top {display:flex; align-items:center; justify-content:space-between; padding-bottom:.8rem;
   border-bottom:1px solid $borde; margin-bottom:1rem;}
.top .bc {color:$sub; font-size:.9rem;} .top .bc b {color:$txt;}
.pill {display:inline-flex; align-items:center; gap:.4rem; background:#e8f8ef; color:#0f7a43; border:1px solid #bfe9d1;
   padding:.3rem .8rem; border-radius:999px; font-size:.78rem; font-weight:600;}
.pill i {width:8px; height:8px; background:#22c55e; border-radius:50%; display:inline-block;}
.top a.site {border:1px solid $borde; background:$card; color:$txt !important; text-decoration:none;
   padding:.3rem .8rem; border-radius:8px; font-size:.78rem; font-weight:600; margin-left:.6rem;}

/* ---- bienvenida ---- */
.hero {text-align:center; padding:2.5rem 0 1.5rem;}
.hero .bot {width:84px; height:84px; margin:0 auto 1rem; background:$card; border-radius:24px; font-size:42px;
   display:flex; align-items:center; justify-content:center; box-shadow:0 10px 30px rgba(15,23,42,.10);}
.hero .tag {color:#0a2a7a; font-size:.7rem; font-weight:800; letter-spacing:.15em;}
.hero h1 {font-size:2.6rem; font-weight:500; margin:.3rem 0; color:$txt;}
.hero h1 span {color:#c8102e;}
.hero p {color:$sub; max-width:420px; margin:0 auto;}

/* ---- tarjetas de sugerencia ---- */
[data-testid="stMain"] .stButton>button {background:$card; border:1px solid $borde; border-radius:14px; width:100%;
   min-height:76px; padding:.9rem 1.1rem; justify-content:flex-start; text-align:left; color:$txt;
   box-shadow:0 2px 8px rgba(15,23,42,.04); transition:.15s;}
[data-testid="stMain"] .stButton>button:hover {border-color:#c8102e; transform:translateY(-1px);}
[data-testid="stMain"] .stButton>button p {margin:0; color:$txt;}
[data-testid="stMain"] .stButton>button p strong {font-size:.95rem;}
[data-testid="stMain"] .stButton>button p:last-child:not(:first-child) {color:$sub; font-size:.78rem;}

/* ---- chat ---- */
[data-testid="stChatMessage"] {background:$card; border:1px solid $borde; border-radius:14px; padding:.9rem 1rem;}
[data-testid="stChatMessage"] p {color:$txt;}
[data-testid="stChatInput"] {border-radius:14px; background:$input; border:1px solid $borde;}
[data-testid="stChatInput"] textarea {color:$txt;}
.meta {color:$sub; font-size:.75rem; margin-top:.3rem;}
.nota {text-align:center; color:$sub; font-size:.72rem; margin-top:.3rem;}
</style>
""")
st.markdown(CSS.substitute(C), unsafe_allow_html=True)

# ---------------------------------------------------------------- barra lateral
with st.sidebar:
    if os.path.exists(LOGO):
        b64 = base64.b64encode(open(LOGO, "rb").read()).decode()
        icono = f'<img src="data:image/png;base64,{b64}">'
    else:
        icono = "🎓"
    st.markdown(f'<div class="logo"><div class="lg">{icono}</div><div><b>UPQ</b><small>ASSISTANT</small></div></div>',
                unsafe_allow_html=True)
    st.button("＋  Nueva conversación", type="primary", on_click=nueva, use_container_width=True)

    st.markdown('<div class="sec">INFORMACIÓN UPQ</div>', unsafe_allow_html=True)
    for icono_n, texto_n, pregunta_n in NAVEGACION:
        if st.button(f"{icono_n}  {texto_n}", key=f"nav_{texto_n}", use_container_width=True):
            ss.pending = pregunta_n

    st.markdown('<div class="sec">HISTORIAL RECIENTE</div>', unsafe_allow_html=True)
    for i, c in enumerate(ss.convs):
        if c["msgs"]:
            st.button(f"💬  {c['titulo']}", key=f"conv_{i}", on_click=abrir, args=(i,), use_container_width=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.toggle("🌙 Modo oscuro", key="oscuro")
    with st.expander("ℹ️ Acerca del asistente"):
        st.caption("Clasificador de intenciones local: TF-IDF + SVM lineal (scikit-learn). "
                   f"Si la confianza es menor a {UMBRAL:.0%}, responde con un mensaje de ayuda (fallback). "
                   "No usa APIs ni servicios en la nube.")

# ---------------------------------------------------------------- lógica del chat
conv = ss.convs[ss.actual]
prompt = st.chat_input("Escribe tu pregunta sobre la UPQ...")
pregunta = prompt or ss.pop("pending", None)

if pregunta:
    resp, intencion, conf = responder(pregunta)
    if not conv["msgs"]:
        conv["titulo"] = ETIQUETAS.get(intencion, "Pregunta sin reconocer")
    conv["msgs"].append({"rol": "user", "txt": pregunta})
    conv["msgs"].append({"rol": "assistant", "txt": resp,
                         "meta": f"Intención: {ETIQUETAS.get(intencion, 'sin reconocer')} · confianza {conf:.0%}"})

# ---------------------------------------------------------------- pantalla
st.markdown(
    f'<div class="top"><div class="bc">UPQ Assistant &nbsp;/&nbsp; <b>Asistente universitario</b></div>'
    f'<div><span class="pill"><i></i>Sistema local activo</span>'
    f'<a class="site" href="{SITIO}" target="_blank">Sitio oficial ↗</a></div></div>',
    unsafe_allow_html=True)

if not conv["msgs"]:
    st.markdown(
        '<div class="hero"><div class="bot">🤖</div><div class="tag">🎓 TU GUÍA UNIVERSITARIA</div>'
        '<h1>¡Hola! Soy <span>UPQ Assistant</span></h1>'
        '<p>Estoy aquí para ayudarte a encontrar información sobre la Universidad Politécnica de Querétaro.</p></div>',
        unsafe_allow_html=True)
    cols = st.columns(2)
    for k, (q, sub) in enumerate(SUGERENCIAS):
        with cols[k % 2]:
            if st.button(f"**{q}**\n\n{sub}", key=f"sug_{k}", use_container_width=True):
                st.session_state.pending = q
                st.rerun()
else:
    for m in conv["msgs"]:
        with st.chat_message(m["rol"], avatar="🧑‍🎓" if m["rol"] == "user" else "🤖"):
            st.write(m["txt"])
            if m.get("meta"):
                st.markdown(f'<div class="meta">{m["meta"]}</div>', unsafe_allow_html=True)

st.markdown('<div class="nota">ⓘ Las respuestas se basan en información institucional disponible.</div>',
            unsafe_allow_html=True)
