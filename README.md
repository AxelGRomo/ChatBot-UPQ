# UPQ Assistant – Tarea Especial 2/2 (FIA 215)

Asistente virtual de preguntas frecuentes de la **Universidad Politécnica de Querétaro** con **aprendizaje supervisado local**:
TF-IDF (n-gramas de caracteres de 2 a 5) + SVM lineal calibrado, comparado contra Regresión Logística, Naive Bayes, KNN y un modelo baseline.
No usa APIs comerciales ni servicios en la nube.

**Integrantes:** (agregar nombres)

## Estructura
| Archivo | Para qué sirve |
|---|---|
| `data/corpus_upq.csv` | Corpus principal: `texto`, `intencion`, `respuesta` (31 intenciones institucionales + `fuera_de_tema`, 1,516 filas en total) |
| `data/prueba_ciega.csv` | Conjunto aislado de 97 frases inéditas que nunca se usan para entrenar; solo para medir rendimiento final |
| `generar_corpus.py` | Genera el CSV a partir de frases base, variantes, ejemplos trampa y extrae `modelo/vocabulario.json` (1,205 palabras) |
| `preprocesamiento.py` | Normalización de texto (minúsculas, sin acentos ni signos, expansión de abreviaturas y corrección ortográfica contra el vocabulario) |
| `dialogo.py` | Gestor local de diálogo: memoria de conversación (nombre, último tema, carrera consultada), reglas rápidas y sugerencias de seguimiento |
| `entrenar.py` | Compara 4 algoritmos + baseline (validación cruzada solo con entrenamiento), calibra el umbral, evalúa al final en prueba y prueba ciega, y guarda el modelo |
| `entrenamiento_modelo.ipynb` | Ciclo de vida documentado (CSV -> limpieza -> TF-IDF -> comparativa -> matrices -> umbral) |
| `modelo/` | `modelo.pkl`, `vectorizador.pkl`, `config.json` (umbral), `respuestas.json`, `vocabulario.json`, `comparativa.csv`, `evaluacion_final.json`, matrices `cm_*.png`, `umbral.png`, `errores_*.csv` |
| `probar_modelo.py` | Prueba rápida por consola (`--chat` para modo interactivo) |
| `app.py` | Interfaz de chat en Streamlit con historial de conversaciones, fuentes oficiales y fallback por umbral de confianza |
| `.streamlit/config.toml` | Tema claro de la interfaz |

## Ejecución paso a paso
```bash
git clone <URL_DEL_REPO>
cd <carpeta_del_repo>
python -m venv .venv
source .venv/bin/activate        # Windows CMD/PowerShell: .venv\Scripts\activate
pip install -r requirements.txt
python generar_corpus.py        # (opcional) regenera el CSV y vocabulario.json
python entrenar.py              # entrena, compara y guarda modelo/*.pkl
python probar_modelo.py         # (opcional) prueba rápida en consola
streamlit run app.py            # abre el chat en http://localhost:8501