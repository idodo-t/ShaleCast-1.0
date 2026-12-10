"""Site Flask : il n'a PAS de modele, il appelle l'API (comme le site Django du TP10)."""
import os
import sqlite3
from contextlib import closing
from pathlib import Path

import requests
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

load_dotenv(Path(__file__).resolve().parent.parent / ".env")
API_URL = os.getenv("API_URL", "http://localhost:8000")
ENTETE = {"X-API-Key": os.environ["API_KEY"]}
DB = Path(__file__).with_name("historique.db")
MESSAGES = {401: "Application non autorisée.", 422: "Valeurs hors des plages du jeu de données.",
            429: "Trop de demandes, patientez une minute."}
app = Flask(__name__)


def base():
    c = sqlite3.connect(DB)
    c.execute("create table if not exists h(date text default current_timestamp, "
              "eur real, niveau text, ref text)")
    return c


@app.get("/")
def accueil():
    try:
        r = requests.get(f"{API_URL}/v1/model-info", headers=ENTETE, timeout=5)
        r.raise_for_status()
        info, erreur = r.json(), None
    except requests.RequestException:
        info, erreur = None, "Service de prédiction indisponible. Lancez l'API (port 8000)."
    return render_template("index.html", info=info, erreur=erreur)


@app.post("/predict")
def predict():
    try:
        r = requests.post(f"{API_URL}/v1/predict", json=request.get_json(), headers=ENTETE, timeout=5)
    except requests.RequestException:
        return jsonify(erreur="Service de prédiction indisponible, réessayez."), 503
    if r.status_code != 200:
        return jsonify(erreur=MESSAGES.get(r.status_code, f"Erreur du service ({r.status_code}).")), 502
    return jsonify(r.json())


@app.route("/historique", methods=["GET", "POST"])
def historique():
    with closing(base()) as c:
        if request.method == "POST":
            d = request.get_json()
            c.execute("insert into h(eur, niveau, ref) values (?,?,?)",
                      (d["eur"], d["niveau"], d["id_requete"]))
            c.commit()
        lignes = c.execute("select date, eur, niveau, ref from h order by rowid desc limit 8").fetchall()
    return jsonify([dict(date=a, eur=b, niveau=n, ref=r) for a, b, n, r in lignes])
