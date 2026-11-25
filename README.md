# Asistente virtual UPQ – Tarea Especial 2
Chatbot de preguntas frecuentes de la Universidad Politécnica de Querétaro con **aprendizaje supervisado local**
(TF-IDF + SVM lineal / Regresión Logística). 
Sin APIs ni servicios en la nube.

**Integrantes:**
Axel Giovanni Romo Espinoza

## Estructura
- `data/corpus_upq.csv` – corpus (texto, intencion, respuesta): 13 intenciones × 20+ variantes
- `generar_corpus.py` – genera el CSV (edita aquí las respuestas oficiales)
- `preprocesamiento.py` – limpieza de texto
- `entrenar.py` – entrena y compara los 2 algoritmos, guarda `modelo/modelo.pkl` y `modelo/vectorizador.pkl`
- `entrenamiento_modelo.ipynb` – ciclo de vida documentado con matrices de confusión y F1
- `app.py` – interfaz tipo "UPQ Assistant" en Streamlit (sidebar fija, panel de conversaciones, tarjetas, modal "Acerca de") con fallback por umbral (0.45)
- `assets/logo_upq.png` – (opcional) logo de la UPQ; si existe, la app lo muestra en la barra lateral

## Ejecución paso a paso
```bash
git clone <URL_DEL_REPO> && cd <carpeta>
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python generar_corpus.py        # (opcional) regenera el CSV
python entrenar.py              # entrena y guarda los .pkl
streamlit run app.py            # abre el chat en http://localhost:8501
```
Para el notebook: `jupyter notebook entrenamiento_modelo.ipynb`

## Fallback
Si la probabilidad máxima del clasificador es menor a `UMBRAL` (0.45) el bot pide reformular la pregunta.
- `.streamlit/config.toml` – tema claro y rojo institucional (necesario para que la interfaz se vea bien)
