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

# ---------------------------------------------------------------- una intención por carrera
CARRERAS_ALIAS = {
    "carrera_im":    ["im", "mecatronica", "ingenieria mecatronica"],
    "carrera_itiid": ["itiid", "tiid", "tecnologias de la informacion", "innovacion digital"],
    "carrera_ita":   ["ita", "tecnologia automotriz", "ingenieria automotriz"],
    "carrera_ima":   ["ima", "manufactura avanzada", "ingenieria en manufactura avanzada"],
    "carrera_idia":  ["idia", "ingenieria en datos", "datos e inteligencia artificial"],
    "carrera_la":    ["administracion", "licenciatura en administracion", "lic en administracion"],
    "carrera_lcia":  ["lcia", "comercio internacional", "comercio internacional y aduanas"],
}
PLANTILLAS_CARRERA = ["que es {a}", "cual es la carrera {a}", "de que trata {a}", "que se estudia en {a}",
                      "cuanto dura {a}", "que materias tiene {a}", "quiero estudiar {a}", "informes de {a}",
                      "en que consiste {a}", "que hace un egresado de {a}", "es buena la carrera de {a}",
                      "plan de estudios de {a}", "{a}"]
for _k, _alias in CARRERAS_ALIAS.items():
    CORPUS[_k] = [p.format(a=a) for a in _alias for p in PLANTILLAS_CARRERA]

# Deporte/cultura e idiomas ahora tienen su propia intención: se quitan de servicios_estudiantiles las frases que las mencionan
_SOLAPAN = re.compile(r"deport|cultur|ingles|idioma|extra|equipos|clubes|estacionamiento")
CORPUS["servicios_estudiantiles"] = [f for f in CORPUS["servicios_estudiantiles"] if not _SOLAPAN.search(f)]

# ---------------------------------------------------------------- preguntas puntuales (respuestas cortas)
# Se quitan de las intenciones generales las frases que ahora tienen intención propia
CORPUS["carreras"] = [f for f in CORPUS["carreras"] if "cuanto dura" not in f]
CORPUS["institucion"] = [f for f in CORPUS["institucion"] if not re.search(r"quien es la rectora|quien dirige", f)]

CORPUS.update({
"estacionamiento": ["hay estacionamiento en la upq","tienen estacionamiento","hay estacionamiento","hay estacionamiento para alumnos",
 "donde me estaciono","puedo llevar mi carro a la universidad","puedo llevar mi coche a la upq","hay lugar para estacionar",
 "puedo estacionar mi carro en la upq","donde dejo mi carro","estacionamiento de la upq","la upq tiene estacionamiento",
 "cuenta con estacionamiento la universidad","hay donde estacionarse","hay estacionamiento dentro de la universidad",
 "puedo ir en carro a la upq","se puede llegar en auto a la universidad","hay estacionamiento para estudiantes",
 "tienen lugar para el carro","hay cajones de estacionamiento","puedo traer mi auto a la escuela","estacionamiento para alumnos"],
"rectoria": ["quien es el rector","quien es la rectora","quien es el rector de la upq","quien es la rectora de la upq","quien dirige la universidad",
 "quien dirige la upq","quien esta a cargo de la upq","nombre del rector","nombre de la rectora","como se llama el rector",
 "como se llama la rectora","quien es el director de la universidad","quien es el director de la upq","quien es la maxima autoridad de la upq",
 "quien es el rector actual","rector de la upq","rectora de la upq","quien es el que dirige la upq","me dices el nombre del rector",
 "quien es el titular de la rectoria","quien es el rector de la politecnica","quien es la persona que dirige la universidad","quien es el director general de la upq"],
"modalidades": ["que es la modalidad escolarizada","que es la modalidad mixta","que significa escolarizada","que significa mixta","las carreras son escolarizadas",
 "el horario es escolarizado","el horario de la upq es escolarizado","hay modalidad mixta","hay carreras en modalidad mixta","las clases son presenciales",
 "hay clases en linea","hay clases presenciales","las clases son en linea","que diferencia hay entre escolarizada y mixta","modalidades de estudio",
 "que modalidades hay","puedo estudiar en linea","puedo estudiar y trabajar en modalidad mixta","cual es la modalidad de la upq",
 "que modalidad tiene la carrera","que carreras son mixtas","la carrera es escolarizada o mixta","la upq es presencial"],
"duracion_carreras": ["cuanto dura la carrera","cuanto duran las carreras","cuantos años dura la carrera","cuantos cuatrimestres son","cuantos cuatrimestres tiene la carrera",
 "en cuanto tiempo termino la carrera","duracion de las carreras","cuanto tiempo dura la ingenieria","cuanto tiempo dura la licenciatura",
 "cuantos años son de ingenieria","cuantos años se estudia en la upq","cuanto se tarda en terminar la carrera","duracion de la ingenieria",
 "duracion de la licenciatura","cuantos cuatrimestres dura la ingenieria","de cuantos cuatrimestres es la licenciatura","en cuantos años me gradúo",
 "cuanto tiempo se estudia","cuanto dura estudiar en la upq","cuantos años dura la ingenieria","que tanto dura la carrera","cuantos años tarda la carrera"],
})

# ---------------------------------------------------------------- trampas: preguntas ajenas que comparten palabras con la UPQ
# Ej.: "carreras" de caballos o de fórmula 1. Enseñan al modelo que la palabra sola no basta para responder.
CORPUS["fuera_de_tema"].extend([
 "carreras de formula 1","carrera de formula uno","quien gano la carrera de formula 1","cuando es la proxima carrera de formula 1",
 "quien es el campeon de formula 1","pilotos de formula 1","gran premio de mexico","carreras de caballos","carrera de caballo",
 "apuestas de carreras de caballos","hipodromo","carreras de autos","carreras de carros en el autodromo","carreras de motos",
 "carreras de nascar","carreras de perros","carrera de 100 metros planos","carrera de relevos","carrera de obstaculos",
 "carrera de resistencia","carrera de maraton","donde es el maraton de la ciudad","carrera atletica 5k","carrera de bicicletas",
 "carreras de drones","carreras de lanchas","carrera de costales","la carrera armamentista","carrera artistica de un cantante",
 "carrera profesional de un futbolista"])

# Trampas agrupadas por el tema de la UPQ que "imitan"
TRAMPAS = {
"ubicacion": ["donde queda el estadio azteca","como llego a la torre latinoamericana","donde queda el zocalo","como llegar a cancun",
 "donde queda la central de autobuses","donde queda el hospital general","direccion del imss mas cercano","donde esta el aeropuerto de queretaro",
 "donde queda el centro comercial","como llego a la playa mas cercana","donde queda la casa blanca","donde esta la plaza de armas"],
"costos": ["cuanto cuesta un iphone","cuanto cuesta la gasolina","cuanto cuesta un boleto de avion a cancun","cuanto cuesta rentar un departamento",
 "cuanto cuesta un carro nuevo","precio del bitcoin","cuanto cuesta una pizza grande","cuanto cuesta una boda","cuanto cuesta el internet de telmex",
 "cuanto cobran en la unam de inscripcion","cuanto cuesta estudiar en el tec de monterrey","cuanto sale un viaje a europa","cuanto cuesta una consulta medica",
 "cuanto cuesta una laptop gamer"],
"becas": ["becas de la unam","como solicito beca en el tec de monterrey","beca para estudiar en estados unidos","becas para estudiar en canada",
 "beca de futbol profesional","beca para primaria"],
"calendario": ["calendario de la liga mx","calendario del mundial","calendario de la nfl","calendario lunar de este mes","cuando es el dia de la madre",
 "cuando es el proximo eclipse","cuando juega mexico","calendario de dias festivos de estados unidos","cuando es el buen fin","cuando es el black friday",
 "cuando es san valentin","cuando es el dia del padre"],
"admision": ["como entro al ejercito","requisitos para entrar a la policia","como ingreso a la unam","examen de admision de la unam","como entro a la guardia nacional",
 "como me registro en el sat","como saco mi pasaporte","requisitos para sacar la visa americana","como saco mi curp","como saco mi ine","como me registro en linkedin"],
"titulacion": ["como me titulo en la unam","como saco mi rfc","constancia de situacion fiscal","tramite de licencia de conducir","tramite de acta de nacimiento",
 "como saco mi carta de antecedentes no penales","tramite de placas","como renuevo mi licencia de manejar","como saco mi constancia de la afore"],
"servicio_estadia": ["como hago el servicio militar","servicio de grua","como pago el servicio de luz","servicio tecnico de lavadoras","servicio a domicilio de comida",
 "como cancelo mi servicio de netflix","reservar una estadia en un hotel","cuanto cuesta una estadia en cancun","donde hago mis practicas de manejo",
 "como consigo trabajo de mesero"],
"idiomas": ["como se dice hola en japones","como se dice gracias en frances","que significa hello","como se dice mesa en ingles","traduce good morning al español",
 "que idioma se habla en brasil","cuantos idiomas hay en el mundo","mejores aplicaciones para aprender ingles","como se dice te quiero en italiano"],
"deporte_cultura": ["quien gano el mundial","resultados de la liga mx","cuando juega el america","tabla de posiciones de la nba","quien es el mejor tenista del mundo",
 "donde puedo ver el partido de hoy","hay concierto de bad bunny","boletos para el concierto","cartelera de cine","a que hora es la pelea de box",
 "quien gano el super bowl","reglas del basquetbol","como se juega voleibol"],
"posgrado": ["maestria en la unam","mejores maestrias del mundo","requisitos para una maestria en harvard","doctorado en el tec de monterrey","maestria en cocina"],
"contacto": ["telefono de la cfe","numero de emergencias","telefono de telmex","correo de la unam","telefono de la policia","como me comunico con el sat",
 "horario de atencion del imss","a que hora abre el banco","a que hora cierra el centro comercial","horario de walmart","facebook de netflix",
 "instagram de cristiano ronaldo","pagina web de amazon","horario de atencion de la cfe"],
"inscripcion": ["como me inscribo a un gimnasio","inscripcion a la liga de futbol","como me inscribo a la unam","como doy de baja mi tarjeta","como doy de baja netflix",
 "como cargo saldo a mi celular","olvide mi contraseña de instagram","no puedo entrar a mi correo","como recupero mi cuenta de facebook",
 "como recupero mi contraseña de gmail","como consulto mi saldo bancario","como cambio mi contraseña del wifi","no puedo entrar a mi cuenta de banco",
 "donde veo mis calificaciones del tec","baja temporal de mi linea de celular"],
"institucion": ["historia de mexico","cuando se fundo la ciudad de mexico","mision y vision de una empresa","quien fundo apple","historia de la unam",
 "quien es el rector de la unam","quien es la rectora de la uaq","historia de queretaro","quien es el gobernador de queretaro",
 "quien es el director tecnico de la seleccion","organigrama de una empresa","quien es el dueño de amazon"],
"duracion_modalidad": ["cuanto dura una pelicula","cuanto dura el vuelo a cancun","cuanto dura un partido de futbol","cuanto tarda en cargar un celular",
 "cuanto dura el embarazo","cuantos años dura un carro","clases de yoga en linea","clases de guitarra","clases de manejo","clases de natacion",
 "clases de cocina","clases de baile","curso de maquillaje en linea"],
"estacionamiento": ["estacionamiento del aeropuerto","donde puedo estacionarme en el centro","cuanto cuesta el estacionamiento del centro comercial",
 "hay estacionamiento en el estadio","como estacionarse en paralelo","multa por estacionarse mal","hay estacionamiento en el cine"],
"transparencia": ["como hacer un presupuesto mensual","presupuesto para una boda","aviso de privacidad de facebook","informacion financiera de apple",
 "contrato de renta de casa","como hago una solicitud de empleo"],
}
for _lista in TRAMPAS.values():
    CORPUS["fuera_de_tema"].extend(_lista)

# ---------------------------------------------------------------- preguntas reales de usuarios (lista proporcionada)
def _lineas(txt):
    """Una pregunta por renglón. limpiar_texto() quita acentos, signos y mayúsculas, así que se pueden escribir tal cual."""
    return [l.strip() for l in txt.strip().splitlines() if l.strip()]

# Reubicaciones para que una misma pregunta no quede en dos intenciones
CORPUS["admision"] = [f for f in CORPUS["admision"] if f != "cuanto cuesta la ficha de admision"]
CORPUS["servicios_estudiantiles"] = [f for f in CORPUS["servicios_estudiantiles"] if not re.search(r"transporte|seguro", f)]

AGREGAR = {
"carreras": _lineas("""
¿Qué ingenierías y licenciaturas ofrece la UPQ?
¿Cuáles son las carreras que tienen en la universidad?
Quiero saber qué carreras se pueden estudiar en la UPQ
¿Qué oferta educativa tiene la Politécnica de Querétaro?
¿Tienen ingeniería en mecatrónica o sistemas?
¿Qué licenciaturas imparten en la UPQ?
Dime todas las carreras disponibles en el campus
¿Cuentan con carreras bajo el modelo BIS bilingüe?
¿Qué carreras están disponibles para nuevo ingreso?
¿Tienen ingeniería automotriz o tecnologías de manufactura?
Me interesa saber qué ingenierías hay aquí
¿Cuáles son las opciones de estudio en la UPQ?
¿Ofrecen licenciaturas en negocios internacionales o administración?
¿Qué carreras se estudian en la Universidad Politécnica de Querétaro?
Lista de carreras de la UPQ
¿Tienen ingeniería en redes y telecomunicaciones?
¿Qué programas educativos tiene la universidad?
¿Cuáles son las ingenierías que maneja la UPQ?
Quiero información sobre las carreras que ofrecen
¿Qué opciones profesionales hay en esta universidad?
"""),
"admision": _lineas("""
¿Cuándo sale la convocatoria de nuevo ingreso?
¿Cuáles son los requisitos para tramitar mi ficha de admisión?
¿Qué necesito para entrar a estudiar a la UPQ?
¿Cuándo son las fechas para sacar ficha?
Quiero inscribirme a la UPQ, ¿qué documentos piden?
¿Cómo es el proceso de admisión para nuevo ingreso?
¿Cuándo se publica la lista de aceptados?
¿Dónde descargo la guía para el examen de admisión?
¿Qué día se aplica el examen de ingreso?
¿Todavía alcanzo ficha para entrar este año?
Requisitos para aspirantes de nuevo ingreso
¿Cuándo abren registro para aspirantes?
¿Cómo tramito mi pase al examen de admisión?
¿Qué promedio necesito en la prepa para entrar a la UPQ?
Información sobre convocatorias de admisión
Pasos para entrar a la Universidad Politécnica de Querétaro
"""),
"calendario": _lineas("""
¿Cuándo empiezan clases los de nuevo ingreso?
"""),
"costos": _lineas("""
cuanto cuesta la ficha de admision
¿Cuánto cuesta el examen de admisión?
Costo de la ficha para examen de admisión
¿Dónde pago la ficha de admisión?
¿Dónde pago mi reinscripción cuatrimestral?
¿Cuánto cuesta la colegiatura o reinscripción en la UPQ?
¿Cuándo son las fechas de pago de reinscripción?
¿Cómo genero mi línea de captura o referencia bancaria?
¿Qué pasa si pago mi reinscripción fuera de tiempo?
¿Puedo pagar con tarjeta en caja o solo en el banco?
¿Cuál es el costo de un examen extraordinario o recursamiento?
¿Dónde entrego mi comprobante de pago de reinscripción?
¿Cuánto se paga al cuatrimestre en la UPQ?
Fechas límite para realizar el pago del cuatrimestre
¿Hay recargos por pago tardío de reinscripción?
¿Cómo descargo mi recibo oficial de pago?
Costo de trámites escolares y certificados
¿Dónde está ubicada la caja para hacer pagos en el campus?
¿Puedo pedir prórroga para pagar la reinscripción?
¿En qué bancos se puede pagar la referencia de la UPQ?
No me aparece mi referencia de pago en el portal
Información sobre cuotas y pagos cuatrimestrales
"""),
"estacionamiento": _lineas("""
¿La UPQ cuenta con estacionamiento para alumnos?
¿Puedo llevar mi coche a la universidad?
¿El estacionamiento tiene algún costo?
¿Cómo tramito el tarjetón para el estacionamiento?
¿Dónde está el estacionamiento de estudiantes?
¿Hay lugar para estacionar motos o bicicletas?
Requisitos para meter mi carro al estacionamiento de la UPQ
¿Cobra el estacionamiento de la escuela?
¿Puedo entrar con auto si soy alumno de primer cuatrimestre?
¿Qué necesito para sacar mi permiso de estacionamiento?
¿Hay estacionamiento gratuito dentro del campus?
¿Dónde registro mi vehículo para entrar a la UPQ?
¿Tienen cajones de estacionamiento suficientes para estudiantes?
¿Cuál es el horario del estacionamiento universitario?
¿Se necesita calcomanía o tarjetón para estacionarse?
Quiero saber si hay estacionamiento para visitantes o alumnos
¿Dónde tramito el acceso vehicular en la UPQ?
¿Puedo dejar mi coche adentro de la escuela todo el día?
¿Qué documentos piden para el tarjetón vehicular?
¿Hay estacionamiento cerca de los edificios de clases?
"""),
"ubicacion": _lineas("""
hay transporte para alumnos
hay transporte para estudiantes
¿Cuál es la dirección exacta de la UPQ?
¿Cómo llego a la UPQ desde el centro de Querétaro?
¿Hay rutas de Qrobús que pasen por la universidad?
¿La escuela cuenta con transporte escolar propio?
¿Qué camión me deja enfrente de la UPQ?
¿Dónde está ubicada la Universidad Politécnica de Querétaro?
¿A qué hora pasa el transporte universitario?
¿Cómo llego en transporte público a la UPQ?
Ubicación de la UPQ en El Marqués
¿Tienen convenio con transporte o camiones para estudiantes?
¿Desde qué puntos de la ciudad sale el transporte de la UPQ?
¿Qué ruta de autobús llega hasta el campus?
¿Cuál es el costo del transporte escolar?
¿Cómo me registro para usar el transporte de la escuela?
Mapa o dirección para llegar a la UPQ
¿Pasa el Qrobús por la carretera estatal 420 hacia la UPQ?
¿Hay camiones de regreso en la tarde o noche?
Quiero saber cómo llegar a la universidad sin coche
¿Dónde tomo el camión hacia la UPQ?
¿Cuál es la ubicación exacta del campus?
"""),
"becas": _lineas("""
¿Qué tipos de becas ofrece la UPQ?
¿Cuál es el promedio mínimo para pedir beca académica?
¿Cuándo sale la convocatoria de becas internas?
¿Tienen beca de excelencia o de aprovechamiento?
¿Dónde entrego mis papeles para renovar mi beca?
¿La beca de la UPQ es compatible con la beca Benito Juárez o Jóvenes Escribiendo el Futuro?
¿Hay becas de transporte o alimentación en la universidad?
Requisitos para solicitar una beca en la UPQ
¿Cuándo publican los resultados de las becas?
¿Cómo tramito un descuento o beca en mi colegiatura?
Quiero información sobre apoyos económicos para estudiantes
¿Qué promedio me piden para mantener mi beca?
¿Dónde está el departamento de becas?
¿Hay becas deportivas o culturales en la UPQ?
¿Cada cuánto se renueva la beca cuatrimestral?
¿Qué documentos necesito para aplicar a una beca?
¿Puedo pedir beca si estoy en primer cuatrimestre?
Convocatoria de becas socioeconómicas UPQ
¿A quién le pregunto sobre el estatus de mi beca?
¿Ofrecen apoyos financieros para alumnos de bajos recursos?
"""),
"servicio_estadia": _lineas("""
¿Cuál es la diferencia entre Estancia I, Estancia II y Estadía?
¿En qué cuatrimestre me toca hacer mi primera estancia?
¿La universidad me asigna empresa o yo la busco?
¿Dónde veo el catálogo de empresas con convenio?
¿Qué documentos necesito para liberar mi estadía?
¿Puedo hacer mi estadía en el extranjero?
¿Cuántas horas son de estancia y cuántas de estadía?
¿Cuándo se entregan los reportes de estadía?
Requisitos para iniciar trámite de estadía profesional
¿Dónde está el área de vinculación para ver empresas?
¿Puedo hacer mis prácticas en una empresa sin convenio?
¿Cómo tramito el seguro contra accidentes para mi estancia?
¿Quién me asigna asesor académico para la estadía?
Fechas límite para registrar proyecto de estadía
¿Qué pasa si repruebo la estancia o estadía?
Formato de carta de presentación para prácticas profesionales
¿Puedo hacer estadía en la misma empresa donde trabajo?
Información sobre prácticas profesionales en la UPQ
¿Cómo libero el trámite de vinculación al terminar estadía?
¿En qué cuatrimestre se hace la estadía final?
"""),
"inscripcion": _lineas("""
¿Cómo descargo mi tira de materias o mi horario?
¿Cuáles son los requisitos para pedir una baja temporal?
¿Cómo recupero mi contraseña del portal escolar?
Necesito un kardex o historial académico, ¿cómo lo pido?
¿Cómo doy de baja una materia?
Trámite de baja definitiva de la universidad
Problemas para entrar al sistema SII o portal de alumnos
¿Cómo consulto mis calificaciones parciales en línea?
Requisitos para cambio de carrera o turno
Pasos para reinscribirme al siguiente cuatrimestre
¿Cuándo me toca reinscribirme si soy alumno regular?
"""),
"titulacion": _lineas("""
¿Cuál es el procedimiento para pedir una constancia de estudios?
¿Dónde solicito una constancia con calificaciones?
¿Cuánto tarda en entregarse una constancia de estudios?
¿Qué requisitos necesito para iniciar mi trámite de titulación?
¿Cuáles son las opciones de titulación en la UPQ?
¿Cuánto cuesta el trámite de título y cédula profesional?
¿Cómo tramito mi certificado de estudios totales?
¿Necesito acreditar inglés para poder titularme?
¿Qué nivel de inglés piden para la titulación?
¿Cuánto tiempo tarda en salir el título profesional?
¿Dónde entrego mis fotos y documentos para titulación?
¿Hay titulación automática por promedio o por estadía?
Requisitos de liberación de adeudos para titularse
¿Cómo registro mi cédula profesional electrónica?
¿Cuándo son las ceremonias de graduación o toma de protesta?
Información sobre el proceso de egreso y titulación
¿Qué papeles pide Servicios Escolares para el título?
¿Dónde pago los derechos de titulación?
¿Se requiere servicio social liberado para titularse?
Dudas sobre el trámite de certificado y título universitario
¿Con quién veo el seguimiento de mi título profesional?
¿Qué características deben tener las fotografías para el título?
Pasos para titularme al terminar mi estadía
"""),
"tramites_escolares": _lineas("""
¿Cómo tramito mi seguro facultativo del IMSS?
¿Dónde tramito o repongo mi credencial de estudiante?
¿Cuál es el horario de atención de Servicios Escolares?
¿Qué hago si perdí mi credencial de la UPQ?
¿Cómo activo mi correo institucional?
¿Dónde se ubica la ventanilla de Servicios Escolares?
¿Cómo me doy de alta en el seguro médico estudiantil?
¿Qué costo tiene la reposición de credencial?
¿Cómo saco mi credencial de estudiante por primera vez?
¿Dónde recojo mi credencial de la UPQ?
Perdí mi credencial, ¿qué hago?
¿Cómo reporto el robo de mi credencial escolar?
¿Cómo me afilio al seguro facultativo?
¿Dónde tramito el seguro del IMSS para estudiantes?
¿Qué necesito para darme de alta en el IMSS como alumno?
¿Cómo obtengo mi correo institucional de la UPQ?
No me funciona mi correo institucional
¿Cómo recupero la contraseña de mi correo institucional?
¿Dónde está Servicios Escolares?
¿Dónde hago trámites escolares?
¿Qué trámites se hacen en Servicios Escolares?
tienen seguro para estudiantes
hay seguro para los estudiantes
"""),
"rectoria": _lineas("""
¿Quién es el rector actual de la UPQ?
"""),
"contacto": _lineas("""
Teléfono de atención general de la UPQ
"""),
"directorio": _lineas("""
¿Quiénes son los jefes o directores de cada carrera?
¿Cuál es el correo del coordinador de Mecatrónica?
¿Quién dirige la carrera de Ingeniería en Sistemas?
¿Con quién me dirijo si tengo un problema con una calificación?
¿Dónde está la oficina de coordinación de Negocios Internacionales?
Necesito contactar al director de carrera de Automotriz
¿Cuál es el teléfono o extensión de dirección académica?
¿Quién es el responsable de la carrera de Manufactura?
¿Dónde encuentro el directorio de profesores y coordinadores?
¿Con quién hablo para ver asuntos de tutorías?
¿Quién es el jefe de carrera de Redes y Telecomunicaciones?
Correo de contacto de los directores de programa educativo
¿Dónde está ubicada la rectoría en el campus?
¿A quién acudo para una aclaración académica?
Datos de contacto de los jefes de carrera
¿Quién coordina las ingenierías en la UPQ?
¿Cómo saco cita con mi director de carrera?
¿Quiénes conforman el directorio administrativo de la universidad?
¿Dónde veo el directorio de la UPQ?
Directorio de directivos y coordinadores
¿Cómo contacto a mi coordinador de carrera?
¿Con quién hablo si tengo un problema académico?
"""),
"servicios_estudiantiles": _lineas("""
¿Cuál es el horario de la biblioteca y cómo saco libros?
¿Dónde está ubicada la cafetería y qué horarios maneja?
¿Tienen servicio médico o enfermería dentro del campus?
¿Hay red Wi-Fi gratuita para los estudiantes?
¿Cómo me conecto al internet de la escuela?
¿Con qué laboratorios cuenta la carrera de Mecatrónica y Automotriz?
¿Dónde está el departamento de atención psicológica?
¿Hay papelería o centro de copiado dentro de la universidad?
¿Cómo aparto un libro o sala de estudio en la biblioteca?
¿Dónde pido préstamos de equipo de cómputo o proyectores?
Horario de atención de la enfermería de la UPQ
¿Hay cajeros automáticos dentro de las instalaciones?
¿Dónde están los laboratorios de cómputo?
¿Tienen comedor universitario con comida económica?
Servicios médicos y psicológicos gratuitos para estudiantes
¿Cómo tramito mi contraseña para el Wi-Fi del campus?
¿Hasta qué hora está abierta la biblioteca?
Instalaciones y áreas comunes de la UPQ
¿Dónde reporto un objeto perdido dentro de la universidad?
"""),
"deporte_cultura": _lineas("""
¿Tienen canchas deportivas o gimnasio para alumnos?
¿Cómo me inscribo a los talleres culturales o deportivos?
¿Qué deportes hay en la UPQ para entrar a los Cardenales?
¿Son obligatorias las actividades extracurriculares o culturales?
¿Cuántos créditos o horas extracurriculares necesito juntar?
¿Qué talleres artísticos y culturales ofrece la universidad?
¿Hay equipo de fútbol, básquetbol o voleibol en la UPQ?
¿Cuándo empiezan las inscripciones a talleres deportivos?
¿Cómo libero mis horas de actividades complementarias?
¿Tienen talleres de música, danza o teatro?
¿Dónde está la coordinación de deportes y cultura?
Horarios de entrenamiento de los equipos representativos Cardenales
¿Puedo liberar horas culturales participando en eventos?
¿Qué requisitos piden para entrar a un taller deportivo?
Información sobre clubes estudiantiles y actividades recreativas
¿Cómo consulto cuántas horas extracurriculares llevo acumuladas?
¿Hay gimnasio de pesas o acondicionamiento físico?
¿Cuándo son los torneos internos de la universidad?
Talleres disponibles este cuatrimestre en la UPQ
¿Con quién valido mi constancia de taller cultural?
Quiero entrar a un equipo deportivo de la escuela
"""),
# Preguntas ajenas que mencionan la UPQ, mezclan temas de la carrera con cultura pop o confunden trámites externos
"fuera_de_tema": _lineas("""
¿Venden tacos de canasta afuera de la UPQ?
¿A qué hora pasa el tren cerca de la UPQ?
¿Puedo llevar a mi perro a pasear a los jardines de la UPQ?
¿Quién ganó el partido de fútbol ayer en las canchas de la UPQ?
¿Cuánto cuesta rentar un departamento cerca de la UPQ?
¿Hay algún antro o bar bueno saliendo de la UPQ?
¿Se puede hacer carne asada en el estacionamiento de la UPQ?
¿A qué temperatura está el clima ahorita en la UPQ?
¿Puedo grabar un video de TikTok en los laboratorios de la UPQ?
¿Hay pokeparadas de Pokémon Go dentro de la UPQ?
¿En qué cuatrimestre de Mecatrónica nos enseñan a construir un Iron Man?
¿La carrera de Negocios Internacionales me enseña a invertir en criptomonedas y Bitcoin?
¿En Ingeniería en Sistemas me enseñan a hackear cuentas de Instagram?
¿Qué carrera tengo que estudiar en la UPQ para ser piloto de Fórmula 1?
¿El taller cultural de música enseña a tocar corridos tumbados?
¿La beca de excelencia cubre mi suscripción de Spotify y Netflix?
¿En el laboratorio de Automotriz me pueden arreglar el golpe de mi coche gratis?
¿Los Cardenales de la UPQ juegan en la Liga MX?
¿La biblioteca tiene los mangas completos de Naruto y One Piece?
¿Puedo hacer mi estadía profesional en la NASA o en SpaceX?
¿Dónde tramito mi credencial del INE en Servicios Escolares?
¿Cuánto cuesta la reinscripción al gimnasio Smart Fit para alumnos de la UPQ?
¿Puedo pagar mi colegiatura con puntos de la tarjeta Soriana o vales de despensa?
¿Dónde saco cita en la UPQ para tramitar mi visa americana?
¿El seguro facultativo de la UPQ cubre cirugías estéticas?
¿Cómo tramito mi licencia de conducir en la ventanilla de la UPQ?
¿Puedo pedir una constancia de estudios para que me den descuento en Cinépolis?
¿El transporte escolar de la UPQ me lleva directo a la playa en vacaciones?
¿Cómo meto mi coche al estacionamiento de Plaza Antea con el tarjetón de la UPQ?
¿En la caja de la UPQ puedo pagar mi recibo de luz de la CFE?
"""),
}
for _k, _v in AGREGAR.items():
    CORPUS.setdefault(_k, []).extend(_v)

RESPUESTAS = {
"saludo": "¡Hola! Soy el asistente virtual de la Universidad Politécnica de Querétaro. Puedo ayudarte con ubicación, carreras, posgrados, admisión, costos, becas, reinscripción, calendario, contacto, formación dual/servicio social, titulación, deporte y cultura, idiomas, transparencia y servicios estudiantiles. ¿Qué necesitas?",
"despedida": "¡Gracias por escribir! Si tienes otra duda sobre la UPQ, aquí estaré. ¡Que tengas un excelente día!",
"ubicacion": "La UPQ se ubica en la Carretera Estatal 420 SN, El Marqués, Querétaro, CP 76240. En el sitio oficial https://www.upq.mx, sección Institución > Ubicación, encontrarás el mapa para llegar. No cuento con información verificada sobre rutas, horarios ni costos de transporte; para eso, pregunta en Servicios Escolares.",
"carreras": "La UPQ ofrece siete programas, 5 de ingeniería y 2 de licenciatura: Ingeniería Mecatrónica (IM), Ingeniería en Tecnologías de la Información e Innovación Digital (ITIID), Ingeniería en Tecnología Automotriz (ITA), Ingeniería en Manufactura Avanzada (IMA), Ingeniería en Datos e Inteligencia Artificial (IDIA), Licenciatura en Administración y Licenciatura en Comercio Internacional y Aduanas (LCIA). Varios se ofrecen en modalidad escolarizada y mixta y se cursan por cuatrimestres. Consulta el detalle en https://www.upq.mx, sección Carreras.",
"posgrado": "La UPQ ofrece tres maestrías: Maestría en Ingeniería Administrativa (MIA), Maestría en Ingeniería en Sistemas Productivos y Tecnología Avanzada 4.0 (MISTA) y Maestría en Alta Dirección de las Organizaciones (MADO). Requisitos, fechas y costos en https://www.upq.mx, sección Posgrado.",
"admision": "La UPQ publica una convocatoria de admisión cada año para estudiantes de bachillerato (la primera etapa suele abrir a inicio de año). El proceso incluye curso introductorio, examen de habilidades del pensamiento y examen de conocimientos, y los resultados se publican en www.upq.mx, en sus redes oficiales y por correo. Consulta fechas y requisitos de la convocatoria vigente en https://www.upq.mx",
"costos": "Los montos de la ficha de admisión, la inscripción, la reinscripción, las cuotas y otros trámites, así como las fechas y formas de pago, pueden cambiar cada periodo; consúltalos en la convocatoria vigente en https://www.upq.mx o en Servicios Escolares. La ficha de admisión incluye el curso introductorio y los exámenes de habilidades del pensamiento y de conocimientos.",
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

RESPUESTAS.update({
"carrera_im": "La Ingeniería Mecatrónica (IM) es uno de los programas de ingeniería de la UPQ. Se ofrece en modalidad escolarizada y mixta y se cursa por cuatrimestres. Consulta el plan de estudios y el perfil de egreso en https://www.upq.mx, sección Carreras.",
"carrera_itiid": "La Ingeniería en Tecnologías de la Información e Innovación Digital (ITIID) es uno de los programas de ingeniería de la UPQ. Se ofrece en modalidad escolarizada y mixta y se cursa por cuatrimestres. Consulta el plan de estudios y el perfil de egreso en https://www.upq.mx, sección Carreras.",
"carrera_ita": "La Ingeniería en Tecnología Automotriz (ITA) es uno de los programas de ingeniería de la UPQ y se cursa por cuatrimestres. Consulta el plan de estudios y el perfil de egreso en https://www.upq.mx, sección Carreras.",
"carrera_ima": "La Ingeniería en Manufactura Avanzada (IMA) es uno de los programas de ingeniería de la UPQ. Se ofrece en modalidad escolarizada y mixta y se cursa por cuatrimestres. Consulta el plan de estudios y el perfil de egreso en https://www.upq.mx, sección Carreras.",
"carrera_idia": "La Ingeniería en Datos e Inteligencia Artificial (IDIA) es uno de los programas de ingeniería de la UPQ y se cursa por cuatrimestres. Consulta el plan de estudios y el perfil de egreso en https://www.upq.mx, sección Carreras.",
"carrera_la": "La Licenciatura en Administración es uno de los dos programas de licenciatura de la UPQ. Se ofrece en modalidad escolarizada y mixta y se cursa por cuatrimestres. Consulta el plan de estudios y el perfil de egreso en https://www.upq.mx, sección Carreras.",
"carrera_lcia": "La Licenciatura en Comercio Internacional y Aduanas (LCIA) es uno de los dos programas de licenciatura de la UPQ. Se ofrece en modalidad escolarizada y mixta y se cursa por cuatrimestres. Consulta el plan de estudios y el perfil de egreso en https://www.upq.mx, sección Carreras.",
})

RESPUESTAS["becas"] = "La UPQ ofrece becas de excelencia, de proyecto y de vulnerabilidad. Para conocer los requisitos, las fechas y cómo solicitarlas, revisa los avisos oficiales en https://www.upq.mx o pregunta en Servicios Escolares."
RESPUESTAS.update({
"estacionamiento": "Sí, la UPQ cuenta con estacionamiento. Si necesitas detalles (horarios, requisitos o costos), consúltalos en Servicios Escolares o en https://www.upq.mx.",
"rectoria": "El rector de la UPQ es el Mtro. Carlos Antonio Contreras López. En https://www.upq.mx, sección Institución (Mensaje de la rectoría y Directorio), puedes confirmar el nombre vigente y conocer al equipo directivo.",
"modalidades": "En la UPQ, Mecatrónica, Tecnologías de la Información e Innovación Digital, Manufactura Avanzada, Administración y Comercio Internacional y Aduanas se ofrecen en modalidad escolarizada y mixta. Para el resto de los programas, horarios y turnos, consulta la sección Carreras en https://www.upq.mx o pregunta en Servicios Escolares.",
"tramites_escolares": "Para trámites escolares como credencial, seguro facultativo, correo institucional, constancias o bajas, acude a Servicios Escolares. El horario, las calificaciones y el kárdex se consultan en el SII (Sitio del Alumno). Para requisitos y costos vigentes, revisa https://www.upq.mx o pregunta directamente en esa área.",
"directorio": "En https://www.upq.mx, sección Institución > Directorio, encontrarás los datos de contacto de directivos, directores y coordinadores de cada programa educativo. Para un asunto académico específico, consulta ahí o pregunta en Servicios Escolares.",
"duracion_carreras": "La UPQ trabaja por cuatrimestres. La duración exacta depende del programa; consulta el plan de estudios de cada carrera en https://www.upq.mx, sección Carreras.",
})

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
    # vocabulario para el corrector ortográfico de preprocesamiento.py
    import json, os
    from collections import Counter
    from preprocesamiento import limpiar_texto
    os.makedirs("modelo", exist_ok=True)
    vocab = Counter(w for f, _, _ in filas for w in limpiar_texto(f, corregir=False).split())
    with open("modelo/vocabulario.json", "w", encoding="utf-8") as fh:
        json.dump(vocab, fh, ensure_ascii=False)
    print(len(vocab), "palabras en modelo/vocabulario.json")