"""Limpieza y normalización de texto (se usa igual al entrenar y al responder)."""
import difflib
import json
import os
import re
import unicodedata

# Abreviaturas y escritura "de chat" frecuentes. El TF-IDF por caracteres cubre el resto de errores.
ABREVIATURAS = {
    "q": "que", "k": "que", "ke": "que", "dnd": "donde", "dnde": "donde", "dde": "donde",
    "kien": "quien", "quen": "quien",
    "qeda": "queda", "keda": "queda", "komo": "como", "kmo": "como", "yego": "llego", "yegar": "llegar",
    "ala": "a la", "uni": "universidad", "univ": "universidad", "karrera": "carrera", "karreras": "carreras",
    "ay": "hay", "xq": "porque", "pq": "porque", "pk": "porque", "porq": "porque", "x": "por", "xa": "para",
    "pa": "para", "porfa": "por favor", "pf": "por favor", "xfa": "por favor", "tmb": "tambien", "tb": "tambien",
    "info": "informacion", "inf": "informacion", "kiero": "quiero", "kiere": "quiere", "nesecito": "necesito",
    "nececito": "necesito", "tng": "tengo", "tngo": "tengo", "hrs": "horas", "hr": "hora", "cuatri": "cuatrimestre",
    "cuatris": "cuatrimestres", "ing": "ingenieria", "lic": "licenciatura", "ubi": "ubicacion", "tel": "telefono",
    "whats": "whatsapp", "wapp": "whatsapp", "grax": "gracias", "ola": "hola",
    "lcia": "licenciatura comercio internacional aduanas",
    "idia": "ingenieria datos inteligencia artificial",
    "itiid": "ingenieria tecnologias informacion innovacion digital",
    "ita": "ingenieria tecnologia automotriz",
    "ima": "ingenieria manufactura avanzada",
    "im": "ingenieria mecatronica",
    "uqp": "upq", "pqu": "upq", "upq": "universidad politécnica de querétaro",
}
LEET = str.maketrans({"0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "7": "t"})

# Vocabulario del corpus (lo escribe generar_corpus.py). Sirve para corregir errores de escritura.
RUTA_VOCAB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "modelo", "vocabulario.json")
try:
    with open(RUTA_VOCAB, encoding="utf-8") as _f:
        VOCAB = json.load(_f)                      # {palabra: frecuencia}
except Exception:
    VOCAB = {}


def _esqueleto(p):
    return re.sub(r"[aeiou]", "", p)


_ESQ = {}                                           # "bcs" -> "becas" (palabra más frecuente con ese esqueleto)
for _p, _n in VOCAB.items():
    _e = _esqueleto(_p)
    if len(_e) >= 3 and (_e not in _ESQ or VOCAB[_ESQ[_e]] < _n):
        _ESQ[_e] = _p


def _corregir(p):
    """Corrige una palabra desconocida: sin vocales ("bcas"), con letras cambiadas o faltantes ("colegiatra")."""
    if not VOCAB or p in VOCAB or len(p) < 4 or not p.isalpha():
        return p
    e = _esqueleto(p)
    if e in _ESQ and abs(len(p) - len(_ESQ[e])) <= 2:
        return _ESQ[e]
    cand = [c for c in difflib.get_close_matches(p, VOCAB, n=3, cutoff=0.82) if c[0] == p[0]]
    return max(cand, key=VOCAB.get) if cand else p

def limpiar_texto(texto: str, corregir: bool = True) -> str:
    """Minúsculas, sin acentos ni puntuación, abreviaturas expandidas, letras repetidas colapsadas y ortografía corregida."""
    texto = str(texto).lower().strip()
    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    texto = re.sub(r"[^a-z0-9\s]", " ", texto)
    palabras = []
    for p in texto.split():
        if re.search(r"[a-z]", p) and re.search(r"\d", p):      # "q3da" -> "qeda"
            p = p.translate(LEET)
        p = re.sub(r"(.)\1{2,}", r"\1", p)                       # "holaaa" -> "hola"
        if p in ABREVIATURAS:
            palabras.append(ABREVIATURAS[p])
        else:
            palabras.append(_corregir(p) if corregir else p)
    return re.sub(r"\s+", " ", " ".join(palabras)).strip()