"""API (meme esprit que le TP10) : cle X-API-Key, CORS lu dans .env, bornes Pydantic, id_requete."""
import logging
import os
import secrets
import time
import uuid

from fastapi import Depends, FastAPI, HTTPException, Security
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import APIKeyHeader
from pydantic import ConfigDict, Field, create_model

from src.predictor import Predictor

CLE_API = os.environ["API_KEY"]
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
journal = logging.getLogger("puits-api")
P = Predictor("models/model.pkl")
app = FastAPI(title="API de productivite des puits", version=P.version)

ORIGINES = [o.strip() for o in os.getenv("ORIGINES_WEB", "").split(",") if o.strip()]
app.add_middleware(CORSMiddleware, allow_origins=ORIGINES, allow_methods=["GET", "POST"],
                   allow_headers=["Content-Type", "X-API-Key"])
journal.info("origines web autorisees (CORS) : %s", ORIGINES or "AUCUNE")

# Les bornes sont celles du jeu d'entrainement : un modele a arbres ne sait pas extrapoler.
Puits = create_model("Puits", __config__=ConfigDict(extra="forbid"),
                     **{f["name"]: (float, Field(ge=f["min"], le=f["max"])) for f in P.fields})
schema_cle = APIKeyHeader(name="X-API-Key", auto_error=False)


def verifier_cle(cle: str | None = Security(schema_cle)):
    if not cle or not secrets.compare_digest(cle, CLE_API):
        raise HTTPException(status_code=401, detail="cle d'API absente ou invalide")


@app.get("/health")
def health():
    return {"statut": "ok", "version_modele": P.version}


@app.get("/v1/model-info", dependencies=[Depends(verifier_cle)])
def model_info():
    return P.info()


@app.post("/v1/predict", dependencies=[Depends(verifier_cle)])
def predict(puits: Puits):
    debut = time.perf_counter()
    res = P.predict(puits.model_dump())
    rid = uuid.uuid4().hex[:8]
    journal.info("prediction id=%s version=%s eur=%.2f duree_ms=%.1f", rid, P.version,
                 res["eur"], (time.perf_counter() - debut) * 1000)
    return {**res, "version_modele": P.version, "id_requete": rid}

from pathlib import Path
from fastapi import Request
from fastapi.responses import HTMLResponse, JSONResponse
from jinja2 import Environment, FileSystemLoader
from pydantic import ValidationError

env = Environment(
    loader=FileSystemLoader(Path(__file__).resolve().parent.parent / "web" / "templates"),
    autoescape=True,
)
HISTORIQUE = []


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def accueil():
    return env.get_template("index.html").render(info=P.info(), erreur=None)


@app.post("/predict", include_in_schema=False)
async def predict_web(request: Request):
    try:
        puits = Puits(**await request.json())
    except (ValidationError, ValueError, TypeError):
        return JSONResponse({"erreur": "Valeurs hors des plages du jeu de données."}, status_code=502)
    return predict(puits)


@app.api_route("/historique", methods=["GET", "POST"], include_in_schema=False)
async def historique(request: Request):
    if request.method == "POST":
        d = await request.json()
        HISTORIQUE.insert(0, {"date": time.strftime("%Y-%m-%d %H:%M:%S"),
                              "eur": d["eur"], "niveau": d["niveau"], "ref": d["id_requete"]})
        del HISTORIQUE[8:]
    return HISTORIQUE