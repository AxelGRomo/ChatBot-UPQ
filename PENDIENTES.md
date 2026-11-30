# Pendientes antes de entregar (martes 1 dic, 11:00 a.m.)

## 1. Verificar respuestas en https://www.upq.mx  (editar `RESPUESTAS` en `generar_corpus.py`)
Ya incluyen lo visible en el menú del sitio (carreras, posgrado, deporte y cultura, vinculación, servicios estudiantiles, transparencia, institución). Falta confirmar:
- [ ] **ubicacion:** dirección exacta (se usó "Carretera Estatal 420 S/N, C.P. 76240" de un directorio externo; en el sitio está en Institución > Ubicación).
- [ ] **admision:** fechas y requisitos de la convocatoria vigente.
- [ ] **costos:** montos de ficha, inscripción y cuotas (hoy la respuesta NO da cifras).
- [ ] **becas:** tipos y requisitos reales (hoy es genérica).
- [ ] **inscripcion:** confirmar que el trámite se hace en el SII y su nombre oficial.
- [ ] **contacto:** teléfono y correos oficiales (en Institución > Directorio).
- [ ] **servicio_estadia / titulacion:** requisitos, áreas y costos reales.
- [ ] **idiomas / deporte_cultura:** abrir esas secciones y agregar detalles concretos (niveles, disciplinas).
Después: `python generar_corpus.py` y `python entrenar.py`.

## 2. Mejorar la evidencia
- [ ] Que compañeros ajenos al corpus escriban 5-10 preguntas c/u y agregarlas a `data/prueba_ciega.csv` (la actual la escribió el mismo equipo, por eso sale optimista). Formato: `texto,intencion`.
- [ ] Agregar variantes reales al corpus (cada integrante, 10 por intención).
- [ ] Reentrenar y revisar `modelo/errores_*.csv`.

## 3. Entrega
- [ ] Ejecutar TODAS las celdas de `entrenamiento_modelo.ipynb` y guardarlo con las salidas visibles.
- [ ] Completar nombres del equipo en README y notebook.
- [ ] `pip freeze` y fijar la versión de scikit-learn en `requirements.txt`.
- [ ] Subir a GitHub con permiso de lectura; incluir `modelo/*.pkl`, `modelo/*.json`, `data/*.csv`, `app.py`, notebook.
- [ ] Probar instalación limpia: clonar en otra carpeta, entorno nuevo, seguir el README.
- [ ] Un integrante entrega la liga en Classroom mencionando a todos.
