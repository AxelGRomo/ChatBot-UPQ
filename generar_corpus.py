"""Genera data/corpus_upq.csv (columnas: texto, intencion, respuesta).

IMPORTANTE: las RESPUESTAS son plantillas. Antes de entregar, reemplaza cada
texto marcado con [VERIFICAR] por la informacion oficial de https://www.upq.mx
(y agrega la fuente en la columna 'fuente' si quieres sumar puntos de rubrica).
"""
import csv

CORPUS = {
"saludo": [
 "hola","buenos dias","buenas tardes","buenas noches","que tal","hey","holi","buen dia",
 "hola buenas","hola como estas","saludos","hola necesito ayuda","hola quiero informacion",
 "buenas, me pueden ayudar","hola chatbot","hola asistente de la upq","que onda","hola, alguien me atiende",
 "hello","hola buen dia","muy buenas","hola de nuevo","buenas tardes tengo una duda",
],
"despedida": [
 "adios","hasta luego","gracias, hasta pronto","bye","nos vemos","eso es todo, gracias","chao",
 "muchas gracias por la ayuda","ya no necesito mas, gracias","hasta la proxima","me despido","gracias y buen dia",
 "listo, gracias","era todo lo que queria saber","que tengas buen dia","cuidate, adios","gracias por tu tiempo",
 "ok gracias, adios","perfecto, muchas gracias","terminamos por hoy","me voy, gracias","hasta mañana","ya quedo todo claro, gracias",
],
"ubicacion": [
 "donde esta la upq","cual es la direccion de la universidad","como llego a la universidad politecnica de queretaro",
 "donde queda la upq","ubicacion de la universidad","en que municipio esta la upq","direccion de la politecnica",
 "como llegar a la upq en transporte publico","hay ruta de camion a la upq","donde se encuentra el campus",
 "me pasas la direccion de la escuela","en que parte de queretaro esta la upq","dame la ubicacion de la universidad",
 "cual es la direccion exacta de la upq","la upq esta en el marques","como llego desde el centro de queretaro",
 "donde estan ubicados","mapa de la universidad","necesito la direccion para ir a la upq","que camiones pasan por la upq",
 "esta lejos la politecnica del centro","a donde tengo que ir para llegar a la universidad","punto de ubicacion de la upq",
],
"carreras": [
 "que carreras ofrece la upq","cuales son las ingenierias disponibles","oferta educativa de la universidad",
 "que puedo estudiar en la politecnica","lista de licenciaturas","hay ingenieria en software","tienen mecatronica",
 "que programas educativos tienen","carreras que imparten","cuales son las carreras de la upq","tienen carrera de negocios internacionales",
 "hay ingenieria automotriz","que ingenierias hay","que licenciaturas tienen","quiero saber las carreras disponibles",
 "tienen ingenieria en datos","existe ingenieria en sistemas","cuantas carreras tiene la universidad","que opciones de estudio hay",
 "me interesa estudiar una ingenieria, cuales hay","hay posgrados o maestrias","programas academicos de la upq","que carreras tecnologicas hay",
],
"admision": [
 "como puedo inscribirme a la upq","requisitos de admision","como ingreso a la universidad","cuando es el examen de admision",
 "proceso de admision","que documentos necesito para entrar","como me registro como aspirante","convocatoria de nuevo ingreso",
 "hay curso propedeutico","como aplico para estudiar en la upq","pasos para ser aspirante","fechas de admision",
 "que necesito para ingresar a la politecnica","cuando abren las inscripciones de nuevo ingreso","como presento el examen de ingreso",
 "tengo que hacer examen para entrar","requisitos para nuevo ingreso","quiero entrar a la upq, que hago","en que fecha es la convocatoria",
 "cuanto cuesta la ficha de admision","como obtengo mi ficha","donde me registro para el examen","que promedio piden para entrar",
],
"costos": [
 "cuanto cuesta la colegiatura","costo de inscripcion","cuanto se paga por cuatrimestre","precio de la universidad",
 "cuanto cuesta estudiar en la upq","costos de reinscripcion","hay que pagar cada cuatrimestre","cual es la cuota de inscripcion",
 "cuanto pagan los alumnos","la upq es gratuita","cuanto es la mensualidad","costos escolares","aranceles de la universidad",
 "cual es el costo de la carrera","cuanto debo pagar al inicio","cuanto cuesta el cuatrimestre en la politecnica","donde puedo pagar mi cuota",
 "como pago mi inscripcion","formas de pago de la colegiatura","hay pagos extra ademas de la inscripcion","cuanto cuesta el seguro estudiantil",
 "es cara la upq","me dices los precios","cuanto sale estudiar ahi",
],
"becas": [
 "hay becas disponibles","como solicito una beca","tipos de becas en la upq","requisitos para beca","apoyo economico para estudiantes",
 "beca de excelencia academica","cuando es la convocatoria de becas","existen becas para alumnos","como obtengo una beca",
 "puedo tener beca si tengo buen promedio","becas del gobierno para universitarios","beca de transporte","apoyos para estudiar",
 "donde tramito mi beca","necesito una beca, que hago","beca benito juarez en la upq","que becas hay para nuevo ingreso",
 "documentos para solicitar beca","beca de manutencion","hay descuentos en colegiatura","a quien le dan beca","fecha limite para pedir beca","como renuevo mi beca",
],
"inscripcion": [
 "como me reinscribo","cuando es la reinscripcion","pasos para reinscribirme","fechas de reinscripcion","como doy de alta mis materias",
 "como cargo materias","donde me reinscribo","necesito reinscribirme al siguiente cuatrimestre","que requisitos hay para reinscripcion",
 "como hago mi carga academica","cuando abren la reinscripcion","puedo reinscribirme con materias reprobadas","como doy de baja una materia",
 "baja temporal en la upq","como hago mi baja","cambio de carrera, como se hace","como consulto mi horario de clases",
 "donde veo mis calificaciones","como entro al sii","no puedo reinscribirme, que hago","tramite de reinscripcion en linea","como recupero mi contraseña del sii","donde reviso mi kardex",
],
"calendario": [
 "cual es el calendario escolar","cuando inicia el cuatrimestre","fecha de inicio de clases","cuando terminan las clases",
 "dias festivos de la upq","cuando son las vacaciones","calendario academico","cuando son los examenes finales",
 "cuando empieza el siguiente cuatrimestre","fechas importantes del ciclo escolar","hay clases el 2 de noviembre","cuando son las vacaciones de invierno",
 "periodo vacacional","cuando es el fin de cuatrimestre","dias sin clases","fecha de examenes parciales","calendario de actividades",
 "cuando cierran las calificaciones","cuando hay suspension de labores","cuando regresan las clases","en que fecha empiezan las clases","cuando es el periodo de evaluaciones","semana de examenes",
],
"contacto": [
 "telefono de la upq","cual es el correo de la universidad","como me comunico con la upq","numero de contacto","horario de atencion",
 "a que hora abre la universidad","redes sociales de la upq","pagina web oficial","donde puedo hablar con servicios escolares",
 "correo de control escolar","telefono de servicios escolares","a que hora cierran las oficinas","quiero contactar a la universidad",
 "como hablo con un asesor","facebook de la upq","tienen whatsapp","horarios de oficinas administrativas","email de informes",
 "con quien me comunico para informes","sitio web de la politecnica","cual es el telefono para informes","atienden los sabados","puedo llamar a la upq",
],
"servicio_estadia": [
 "como hago el servicio social","que es la estadia","requisitos para servicio social","cuando hago mis estadias",
 "como realizo mis practicas profesionales","cuantas horas de servicio social son","donde hago mi servicio social","empresas para estadia",
 "como busco empresa para mi estadia","que es la estancia profesional","tramite de servicio social","cuando puedo iniciar mi servicio social",
 "practicas en empresas de la upq","vinculacion con empresas","bolsa de trabajo","hay convenios con empresas","como consigo trabajo al egresar",
 "residencias profesionales","documentos para la estadia","en que cuatrimestre es la estadia","como liberar mi servicio social","puedo hacer estadia en el extranjero","necesito carta de presentacion para practicas",
],
"titulacion": [
 "como me titulo","opciones de titulacion","requisitos para titularme","cuanto tarda el proceso de titulacion","como obtengo mi cedula",
 "tramite de titulo profesional","donde recojo mi titulo","que documentos necesito para titularme","cuando me entregan mi titulo",
 "como saco mi constancia de estudios","constancia de terminacion de estudios","hay examen de titulacion","tesis o estadia para titularme",
 "como solicito mi certificado","cuanto cuesta titularse","egresados, como me titulo","tramite de certificado de estudios","pasos para obtener el titulo",
 "ya termine la carrera, que sigue","como solicito mi constancia","carta de pasante","cuando puedo iniciar mi titulacion","requisitos de egreso",
],
"servicios_estudiantiles": [
 "tienen biblioteca","horario de la biblioteca","hay deportes en la upq","actividades culturales","tienen cafeteria","hay laboratorios",
 "puedo llevar mi laptop a la biblioteca","hay clubes estudiantiles","tienen gimnasio","hay servicio medico","tutorias para alumnos",
 "hay apoyo psicologico","clases de ingles en la universidad","hay wifi en el campus","talleres extracurriculares","hay estacionamiento",
 "equipos deportivos de la upq","hay transporte para alumnos","servicios para estudiantes","puedo prestar libros","hay cursos de idiomas","tienen seguro para estudiantes","actividades extraescolares",
],
}

RESPUESTAS = {
"saludo": "¡Hola! Soy el asistente virtual de la Universidad Politécnica de Querétaro. Puedo ayudarte con ubicación, carreras, admisión, costos, becas, reinscripción, calendario, contacto, servicio social/estadías, titulación y servicios estudiantiles. ¿Qué necesitas?",
"despedida": "¡Gracias por escribir! Si tienes otra duda sobre la UPQ, aquí estaré. ¡Que tengas un excelente día!",
"ubicacion": "[VERIFICAR] La UPQ se ubica en el municipio de El Marqués, Querétaro. Dirección oficial y mapa: https://www.upq.mx (sección Contacto).",
"carreras": "[VERIFICAR] La UPQ ofrece licenciaturas e ingenierías (por ejemplo Mecatrónica, Tecnología Automotriz, Negocios Internacionales, entre otras). Consulta la oferta vigente en https://www.upq.mx (sección Oferta educativa).",
"admision": "[VERIFICAR] El proceso de nuevo ingreso incluye registro de aspirante, pago de ficha, examen de admisión y entrega de documentos. Fechas y requisitos vigentes en la convocatoria oficial: https://www.upq.mx",
"costos": "[VERIFICAR] Los costos de inscripción y cuota cuatrimestral los publica la universidad cada periodo. Consulta el tabulador vigente en https://www.upq.mx o en Servicios Escolares.",
"becas": "[VERIFICAR] La UPQ difunde convocatorias de becas (institucionales y gubernamentales) cada periodo. Revisa requisitos, fechas y formatos con el área correspondiente en https://www.upq.mx",
"inscripcion": "[VERIFICAR] La reinscripción y la carga de materias se realizan en el Sistema de Información Integral (SII) durante las fechas del calendario escolar. Para bajas, cambios o problemas de acceso acude a Servicios Escolares.",
"calendario": "[VERIFICAR] El calendario escolar oficial (inicio/fin de cuatrimestre, evaluaciones, vacaciones y días inhábiles) está publicado en https://www.upq.mx",
"contacto": "[VERIFICAR] Teléfonos, correos, horarios de atención y redes oficiales de la UPQ están en https://www.upq.mx (sección Contacto).",
"servicio_estadia": "[VERIFICAR] El servicio social y la estadía profesional se gestionan mediante el área de Vinculación. Requisitos, horas, convenios y formatos vigentes en https://www.upq.mx",
"titulacion": "[VERIFICAR] Las opciones de titulación y trámites (certificado, constancia, título y cédula) se tramitan en Servicios Escolares. Requisitos y costos vigentes en https://www.upq.mx",
"servicios_estudiantiles": "[VERIFICAR] La UPQ cuenta con servicios como biblioteca, laboratorios, tutorías, actividades deportivas y culturales, entre otros. Horarios y condiciones en https://www.upq.mx",
}

if __name__ == "__main__":
    filas = []
    for intent, frases in CORPUS.items():
        frases = list(dict.fromkeys(frases))  # quita duplicados exactos
        assert len(frases) >= 20, (intent, len(frases))
        for f in frases:
            filas.append((f, intent, RESPUESTAS[intent]))
    with open("data/corpus_upq.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["texto", "intencion", "respuesta"])
        w.writerows(filas)
    print(len(filas), "filas;", len(CORPUS), "intenciones")
