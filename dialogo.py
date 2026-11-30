"""Gestor de diálogo: memoria de la conversación y redacción de las respuestas (reglas locales, sin APIs)."""
import random
import re
from datetime import datetime

from preprocesamiento import limpiar_texto

# intención -> (etiqueta corta, pregunta que se envía al tocar la sugerencia)
TEMAS = {
    "carreras": ("Carreras", "¿Qué carreras ofrece la UPQ?"),
    "admision": ("Admisión", "¿Cómo puedo ingresar a la universidad?"),
    "costos": ("Costos", "¿Cuánto cuesta la reinscripción?"),
    "becas": ("Becas", "¿Qué becas están disponibles?"),
    "inscripcion": ("Reinscripción", "¿Cómo me reinscribo?"),
    "calendario": ("Calendario", "¿Dónde consulto el calendario escolar?"),
    "contacto": ("Contacto", "¿Cuál es el teléfono de la UPQ?"),
    "ubicacion": ("Ubicación", "¿Dónde queda la UPQ?"),
    "servicio_estadia": ("Estadías", "¿Cómo hago mi estadía?"),
    "titulacion": ("Titulación", "¿Cómo me titulo?"),
    "servicios_estudiantiles": ("Servicios", "¿Qué servicios para estudiantes hay?"),
    "deporte_cultura": ("Deporte y cultura", "¿Qué talleres deportivos y culturales hay?"),
    "idiomas": ("Idiomas", "¿Hay clases de inglés?"),
    "posgrado": ("Posgrado", "¿Qué maestrías ofrece la UPQ?"),
    "institucion": ("La universidad", "¿Cuál es la historia de la UPQ?"),
    "transparencia": ("Transparencia", "¿Dónde está la sección de transparencia?"),
    "estacionamiento": ("Estacionamiento", "¿Hay estacionamiento en la UPQ?"),
    "rectoria": ("Rectoría", "¿Quién es el rector?"),
    "modalidades": ("Modalidades", "¿Qué es la modalidad mixta?"),
    "duracion_carreras": ("Duración", "¿Cuánto dura la carrera?"),
}

CARRERAS = {
    "carrera_im": "Ingeniería Mecatrónica",
    "carrera_itiid": "Ingeniería en Tecnologías de la Información e Innovación Digital",
    "carrera_ita": "Ingeniería en Tecnología Automotriz",
    "carrera_ima": "Ingeniería en Manufactura Avanzada",
    "carrera_idia": "Ingeniería en Datos e Inteligencia Artificial",
    "carrera_la": "Licenciatura en Administración",
    "carrera_lcia": "Licenciatura en Comercio Internacional y Aduanas",
}

# temas que se sugieren después de cada respuesta
RELACIONADOS = {
    "saludo": ["carreras", "admision", "becas"],
    "fallback": ["carreras", "admision", "becas"],
    "carreras": ["admision", "costos", "modalidades"],
    "carrera": ["duracion_carreras", "admision", "costos"],
    "admision": ["costos", "becas", "carreras"],
    "costos": ["becas", "inscripcion", "admision"],
    "becas": ["costos", "inscripcion", "calendario"],
    "inscripcion": ["calendario", "becas", "contacto"],
    "calendario": ["inscripcion", "contacto"],
    "contacto": ["ubicacion", "servicios_estudiantiles"],
    "ubicacion": ["estacionamiento", "contacto"],
    "servicio_estadia": ["titulacion", "contacto"],
    "titulacion": ["servicio_estadia", "costos"],
    "servicios_estudiantiles": ["deporte_cultura", "idiomas", "becas"],
    "deporte_cultura": ["idiomas", "servicios_estudiantiles"],
    "idiomas": ["deporte_cultura", "servicios_estudiantiles"],
    "posgrado": ["admision", "costos"],
    "institucion": ["rectoria", "transparencia", "ubicacion"],
    "rectoria": ["institucion", "contacto"],
    "transparencia": ["institucion", "contacto"],
    "estacionamiento": ["ubicacion", "servicios_estudiantiles"],
    "modalidades": ["carreras", "duracion_carreras"],
    "duracion_carreras": ["carreras", "costos"],
}

# palabra que se antepone a una frase corta para interpretarla dentro del tema anterior ("¿y la de excelencia?")
CLAVE = {
    "carreras": "carreras", "admision": "admision", "costos": "cuanto cuesta", "becas": "becas",
    "inscripcion": "reinscripcion", "calendario": "calendario escolar", "contacto": "contacto",
    "ubicacion": "ubicacion", "servicio_estadia": "estadia", "titulacion": "titulacion",
    "servicios_estudiantiles": "servicios estudiantiles", "deporte_cultura": "talleres", "idiomas": "ingles",
    "posgrado": "maestria", "institucion": "universidad", "transparencia": "transparencia",
}

PUENTES = {
    "carreras": "esto es lo que ofrece la UPQ:", "admision": "así funciona la admisión:",
    "costos": "esto es lo que sé sobre los costos:", "becas": "te cuento sobre las becas:",
    "inscripcion": "así es la reinscripción:", "calendario": "sobre el calendario escolar:",
    "contacto": "estos son los datos de contacto:", "ubicacion": "sobre la ubicación:",
    "servicio_estadia": "sobre estancias, estadías y servicio social:", "titulacion": "sobre la titulación:",
    "servicios_estudiantiles": "sobre los servicios para estudiantes:", "deporte_cultura": "sobre deporte y cultura:",
    "idiomas": "sobre los idiomas:", "posgrado": "sobre el posgrado:", "institucion": "sobre la universidad:",
    "transparencia": "sobre transparencia:", "estacionamiento": "sobre el estacionamiento:",
    "rectoria": "sobre la rectoría:", "modalidades": "sobre las modalidades de estudio:",
    "duracion_carreras": "sobre la duración de las carreras:",
}
CON_CARRERA = {"costos", "admision", "becas", "duracion_carreras", "modalidades", "inscripcion"}

APERTURAS = ["Claro{c}.", "Con gusto{c}.", "Por supuesto{c}.", "Te cuento{c}.", "Buena pregunta{c}."]
CIERRES = ["¿Te ayudo con algo más?", "Si necesitas más detalle, dime.", "¿Quedó claro o quieres que profundice?"]
ACUSES = ["Perfecto. ¿Hay algo más en lo que pueda ayudarte?", "Muy bien. Si tienes otra duda, aquí estoy.",
          "Entendido. ¿Quieres saber algo más?"]
DESPEDIDAS = ["¡Con gusto{c}! Si surge otra duda sobre la UPQ, aquí estaré.", "¡Hasta pronto{c}! Que tengas un excelente día.",
              "¡Gracias a ti{c}! Aquí estaré para lo que necesites."]

FRASES_ACUSE = {"ok", "okey", "okay", "vale", "entendido", "ya veo", "perfecto", "listo", "muy bien", "bien", "claro",
                "sale", "va", "de acuerdo", "genial", "excelente", "enterado", "ya entendi"}
FRASES_REPETIR = {"repite", "repiteme", "repitelo", "puedes repetir", "puedes repetirlo", "no entendi", "no te entendi",
                  "no entiendo", "otra vez", "repite por favor", "me lo repites", "me lo puedes repetir"}
FRASES_MAS = {"mas informacion", "dame mas informacion", "mas detalles", "dame mas detalles", "cuentame mas",
              "y que mas", "algo mas", "que mas", "mas info", "dime mas"}
NO_NOMBRES = {"de", "la", "el", "un", "una", "muy", "bien", "mal", "nuevo", "aspirante", "alumno", "estudiante"}
RE_NOMBRE = re.compile(r"\b(?:me llamo|mi nombre es|puedes llamarme|llamame)\s+([A-Za-zÁÉÍÓÚáéíóúÑñ]{2,20})", re.I)


def memoria_nueva(nombre=None):
    """Memoria de una conversación: nombre, último tema, carrera mencionada, temas vistos y última respuesta."""
    return {"nombre": nombre, "ultimo": None, "carrera": None, "temas": [], "ultima_respuesta": None,
            "ultima_apertura": None, "turnos": 0}


def _coma(mem):
    return f", {mem['nombre']}" if mem.get("nombre") else ""


def _sugerencias(claves, mem, max_n=3):
    """Chips (etiqueta, pregunta); primero los temas que aún no se han tratado."""
    nuevas = [k for k in claves if k in TEMAS and k not in mem["temas"]]
    resto = [k for k in claves if k in TEMAS and k in mem["temas"]]
    return [TEMAS[k] for k in (nuevas + resto)[:max_n]]


def _relacionados(intencion):
    return RELACIONADOS.get("carrera" if intencion.startswith("carrera_") else intencion, [])


def _saludo_hora():
    h = datetime.now().hour
    return "¡Buenos días" if h < 12 else "¡Buenas tardes" if h < 19 else "¡Buenas noches"


def regla(texto, mem):
    """Casos que se resuelven con reglas antes de clasificar: nombre, repetir, acuses y 'más información'.
    Devuelve (texto, intención, confianza, sugerencias) o None si el mensaje debe clasificarse."""
    limpio = limpiar_texto(texto, corregir=False)
    m = RE_NOMBRE.search(texto)
    if m and m.group(1).lower() not in NO_NOMBRES:
        mem["nombre"] = m.group(1).capitalize()
        resto = limpiar_texto(RE_NOMBRE.sub("", texto), corregir=False)
        if len(resto.split()) <= 1:
            mem["turnos"] += 1
            return (f"Mucho gusto, {mem['nombre']}. ¿En qué puedo ayudarte hoy?", "ack", None,
                    _sugerencias(RELACIONADOS["saludo"], mem))
    if limpio in FRASES_REPETIR:
        if mem["ultima_respuesta"]:
            return ("Claro, te lo repito:\n" + mem["ultima_respuesta"], mem["ultimo"], None,
                    _sugerencias(_relacionados(mem["ultimo"]), mem))
        return ("Todavía no te he dicho nada que repetir. ¿Qué te gustaría saber?", "ack", None,
                _sugerencias(RELACIONADOS["saludo"], mem))
    if limpio in FRASES_MAS and mem["ultimo"]:
        tema = TEMAS.get(mem["ultimo"], ("este tema",))[0].lower() if mem["ultimo"] in TEMAS else "este tema"
        return (f"Para profundizar en {tema}, lo mejor es revisar la sección correspondiente en https://www.upq.mx. "
                "También puedo ayudarte con otros temas relacionados.", "ack", None,
                _sugerencias(_relacionados(mem["ultimo"]), mem))
    if limpio in FRASES_ACUSE:
        return (random.choice(ACUSES), "ack", None, _sugerencias(_relacionados(mem["ultimo"] or "saludo"), mem))
    return None


def con_contexto(texto, mem):
    """Si el mensaje es corto y hay un tema previo, devuelve el texto con ese tema para volver a clasificarlo."""
    clave = CLAVE.get(mem.get("ultimo") or "")
    if clave and 0 < len(texto.split()) <= 6:
        return f"{clave} {texto}"
    return None


def componer(intencion, cuerpo, conf, mem, probs=None, clases=None):
    """Arma la respuesta final (apertura + contenido + cierre), actualiza la memoria y propone sugerencias.
    Devuelve (texto, intención, confianza, sugerencias)."""
    c = _coma(mem)
    sugs = []
    if intencion == "saludo":
        if mem["turnos"] == 0:
            texto = (f"{_saludo_hora()}{c}! Soy el asistente virtual de la UPQ y puedo ayudarte con admisión, carreras, "
                     "becas, costos, reinscripción, titulación y más. ¿Qué te gustaría saber?")
        else:
            texto = random.choice([f"¡Hola de nuevo{c}! ¿En qué más puedo ayudarte?", f"¡Hola{c}! Dime, ¿qué necesitas?"])
        sugs = _sugerencias(RELACIONADOS["saludo"], mem)
    elif intencion == "despedida":
        texto = random.choice(DESPEDIDAS).format(c=c)
    elif intencion == "fallback":
        candidatas = []
        if probs is not None and clases is not None:
            orden = sorted(range(len(clases)), key=lambda i: -probs[i])
            candidatas = [clases[i] for i in orden if clases[i] in TEMAS and probs[i] >= 0.12][:3]
        intro = random.choice([f"No estoy seguro de haberte entendido{c}.", f"Mmm, no logré entender bien tu pregunta{c}."])
        pista = " ¿Quizá quisiste preguntar por alguno de estos temas?" if candidatas else ""
        texto = f"{intro}{pista}\n{cuerpo}"
        sugs = _sugerencias(candidatas or RELACIONADOS["fallback"], mem)
    else:
        repite = mem["ultimo"] == intencion
        if repite:
            apertura = random.choice(["Como te comentaba,", "Te lo resumo de nuevo:", "Retomando lo anterior,"])
        else:
            plantilla = random.choice([a for a in APERTURAS if a != mem["ultima_apertura"]])
            mem["ultima_apertura"] = plantilla          # evita repetir la misma apertura dos veces seguidas
            apertura = plantilla.format(c=c)
        puente = PUENTES.get("carreras" if intencion.startswith("carrera_") else intencion, "")
        if intencion.startswith("carrera_"):
            puente = "esto es lo que sé sobre este programa:"
        elif mem["carrera"] and intencion in CON_CARRERA:
            puente = f"pensando en {mem['carrera']}, {puente}"
        if apertura.endswith("."):
            puente = puente[:1].upper() + puente[1:]
        linea = f"{apertura} {puente}".strip()
        cierre = random.choice(CIERRES) if random.random() < 0.7 else ""
        texto = "\n".join(p for p in (linea, cuerpo, cierre) if p)
        mem["ultimo"] = intencion
        mem["ultima_respuesta"] = cuerpo
        if intencion in CARRERAS:
            mem["carrera"] = CARRERAS[intencion]
        tema = "carreras" if intencion.startswith("carrera_") else intencion
        if tema not in mem["temas"]:
            mem["temas"].append(tema)
        sugs = _sugerencias(_relacionados(intencion), mem)
    mem["turnos"] += 1
    return texto, intencion, conf, sugs
