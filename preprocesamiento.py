import re
import unicodedata

def limpiar_texto(texto: str) -> str:
    """Minúsculas, sin acentos, sin signos de puntuación y sin espacios extra."""
    texto = str(texto).lower().strip()
    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    texto = re.sub(r"[^a-z0-9ñ\s]", " ", texto)
    return re.sub(r"\s+", " ", texto).strip()
