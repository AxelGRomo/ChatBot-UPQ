# UPQ Assistant – Tarea Especial 2/2 (FIA 215)

Asistente virtual de preguntas frecuentes de la **Universidad Politécnica de Querétaro** con **aprendizaje supervisado local**:
TF-IDF (n-gramas de caracteres) + Regresión Logística, comparada contra SVM lineal, Naive Bayes y KNN.
No usa APIs comerciales ni servicios en la nube.

**Integrantes:** (agregar nombres)

## Estructura
| Archivo | Para qué sirve |
|---|---|
| `data/corpus_upq.csv` | Corpus: `texto`, `intencion`, `respuesta` (18 intenciones + `fuera_de_tema`, 21 a 43 variantes c/u) |
| `data/prueba_ciega.csv` | Frases que nunca se usan para entrenar; solo para medir |
| `generar_corpus.py` | Genera el CSV (aquí se editan frases y respuestas) |
| `preprocesamiento.py` | Limpieza de texto |
| `entrenar.py` | Compara 4 algoritmos + baseline (validación cruzada solo con entrenamiento), calibra el umbral, evalúa al final en prueba y prueba ciega, y guarda el modelo |
| `entrenamiento_modelo.ipynb` | Ciclo de vida documentado (CSV → limpieza → TF-IDF → comparativa → matrices → umbral) |
| `modelo/` | `modelo.pkl`, `vectorizador.pkl`, `config.json` (umbral), `respuestas.json`, `comparativa.csv`, `evaluacion_final.json`, matrices `cm_*.png`, `umbral.png`, `errores_*.csv` |
| `probar_modelo.py` | Prueba rápida por consola (`--chat` para modo interactivo) |
| `app.py` | Interfaz de chat en Streamlit con fallback por umbral de confianza |
| `.streamlit/config.toml` | Tema claro de la interfaz |

## Ejecución paso a paso
```bash
git clone <URL_DEL_REPO>
cd <carpeta_del_repo>
python -m venv venv
source venv/bin/activate        # Windows CMD: venv\Scripts\activate
pip install -r requirements.txt
python generar_corpus.py        # (opcional) regenera el CSV
python entrenar.py              # entrena, compara y guarda modelo/*.pkl
python probar_modelo.py         # (opcional) prueba rápida
streamlit run app.py            # abre el chat en http://localhost:8501
```
Notebook: `jupyter notebook entrenamiento_modelo.ipynb`

## Cómo funciona
1. La pregunta se limpia (minúsculas, sin acentos ni signos).
2. TF-IDF la convierte en un vector numérico.
3. El clasificador devuelve una probabilidad por intención.
4. **Fallback:** si la intención ganadora es `fuera_de_tema` o su probabilidad es menor al umbral (`modelo/config.json`, calibrado en `entrenar.py`), el chat pide reformular la pregunta. Si no, responde con la respuesta de la columna `respuesta`.

## Evaluación (protocolo sin contaminación)
1. El corpus se divide en entrenamiento (80 %) y prueba (20 %).
2. La validación cruzada 5×3 (F1 macro) se hace **solo** con el entrenamiento y sirve para elegir el algoritmo.
3. El umbral de confianza se calibra con probabilidades fuera de muestra del entrenamiento.
4. La prueba del 20 % y la prueba ciega se evalúan una sola vez, al final.
5. El modelo de producción se reentrena con todo el corpus.

Resultados, matrices de confusión y tablas de errores en `modelo/` y en el notebook.

## Separación de responsabilidades
`app.py` solo carga `modelo.pkl`, `vectorizador.pkl`, `config.json` y `respuestas.json` (generados por `entrenar.py`), recibe el mensaje, aplica el fallback y devuelve la respuesta. Usa la misma función `limpiar_texto` de `preprocesamiento.py` que el entrenamiento. No entrena ni lee el corpus.
