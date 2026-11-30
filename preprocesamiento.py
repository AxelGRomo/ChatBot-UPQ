"""Limpieza y normalización de texto (se usa igual al entrenar y al responder)."""
import re
import unicodedata

# Abreviaturas y escritura "de chat" frecuentes. El TF-IDF por caracteres cubre el resto de errores.
ABREVIATURAS = {
    "q": "que", "k": "que", "ke": "que", "dnd": "donde", "dnde": "donde", "dde": "donde",
    "qeda": "queda", "keda": "queda", "komo": "como", "kmo": "como", "yego": "llego", "yegar": "llegar",
    "ala": "a la", "uni": "universidad", "univ": "universidad", "karrera": "carrera", "karreras": "carreras",
    "ay": "hay", "xq": "porque", "pq": "porque", "pk": "porque", "porq": "porque", "x": "por", "xa": "para",
    "pa": "para", "porfa": "por favor", "pf": "por favor", "xfa": "por favor", "tmb": "tambien", "tb": "tambien",
    "info": "informacion", "inf": "informacion", "kiero": "quiero", "kiere": "quiere", "nesecito": "necesito",
    "nececito": "necesito", "tng": "tengo", "tngo": "tengo", "hrs": "horas", "hr": "hora", "cuatri": "cuatrimestre",
    "cuatris": "cuatrimestres", "ing": "ingenieria", "lic": "licenciatura", "ubi": "ubicacion", "tel": "telefono",
    "whats": "whatsapp", "wapp": "whatsapp", "grax": "gracias", "ola": "hola",
}
LEET = str.maketrans({"0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "7": "t"})


def limpiar_texto(texto: str) -> str:
    """Minúsculas, sin acentos ni puntuación, con abreviaturas expandidas y letras repetidas colapsadas."""
    texto = str(texto).lower().strip()
    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    texto = re.sub(r"[^a-z0-9\s]", " ", texto)
    palabras = []
    for p in texto.split():
        if re.search(r"[a-z]", p) and re.search(r"\d", p):      # "q3da" -> "qeda"
            p = p.translate(LEET)
        p = re.sub(r"(.)\1{2,}", r"\1", p)                       # "holaaa" -> "hola"
        palabras.append(ABREVIATURAS.get(p, p))
    return re.sub(r"\s+", " ", " ".join(palabras)).strip()
