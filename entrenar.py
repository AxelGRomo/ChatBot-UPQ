"""Entrena, compara, selecciona y evalúa el modelo con un protocolo sin contaminación.

Protocolo
  1. El corpus se separa en ENTRENAMIENTO (80 %) y PRUEBA (20 %). La prueba no se toca hasta el final.
  2. Validación cruzada SOLO con los datos de entrenamiento -> se compara y se elige el algoritmo.
  3. El umbral de confianza se calibra con probabilidades "fuera de muestra" (validación cruzada) del
     conjunto de entrenamiento: no usa ni la prueba ni la prueba ciega.
  4. Evaluación final (una sola vez): prueba 20 % y prueba ciega (data/prueba_ciega.csv).
  5. El modelo de producción se reentrena con todo el corpus.

Salidas en modelo/: modelo.pkl, vectorizador.pkl, config.json, respuestas.json, comparativa.csv,
evaluacion_final.json, matrices de confusión (cm_*.png), errores_*.csv y umbral.png
"""
import json
import joblib
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.calibration import CalibratedClassifierCV
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (ConfusionMatrixDisplay, accuracy_score, classification_report,
                             confusion_matrix, f1_score)
from sklearn.model_selection import (RepeatedStratifiedKFold, StratifiedKFold, cross_val_predict,
                                     cross_validate, train_test_split)
from sklearn.naive_bayes import MultinomialNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC
from preprocesamiento import limpiar_texto

SEED = 42
OOD = "fuera_de_tema"

# ------------------------------------------------------------------ 1. datos y partición
raw = pd.read_csv("data/corpus_upq.csv")
respuestas = raw.drop_duplicates("intencion").set_index("intencion")["respuesta"].to_dict()
df = raw.copy()
df["texto_limpio"] = df["texto"].apply(limpiar_texto)
df = df.drop_duplicates("texto_limpio")
ciega = pd.read_csv("data/prueba_ciega.csv")
ciega["texto_limpio"] = ciega["texto"].apply(limpiar_texto)
df = df[~df["texto_limpio"].isin(set(ciega["texto_limpio"]))]      # la prueba ciega nunca se entrena
etiquetas = sorted(df["intencion"].unique())
print(f"Corpus: {len(df)} frases, {len(etiquetas)} intenciones | Prueba ciega: {len(ciega)} frases")

X_tr, X_te, y_tr, y_te = train_test_split(df["texto_limpio"], df["intencion"], test_size=0.2,
                                          stratify=df["intencion"], random_state=SEED)
print(f"Entrenamiento: {len(X_tr)} | Prueba: {len(X_te)}")

# ------------------------------------------------------------------ 2. modelos (misma vectorización TF-IDF)
def pipe(clf):
    # TF-IDF sobre n-gramas de caracteres (2 a 5): tolera faltas de ortografía y variaciones de escritura
    return Pipeline([("tfidf", TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), sublinear_tf=True)), ("clf", clf)])

MODELOS = {
    "SVM lineal (calibrado)": lambda: pipe(CalibratedClassifierCV(LinearSVC(C=3.0), cv=3)),
    "Regresión Logística": lambda: pipe(LogisticRegression(C=30, max_iter=3000)),
    "Naive Bayes": lambda: pipe(MultinomialNB(alpha=0.1)),
    "KNN (k=5, coseno)": lambda: pipe(KNeighborsClassifier(n_neighbors=5, metric="cosine", weights="distance")),
    "Baseline (clase más frecuente)": lambda: pipe(DummyClassifier(strategy="most_frequent")),
}

# ------------------------------------------------------------------ 3. validación cruzada (solo entrenamiento)
cv_rep = RepeatedStratifiedKFold(n_splits=5, n_repeats=3, random_state=SEED)
cv_oof = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
filas = []
for nombre, fabrica in MODELOS.items():
    r = cross_validate(fabrica(), X_tr, y_tr, cv=cv_rep, scoring=["f1_macro", "accuracy"])
    filas.append({"modelo": nombre, "F1 CV (media)": r["test_f1_macro"].mean(), "F1 CV (desv)": r["test_f1_macro"].std(),
                  "Accuracy CV (media)": r["test_accuracy"].mean()})
    print(f"{nombre:32s} F1 CV {r['test_f1_macro'].mean():.3f} ± {r['test_f1_macro'].std():.3f}")
    if nombre.startswith("Baseline"):
        continue
    oof = cross_val_predict(fabrica(), X_tr, y_tr, cv=cv_oof)          # predicciones fuera de muestra
    fig, ax = plt.subplots(figsize=(11, 10))
    ConfusionMatrixDisplay(confusion_matrix(y_tr, oof, labels=etiquetas), display_labels=etiquetas).plot(
        ax=ax, xticks_rotation=60, colorbar=False)
    ax.set_title(f"Matriz de confusión (validación cruzada, entrenamiento) – {nombre}")
    plt.tight_layout()
    plt.savefig(f"modelo/cm_cv_{limpiar_texto(nombre.split()[0])}.png", dpi=110)
    plt.close()
tabla = pd.DataFrame(filas).round(3)
tabla.to_csv("modelo/comparativa.csv", index=False)

# ------------------------------------------------------------------ 4. selección (solo con la validación cruzada)
cand = tabla[~tabla["modelo"].str.startswith("Baseline")].sort_values("F1 CV (media)", ascending=False)
mejor = cand.iloc[0]["modelo"]
print("\nModelo seleccionado (mayor F1 CV en entrenamiento):", mejor)

# ------------------------------------------------------------------ 5. umbral con probabilidades fuera de muestra
proba_oof = cross_val_predict(MODELOS[mejor](), X_tr, y_tr, cv=cv_oof, method="predict_proba")
clases = np.array(etiquetas)
pred, conf, real = clases[proba_oof.argmax(1)], proba_oof.max(1), y_tr.values
valida = real != OOD
filas_u = []
for t in np.round(np.arange(0.20, 0.81, 0.05), 2):
    responde = (conf >= t) & (pred != OOD)
    correcta = np.where(valida, responde & (pred == real), ~responde)
    acierto_validas = (responde & (pred == real))[valida].mean()          # preguntas de la UPQ bien respondidas
    rechazo_ajenas = (~responde)[~valida].mean()                          # preguntas ajenas correctamente rechazadas
    filas_u.append({"umbral": t, "decisiones_correctas": correcta.mean(), "cobertura_validas": responde[valida].mean(),
                    "precision_respondidas": (pred[responde] == real[responde]).mean() if responde.any() else np.nan,
                    "fuera_de_tema_aceptado": responde[~valida].mean(),
                    "decision_balanceada": (acierto_validas + rechazo_ajenas) / 2})
tu = pd.DataFrame(filas_u).round(3)
print("\nCalibración del umbral (validación cruzada sobre entrenamiento):\n", tu.to_string(index=False))
# Criterio: decisión balanceada (promedio de "responder bien lo válido" y "rechazar lo ajeno"), para que el umbral
# no se ajuste solo a la clase mayoritaria. Desempate: menos preguntas ajenas aceptadas.
empatados = tu[tu["decision_balanceada"] >= tu["decision_balanceada"].max() - 1e-9]
umbral = float(empatados.sort_values(["fuera_de_tema_aceptado", "cobertura_validas"], ascending=[True, False]).iloc[0]["umbral"])
print("Umbral elegido:", umbral)
fig, ax = plt.subplots(figsize=(7, 4))
for col in ["decision_balanceada", "cobertura_validas", "precision_respondidas", "fuera_de_tema_aceptado"]:
    ax.plot(tu["umbral"], tu[col], marker="o", label=col)
ax.axvline(umbral, color="gray", ls="--"); ax.set_xlabel("umbral de confianza"); ax.legend(fontsize=8); ax.grid(alpha=.3)
plt.tight_layout(); plt.savefig("modelo/umbral.png", dpi=110); plt.close()

# ------------------------------------------------------------------ 6. evaluación final (una sola vez)
modelo_ev = MODELOS[mejor]().fit(X_tr, y_tr)
resumen = {"modelo": mejor, "umbral": umbral}
for nombre_set, X, y in [("prueba_20", X_te, y_te), ("prueba_ciega", ciega["texto_limpio"], ciega["intencion"])]:
    proba = modelo_ev.predict_proba(X)
    p = modelo_ev.classes_[proba.argmax(1)]
    c = proba.max(1)
    f1 = f1_score(y, p, average="macro"); acc = accuracy_score(y, p)
    esperado = np.where(y.values == OOD, "FALLBACK", y.values)
    final = np.where((p == OOD) | (c < umbral), "FALLBACK", p)
    acc_sistema = float((final == esperado).mean())
    resumen[nombre_set] = {"F1_macro": round(f1, 3), "accuracy": round(acc, 3), "accuracy_con_fallback": round(acc_sistema, 3), "n": int(len(y))}
    print(f"\n=== EVALUACIÓN FINAL – {nombre_set} (n={len(y)}) ===  F1 macro {f1:.3f} | accuracy {acc:.3f} | accuracy con fallback {acc_sistema:.3f}")
    print(classification_report(y, p, zero_division=0))
    fig, ax = plt.subplots(figsize=(11, 10))
    ConfusionMatrixDisplay(confusion_matrix(y, p, labels=etiquetas), display_labels=etiquetas).plot(ax=ax, xticks_rotation=60, colorbar=False)
    ax.set_title(f"Matriz de confusión final – {mejor} – {nombre_set}")
    plt.tight_layout(); plt.savefig(f"modelo/cm_final_{nombre_set}.png", dpi=110); plt.close()
    res = pd.DataFrame({"texto": X.values, "real": y.values, "pred": p, "confianza": c.round(2)})
    err = res[res["real"] != res["pred"]]
    err.to_csv(f"modelo/errores_{nombre_set}.csv", index=False)
    print(f"Errores: {len(err)} de {len(res)}"); print(err.to_string(index=False))
json.dump(resumen, open("modelo/evaluacion_final.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)

# ------------------------------------------------------------------ 7. modelo de producción (todo el corpus) y guardado
final_modelo = MODELOS[mejor]().fit(df["texto_limpio"], df["intencion"])
joblib.dump(final_modelo.named_steps["clf"], "modelo/modelo.pkl")
joblib.dump(final_modelo.named_steps["tfidf"], "modelo/vectorizador.pkl")
json.dump({"umbral": umbral, "modelo": mejor}, open("modelo/config.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
json.dump(respuestas, open("modelo/respuestas.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("\nGuardados modelo.pkl, vectorizador.pkl, config.json y respuestas.json en modelo/")
