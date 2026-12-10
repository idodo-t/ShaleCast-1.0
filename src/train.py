"""Entrainement : cible en log, validation par groupes, intervalle 80 %. Usage : python src/train.py"""
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import GroupKFold, cross_val_predict

ROOT = Path(__file__).resolve().parent.parent
LABELS = {
    "stage_spacing": "Espacement des étages", "bbl_ft": "Fluide (bbl/ft)",
    "well_spacing": "Espacement entre puits", "dip": "Pendage présent",
    "thickness": "Épaisseur de la formation", "lateral_length": "Longueur latérale",
    "injection_rate": "Débit d'injection", "porosity": "Porosité", "isip": "ISIP",
    "water_saturation": "Saturation en eau", "percentage_of_lg": "Pourcentage de LG",
    "pressure_gradient": "Gradient de pression", "proppant_loading": "Charge de proppant",
    "new_design": "Design moderne (New design)"}
RESERVOIR = {"dip", "thickness", "porosity", "isip", "water_saturation",
             "percentage_of_lg", "pressure_gradient"}

df = pd.read_csv(ROOT / "data" / "Chapter2_Shale_Gas_Wells_DataSet.csv")
df = df.rename(columns=lambda c: c.lower().replace("%", "percentage").replace("/", "_").replace(" ", "_"))
df["new_design"] = (df.pop("category") == "New_Design").astype(int)
y = df.pop("eur")
X = df
geo = ["thickness", "porosity", "water_saturation", "isip", "pressure_gradient", "dip"]
groupes = X.groupby(geo).ngroup()          # puits d'un meme secteur : jamais separes entre train et test

fields = []
for c in X.columns:
    s = X[c]
    binaire = set(s.unique()) <= {0, 1}
    pas = 1 if pd.api.types.is_integer_dtype(s) else (0.01 if c == "pressure_gradient" else 0.1)
    defaut = float(s.median())
    fields.append(dict(name=c, label=LABELS[c], group="reservoir" if c in RESERVOIR else "conception",
                       min=float(s.min()), max=float(s.max()), step=pas,
                       default=round(defaut) if pas == 1 else defaut, binary=binaire,
                       p10=float(s.min() if binaire else s.quantile(.1)),
                       p90=float(s.max() if binaire else s.quantile(.9))))


def gb(**k):
    return GradientBoostingRegressor(n_estimators=400, learning_rate=0.03, max_depth=3,
                                     subsample=0.7, random_state=0, **k)


modeles = {"median": gb(), "low": gb(loss="quantile", alpha=0.1), "high": gb(loss="quantile", alpha=0.9)}
ylog = np.log(y)
oof = {k: np.exp(cross_val_predict(m, X, ylog, cv=GroupKFold(5), groups=groupes))
       for k, m in modeles.items()}
med = oof["median"]
for k in np.arange(1.0, 3.01, 0.05):       # elargit l'intervalle jusqu'a une couverture reelle de 80 %
    cov = ((y >= med - k * (med - oof["low"])) & (y <= med + k * (oof["high"] - med))).mean()
    if cov >= 0.80:
        break
metrics = dict(r2=round(r2_score(y, oof["median"]), 3),
               mae=round(mean_absolute_error(y, oof["median"]), 2),
               couverture_80=round(float(cov), 3), elargissement=round(float(k), 2),
               n_puits=len(y))
for m in modeles.values():
    m.fit(X, ylog)
(ROOT / "models").mkdir(exist_ok=True)
joblib.dump(dict(**modeles, fields=fields, metrics=metrics, version="1.0.0",
                 q=[float(y.quantile(.25)), float(y.quantile(.75))],
                 eur_min=float(y.min()), eur_max=float(y.max())), ROOT / "models" / "model.pkl")
(ROOT / "models" / "metrics.json").write_text(json.dumps(metrics, indent=2))
print(metrics)

# --- MLflow (TP2) : parametres, metriques, modele ; ignore si mlflow n'est pas installe ---
try:
    import mlflow
    mlflow.set_tracking_uri("sqlite:///mlflow.db")
    mlflow.set_experiment("puits-ia")
    with mlflow.start_run(run_name="gb-log-quantiles"):
        mlflow.log_params(dict(n_estimators=400, learning_rate=0.03, max_depth=3, subsample=0.7,
                               cible="log(EUR)", validation="GroupKFold(5)"))
        mlflow.log_metrics({k: v for k, v in metrics.items()})
        mlflow.log_artifact(str(ROOT / "models" / "metrics.json"))
except ImportError:
    print("mlflow absent : suivi des experiences ignore")

# --- SHAP (TP7) : importance globale + graphique ; ignore si shap n'est pas installe ---
try:
    import shap
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    sv = shap.TreeExplainer(modeles["median"]).shap_values(X)
    shap.summary_plot(sv, X, show=False)
    plt.tight_layout()
    plt.savefig(ROOT / "models" / "shap.png", dpi=150)
    imp = pd.Series(np.abs(sv).mean(0), X.columns).sort_values(ascending=False)
    (ROOT / "models" / "shap_importance.json").write_text(json.dumps(imp.round(4).to_dict(), indent=2))
    print("SHAP : models/shap.png")
except ImportError:
    print("shap absent : explication SHAP ignoree")
