"""Entrena y compara dos algoritmos (misma vectorización, mismo split, misma evaluación)."""
import joblib, pandas as pd, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.svm import LinearSVC
from sklearn.calibration import CalibratedClassifierCV
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix, ConfusionMatrixDisplay, f1_score
from preprocesamiento import limpiar_texto

SEED = 42
df = pd.read_csv("data/corpus_upq.csv")
df["texto_limpio"] = df["texto"].apply(limpiar_texto)

X_tr, X_te, y_tr, y_te = train_test_split(
    df["texto_limpio"], df["intencion"], test_size=0.2, stratify=df["intencion"], random_state=SEED)

vec = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
Xtr, Xte = vec.fit_transform(X_tr), vec.transform(X_te)

modelos = {
    "SVM lineal (calibrado)": CalibratedClassifierCV(LinearSVC(C=1.0), cv=3),
    "Regresión Logística": LogisticRegression(C=10, max_iter=2000),
}
resultados = {}
for nombre, m in modelos.items():
    m.fit(Xtr, y_tr)
    pred = m.predict(Xte)
    f1 = f1_score(y_te, pred, average="macro")
    cv = cross_val_score(m, vec.transform(df["texto_limpio"]), df["intencion"],
                         cv=StratifiedKFold(5, shuffle=True, random_state=SEED), scoring="f1_macro").mean()
    resultados[nombre] = (f1, cv)
    print(f"\n=== {nombre} ===\nF1 macro (test): {f1:.3f} | F1 macro (CV 5 folds): {cv:.3f}")
    print(classification_report(y_te, pred, zero_division=0))
    fig, ax = plt.subplots(figsize=(9, 8))
    ConfusionMatrixDisplay(confusion_matrix(y_te, pred, labels=m.classes_), display_labels=m.classes_
                           ).plot(ax=ax, xticks_rotation=60, colorbar=False)
    ax.set_title(nombre); plt.tight_layout()
    plt.savefig(f"modelo/cm_{nombre.split()[0].lower()}.png", dpi=110); plt.close()

mejor = max(resultados, key=lambda k: resultados[k][1])  # criterio: F1 macro en validación cruzada
print("\nModelo seleccionado:", mejor)
# Reentrena con TODO el corpus para producción
vec_final = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
Xall = vec_final.fit_transform(df["texto_limpio"])
final = modelos[mejor].fit(Xall, df["intencion"])
joblib.dump(final, "modelo/modelo.pkl"); joblib.dump(vec_final, "modelo/vectorizador.pkl")
print("Guardados modelo/modelo.pkl y modelo/vectorizador.pkl")
