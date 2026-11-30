"""Prueba rápida del modelo guardado con la prueba ciega + preguntas escritas a mano.

Uso:  python probar_modelo.py            (resumen)
      python probar_modelo.py --chat     (modo consola: escribe preguntas y ve la predicción)
"""
import json
import sys

import joblib
import pandas as pd
from sklearn.metrics import classification_report
from preprocesamiento import limpiar_texto

modelo = joblib.load("modelo/modelo.pkl")
vec = joblib.load("modelo/vectorizador.pkl")
umbral = json.load(open("modelo/config.json", encoding="utf-8"))["umbral"]

def predecir(texto):
    p = modelo.predict_proba(vec.transform([limpiar_texto(texto)]))[0]
    i = p.argmax()
    intencion, conf = modelo.classes_[i], float(p[i])
    if intencion == "fuera_de_tema" or conf < umbral:
        return "FALLBACK", conf
    return intencion, conf

if "--chat" in sys.argv:
    print(f"Umbral = {umbral}. Escribe 'salir' para terminar.")
    while (q := input("> ").strip()).lower() != "salir":
        print("  ->", *predecir(q))
    sys.exit()

ciega = pd.read_csv("data/prueba_ciega.csv")
ciega["pred"], ciega["conf"] = zip(*ciega["texto"].map(predecir))
ciega["esperado"] = ciega["intencion"].replace("fuera_de_tema", "FALLBACK")
print(f"Aciertos en prueba ciega: {(ciega['pred'] == ciega['esperado']).mean():.1%} ({len(ciega)} frases)\n")
print(classification_report(ciega["esperado"], ciega["pred"], zero_division=0))
fallos = ciega[ciega["pred"] != ciega["esperado"]]
print("Fallos:\n", fallos[["texto", "esperado", "pred", "conf"]].round(2).to_string(index=False))

print("\nPreguntas extra (mayúsculas, faltas, signos, mezcla):")
for q in ["HOLA!!!", "cuanto cuesta la inscri", "ocupo beca q hago", "¿¿dónde queda la UPQ??", "hola, cuánto cuesta y hay becas",
          "asdfgh", "", "   ", "quiero saber de la carrera de datos", "me recomiendas una pizzeria"]:
    print(f"  {q!r:45s} -> {predecir(q)}")
