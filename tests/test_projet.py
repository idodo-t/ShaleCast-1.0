import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("API_KEY", "test")
from src.predictor import Predictor  # noqa: E402

P = Predictor(ROOT / "models" / "model.pkl")
DEFAUT = {f["name"]: f["default"] for f in P.fields}


def test_intervalle_encadre_la_prediction():
    r = P.predict(DEFAUT)
    assert r["bas"] <= r["eur"] <= r["haut"]
    assert r["niveau"] in {"faible", "moyen", "eleve"}


def test_plus_de_proppant_et_de_longueur_donne_plus_de_production():
    fort = dict(DEFAUT, lateral_length=11000, proppant_loading=3100)
    assert P.predict(fort)["eur"] > P.predict(DEFAUT)["eur"]


def test_qualite_du_modele():
    m = P.b["metrics"]
    assert m["r2"] > 0.8 and 0.7 <= m["couverture_80"] <= 0.9


def test_site_flask_avec_api_simulee(monkeypatch):
    import requests

    class Rep:
        def __init__(self, j, c=200):
            self.j, self.status_code = j, c
        def json(self):
            return self.j
        def raise_for_status(self):
            pass
    monkeypatch.setattr(requests, "get", lambda *a, **k: Rep(P.info()))
    monkeypatch.setattr(requests, "post", lambda *a, **k: Rep(dict(P.predict(k["json"]), id_requete="t1")))
    sys.path.insert(0, str(ROOT / "web"))
    import app as site
    site.DB = ROOT / "web" / "test.db"
    c = site.app.test_client()
    assert c.get("/").status_code == 200
    assert c.post("/predict", json=DEFAUT).json["eur"] > 0
    site.DB.unlink(missing_ok=True)
