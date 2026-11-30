"""Genera data/corpus_upq.csv (columnas: texto, intencion, respuesta).

Las respuestas se basan en informacion publica (sitio oficial, comunicados y directorios). Revisa
PENDIENTES.md: algunos datos (costos, fechas, telefonos) deben confirmarse en https://www.upq.mx
antes de entregar. La intencion 'fuera_de_tema' entrena al modelo a rechazar preguntas ajenas a la UPQ.
"""
import csv
import re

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


# ---------------------------------------------------------------- variantes adicionales (más cobertura y lenguaje coloquial)
EXTRA = {
"saludo": ["hola, buen dia, necesito informacion","buenas tardes, una pregunta","hola amigo","hola bot","que tal, buenos dias","hey, hola",
 "hola me ayudas","buenas, tengo una duda","saludos cordiales","hola, quisiera preguntar algo","ola","holaa","buenos dias, una consulta","buenas noches, me pueden apoyar"],
"despedida": ["gracias, es todo","ok muchas gracias bye","bye bye","gracias por la informacion","hasta pronto","nos vemos luego","adios, gracias","ya me voy",
 "gracias, estuvo muy util","muchas gracias, excelente dia","con eso es suficiente gracias","me despido, saludos","gracias por todo","hasta luego, gracias por tu ayuda"],
"ubicacion": ["donde esta ubicada la upq","como llegar a la universidad politecnica","direccion de la upq por favor","en que calle esta la universidad",
 "como llego en carro a la upq","que ruta me lleva a la upq","donde esta la politecnica de queretaro","donde me queda la universidad","ubicacion exacta de la upq",
 "en que carretera esta la upq","me pueden dar la ubicacion de la escuela","como llego a la upq desde el centro","en que zona de queretaro queda la upq",
 "la upq esta en el marques?","quiero ir a la universidad pero no se donde queda"],
"carreras": ["que carreras tiene la upq","hay ingenieria en inteligencia artificial","tienen carrera de datos e inteligencia artificial","existe comercio internacional y aduanas",
 "hay licenciatura en administracion","tienen ingenieria en manufactura avanzada","hay ingenieria en tecnologias de la informacion","cuales licenciaturas ofrecen",
 "que ingenierias imparten","que puedo estudiar en la upq","todas las carreras que hay","carreras disponibles en la upq","cuantos programas educativos ofrecen",
 "hay carreras relacionadas con programacion","ofrecen ingenieria automotriz","cuales son los programas de estudio","hay carrera de mecatronica?","cuanto dura la carrera",
 "que ingenierias hay en la politecnica","que carreras tienen para estudiar"],
"admision": ["como puedo entrar a la upq","cuando abre la convocatoria de admision","que examenes tengo que presentar para ingresar","en que consiste el curso introductorio",
 "como me registro en el proceso de admision","cuando salen los resultados de admision","quiero ser aspirante de la upq","documentos para el proceso de admision",
 "como saber si quede en la upq","donde veo los resultados del examen de admision","examen de habilidades del pensamiento","que temas viene en el examen de conocimientos",
 "puedo entrar a la upq con bachillerato en curso","cuando es el proceso de admision","como obtener la ficha para el examen","requisitos para ser alumno de nuevo ingreso",
 "hay segunda etapa de admision","necesito ayuda con mi registro de aspirante","que se necesita para aplicar a la upq"],
"costos": ["cuanto cuesta la ficha","precio de la ficha de admision","cuanto cuesta inscribirse","cuanto hay que pagar por cuatrimestre","cuanto cuesta un cuatrimestre",
 "costo total de la carrera","tienen cuotas por cuatrimestre","cuanto cobran de inscripcion","cual es el precio de la colegiatura","costos de la universidad politecnica",
 "es de paga la upq","cuanto me va a salir la carrera","cuanto dinero necesito para inscribirme","hay cuota de reinscripcion","cuanto se paga de colegiatura"],
"becas": ["que becas ofrece la upq","como aplicar a una beca","hay beca de excelencia","requisitos para solicitar beca","quiero pedir una beca","becas para estudiantes de la upq",
 "hay apoyos economicos","cuando salen las convocatorias de beca","beca por buen promedio","existen becas del gobierno para alumnos","donde me informo de las becas",
 "necesito apoyo economico para estudiar","descuento en la colegiatura por promedio","como se renueva la beca","hay becas de transporte o alimentos"],
"inscripcion": ["como me reinscribo al siguiente cuatrimestre","cuando son las reinscripciones","necesito dar de alta materias","como entro al sitio del alumno","no puedo entrar al sii",
 "donde consulto mi horario","como veo mis calificaciones","olvide mi contraseña del sii","quiero una baja temporal","como hago un cambio de carrera","tramite de reinscripcion",
 "puedo reinscribirme si debo materias","como cargo mis materias","como saco mi horario de clases","donde reviso mi carga academica","como me doy de baja de la universidad"],
"calendario": ["cuando empieza el siguiente cuatrimestre","fecha de inicio del cuatrimestre","cuando acaban las clases","hay clase el lunes festivo","calendario escolar de la upq",
 "fechas de examenes","cuando son los examenes del cuatrimestre","cuando son las vacaciones de verano","cuando regresamos a clases","cuando hay puente",
 "dias inhabiles de la universidad","periodo de evaluaciones finales","cuando cierra el cuatrimestre","hay clases en diciembre","cuando son las vacaciones de navidad",
 "en que fecha entregan calificaciones","cuando es la semana de examenes"],
"contacto": ["numero de telefono de la upq","correo electronico de la universidad","como contacto a servicios escolares","quiero hablar con alguien de la upq","horario de atencion de oficinas",
 "a que hora abren las oficinas","pagina oficial de la universidad","redes sociales de la politecnica","correo para pedir informes","con quien hablo para dudas",
 "a que numero llamo para informes","como me comunico con la escuela","donde les escribo para preguntas","atienden por whatsapp","correo de admision","telefono de control escolar","tienen instagram la upq"],
"servicio_estadia": ["como hago mis estadias","que es la formacion dual","cuando empiezo la formacion dual","requisitos del servicio social","cuantas horas dura el servicio social",
 "donde puedo hacer mis practicas","empresas aliadas de la upq","como consigo empresa para el proyecto dual","cuando hago servicio social","como libero mi servicio social",
 "que es la estadia profesional","puedo trabajar mientras estudio con la formacion dual","bolsa de trabajo para egresados","residencias profesionales upq","donde tramito mi servicio social"],
"titulacion": ["como me titulo en la upq","que opciones de titulacion hay","requisitos para titulacion","cuanto tarda sacar el titulo","como saco mi cedula profesional","donde tramito el titulo",
 "que documentos pido para titularme","como solicito mi certificado de estudios","constancia de estudios como la saco","egresado, que tramites hago","cuando me dan mi titulo",
 "hay examen para titularme","como obtengo mi constancia de terminacion","cuanto cuesta titularme","pasos para titularme","ya egrese, que sigue"],
"servicios_estudiantiles": ["tienen biblioteca en la upq","horario de biblioteca","hay actividades deportivas","que deportes ofrecen","hay actividades culturales","hay laboratorios en la universidad",
 "hay clubes o talleres","hay gimnasio","tienen servicio medico","hay tutorias","apoyo psicologico para alumnos","hay wifi en la universidad","hay cursos de ingles","hay estacionamiento para alumnos",
 "hay transporte para estudiantes","que servicios tienen para los alumnos","hay seguro para los estudiantes","laboratorio de vehiculos electricos"],
"fuera_de_tema": ["que clima hace hoy","cual es la capital de francia","cuentame un chiste","dame una receta de pizza","quien gano el partido","como hago un pastel","cuanto es dos mas dos",
 "recomiendame una pelicula","quien es el presidente de mexico","que hora es","como instalo python","resuelve esta ecuacion","donde puedo comprar zapatos","como bajo de peso","cual es el mejor celular",
 "traduceme esta frase al ingles","como se juega ajedrez","cuando es el proximo concierto","que es la fotosintesis","como cuidar a un perro","cual es el precio del dolar","escribe un poema",
 "dime algo interesante","me gustan las pizzas","quien invento el telefono","como hacer tacos","que me recomiendas para cenar","cual es tu color favorito","eres una persona real","quien eres",
 "hablame de futbol","como llego al aeropuerto de la ciudad de mexico","donde esta la torre eiffel","como se hace una pagina web","que opinas de la inteligencia artificial","cuanto mide el everest",
 "dame consejos de amor","quien es el mejor jugador de la historia","cual es el sentido de la vida","que significa la palabra efimero","recomienda un videojuego","como cambiar una llanta",
 "como cocinar arroz","a que universidad me conviene ir en el extranjero"],
}
for _k, _v in EXTRA.items():
    CORPUS.setdefault(_k, []).extend(_v)

# ---------------------------------------------------------------- intenciones nuevas (según el menú de upq.mx)
NUEVAS = {
"posgrado": ["que maestrias ofrece la upq","hay posgrados","tienen maestria en ingenieria administrativa","que es la mista","maestria en alta direccion de las organizaciones",
 "hay maestrias en la upq","quiero estudiar una maestria","requisitos para entrar a la maestria","cuanto dura la maestria","que posgrados tienen",
 "maestria en sistemas productivos","maestria en ingenieria administrativa mia","hay maestria en industria 4.0","oferta de posgrado",
 "puedo estudiar la maestria si ya me titule","que es la mado","informes de posgrado","cuando abre la convocatoria de maestria","quiero informacion sobre las maestrias",
 "tienen doctorado","maestria para egresados de la upq","que maestrias hay para ingenieros","como me inscribo a una maestria","cuanto cuesta la maestria","maestria en tecnologia avanzada"],
"institucion": ["cual es la historia de la upq","cuando se fundo la universidad","mision y vision de la upq","cual es la filosofia de la upq","en que consiste el modelo educativo",
 "mensaje de la rectoria","marco juridico de la universidad","organigrama de la upq","quien dirige la universidad","la upq es publica o privada","que es la upq",
 "hablame de la universidad politecnica","valores de la universidad","igualdad laboral y no discriminacion","sistema de gestion de calidad de la upq","la upq esta acreditada",
 "que acreditaciones tiene la upq","cuantos años tiene la upq","quien es la rectora","que es una universidad politecnica","como esta organizada la universidad",
 "la upq tiene certificaciones de calidad","que es un organismo descentralizado","quienes fundaron la upq","informacion general de la universidad"],
"deporte_cultura": ["hay actividades deportivas en la upq","que deportes ofrecen","hay equipos representativos","como entro a un equipo de futbol de la universidad","hay actividades culturales",
 "hay talleres de arte","que es desarrollo humano","hay musica o danza en la upq","hay torneos deportivos","quiero unirme a un equipo representativo","hay canchas deportivas",
 "clubes culturales","tienen basquetbol","tienen futbol","actividades de deporte y cultura","cuantas disciplinas deportivas hay","hay banda de guerra","hay teatro",
 "representativos de la upq","como me inscribo a una actividad cultural","en que deportes puedo participar","hay actividades extracurriculares","tienen equipo de voleibol",
 "hay talleres culturales","puedo participar en deportes siendo alumno"],
"idiomas": ["hay clases de ingles","tienen cursos de idiomas","lengua extranjera","como me inscribo a ingles","que niveles de ingles hay","puedo aprender frances en la upq",
 "certificacion de ingles","cuanto cuesta el curso de ingles","horarios de ingles","hay clases de ingles obligatorias","donde veo mi nivel de ingles","examen de ubicacion de ingles",
 "tienen cursos de aleman","ingles gratis para alumnos","centro de idiomas","necesito ingles para la carrera","curso de lengua extranjera","puedo estudiar otro idioma en la universidad",
 "donde son las clases de ingles","como acredito ingles","hay maestros de ingles","tienen ingles en modalidad mixta","hay cursos de lenguas extranjeras"],
"transparencia": ["donde esta la seccion de transparencia","quiero hacer una solicitud de informacion","portal de transparencia de la upq","como pido informacion publica","transparencia upq",
 "en que gasta la universidad","presupuesto de la universidad","informacion financiera de la upq","como consulto informacion publica de la universidad","transparencia en un mismo sitio",
 "obligaciones de transparencia","aviso de privacidad de la upq","como hago una solicitud de transparencia","datos abiertos de la upq","rendicion de cuentas",
 "contratos y licitaciones de la upq","donde veo el presupuesto","plataforma nacional de transparencia","que informacion publica tiene la upq","acceso a la informacion de la universidad","informes de la universidad"],
}
for _k, _v in NUEVAS.items():
    CORPUS.setdefault(_k, []).extend(_v)

# Deporte/cultura e idiomas ahora tienen su propia intención: se quitan de servicios_estudiantiles las frases que las mencionan
_SOLAPAN = re.compile(r"deport|cultur|ingles|idioma|extra|equipos|clubes")
CORPUS["servicios_estudiantiles"] = [f for f in CORPUS["servicios_estudiantiles"] if not _SOLAPAN.search(f)]

RESPUESTAS = {
"saludo": "¡Hola! Soy el asistente virtual de la Universidad Politécnica de Querétaro. Puedo ayudarte con ubicación, carreras, posgrados, admisión, costos, becas, reinscripción, calendario, contacto, formación dual/servicio social, titulación, deporte y cultura, idiomas, transparencia y servicios estudiantiles. ¿Qué necesitas?",
"despedida": "¡Gracias por escribir! Si tienes otra duda sobre la UPQ, aquí estaré. ¡Que tengas un excelente día!",
"ubicacion": "La ubicacion de la UPQ es en la Carretera Estatal 420 SN, El Marqués Querétaro, CP 76240. En el sitio oficial https://www.upq.mx, sección Institución > Ubicación, encontrarás el mapa para llegar a la UPQ.",
"carreras": "La UPQ ofrece siete programas, 5 de ingeniería y 2 delicenciatura: Ingeniería Mecatrónica, Ingeniería en Tecnologías de la Información e Innovación Digital, Ingeniería en Tecnología Automotriz, Ingeniería en Manufactura Avanzada, Ingeniería en Datos e Inteligencia Artificial, Licenciatura en Administración y Licenciatura en Comercio Internacional y Aduanas. Varios se ofrecen en modalidad escolarizada y mixta y se cursan por cuatrimestres. Consulta el detalle en https://www.upq.mx, sección Carreras.",
"posgrado": "La UPQ ofrece tres maestrías: Maestría en Ingeniería Administrativa (MIA), Maestría en Ingeniería en Sistemas Productivos y Tecnología Avanzada 4.0 (MISTA) y Maestría en Alta Dirección de las Organizaciones (MADO). Requisitos, fechas y costos en https://www.upq.mx, sección Posgrado.",
"admision": "La UPQ publica una convocatoria de admisión cada año para estudiantes de bachillerato (la primera etapa suele abrir a inicio de año). El proceso incluye curso introductorio, examen de habilidades del pensamiento y examen de conocimientos, y los resultados se publican en www.upq.mx, en sus redes oficiales y por correo. Consulta fechas y requisitos de la convocatoria vigente en https://www.upq.mx",
"costos": "La cantidad que se paga como ficha de admisión incluye el curso introductorio y los exámenes de habilidades del pensamiento y de conocimientos. Los montos de ficha, inscripción y cuotas pueden cambiar cada periodo; consúltalos en la convocatoria vigente en https://www.upq.mx o en Servicios Escolares.",
"becas": "La UPQ difunde convocatorias de becas y apoyos para sus estudiantes cada periodo. Para conocer los tipos disponibles, requisitos y fechas, revisa los avisos oficiales en https://www.upq.mx o pregunta en Servicios Escolares.",
"inscripcion": "La reinscripción y la carga de materias se realizan en el SII (Sitio del Alumno) durante las fechas que marca el calendario escolar. Ahí también puedes consultar horario, calificaciones y kárdex. Para bajas, cambios de carrera o problemas de acceso, acude a Servicios Escolares.",
"calendario": "La UPQ trabaja por cuatrimestres. El Calendario Escolar oficial está en https://www.upq.mx, sección Servicios Estudiantiles > Calendario Escolar.",
"contacto": "Tu mejor punto de partida es el sitio oficial https://www.upq.mx. En la sección Institución > Directorio encontrarás los datos de contacto de las áreas. En las convocatorias de admisión se ha indicado el correo proceso.admision@upq.edu.mx para dudas del proceso. Para trámites escolares, acude a Servicios Escolares.",
"servicio_estadia": "La UPQ tiene un modelo de Formación Dual: a partir del segundo año, los alumnos desarrollan proyectos con empresas aliadas. Para requisitos de servicio social, estadía y convenios, consulta la sección Vinculación en https://www.upq.mx o acude al área de Vinculación.",
"titulacion": "Los trámites de titulación, certificado y constancias se gestionan en Servicios Escolares. Para conocer las opciones de titulación, requisitos y costos vigentes, consulta https://www.upq.mx o acude directamente a esa área.",
"servicios_estudiantiles": "En https://www.upq.mx, sección Servicios Estudiantiles, encontrarás los servicios para alumnos y el Calendario Escolar. La universidad cuenta con infraestructura especializada por programa (por ejemplo, un Laboratorio de Vehículos Eléctricos); consulta Institución > Instalaciones para conocerla.",
"institucion": "La UPQ se creó el 25 de octubre de 2005 como organismo descentralizado del Gobierno del Estado de Querétaro y comenzó actividades académicas el 30 de enero de 2006. En la sección Institución de https://www.upq.mx encontrarás: Mensaje de la rectoría, Historia, Filosofía, Modelo educativo, Marco jurídico, Organigrama, Directorio, Ubicación, Instalaciones, Igualdad laboral y no discriminación, y Sistema de gestión de calidad.",
"deporte_cultura": "La sección Deporte y Cultura de https://www.upq.mx incluye los apartados Desarrollo Humano y Representativos. Según comunicados de 2024, la universidad ofrece cerca de 80 disciplinas culturales y deportivas. Consulta ahí las actividades disponibles y cómo participar.",
"idiomas": "En https://www.upq.mx, dentro de la sección Vinculación, hay un apartado de Lengua extranjera. Ahí puedes consultar la oferta, los niveles y los requisitos vigentes.",
"transparencia": "El sitio oficial https://www.upq.mx tiene una sección de Transparencia y el apartado Transparencia en un mismo sitio, donde se publica la información pública de la universidad. Para solicitudes de información, consúltalo ahí.",
"fuera_de_tema": "No estoy seguro de haber entendido tu pregunta. Puedo ayudarte con admisión, oferta educativa, posgrados, costos, becas, reinscripción, calendario, contacto, formación dual/servicio social, titulación y servicios estudiantiles. ¿Podrías reformularla?",
}

if __name__ == "__main__":
    filas, vistos = [], set()
    for intent, frases in CORPUS.items():
        unicas = [f for f in dict.fromkeys(frases) if f not in vistos]
        assert len(unicas) >= 20, (intent, len(unicas))
        vistos.update(unicas)
        for f in unicas:
            filas.append((f, intent, RESPUESTAS[intent]))
        print(f"{intent:26s} {len(unicas)}")
    with open("data/corpus_upq.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["texto", "intencion", "respuesta"])
        w.writerows(filas)
    print(len(filas), "filas;", len(CORPUS), "intenciones")
