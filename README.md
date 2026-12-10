# Simulateur de productivite des puits de schiste (MLOps)
#API
python -m uvicorn api.main:app --port 8000 --env-file .env

#site

.venv\Scripts\activate.bat
python -m flask --app web.app run --port 5001





















Donnees : Kaggle, "Shale Wells Dataset" (506 puits, cible EUR). Verifier la licence sur la page Kaggle.

## Installation (PowerShell, dans ce dossier)
    python -m venv .venv ; .venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    Copy-Item .env.example .env        # changez API_KEY
    python src/train.py                # cree models/model.pkl

## Lancement (2 terminaux, environnement active)
    # Terminal 1 : l'API (port 8000)
    uvicorn api.main:app --port 8000 --env-file .env
    # Terminal 2 : le site (port 5001)
    flask --app web/app run --port 5001
Ouvrir http://localhost:5001 . Documentation de l'API : http://localhost:8000/docs

## Contrat
POST /v1/predict, en-tete X-API-Key, 14 champs numeriques bornes par le jeu de donnees.
Reponse : eur, bas, haut (intervalle a 80 %), niveau, effets, version_modele, id_requete.

## Resultats (validation croisee par groupes de secteurs)
R2 0.88, erreur moyenne 0.73, intervalle a 80 % calibre (couverture 0.80).

## Limites
Donnees de gaz de schiste (506 puits), pas de pays precis : modele de demonstration.
"Effets" = effet isole de chaque facteur, pas des valeurs SHAP.

## Exploration de scénarios
L'onglet « Laboratoire » compare, pour les six facteurs les plus influents, les prédictions aux 10e et 90e percentiles observés. Un clic applique une variante au simulateur pour poursuivre l'exploration.
Ces variations isolent un seul facteur à la fois : elles décrivent le comportement du modèle et ne démontrent pas de lien causal ni ne constituent une recommandation d'ingénierie.
Les variantes sont évaluées en lot pour limiter les appels au modèle pendant l'utilisation des curseurs.

## Pipeline complet (ordre des TP)
    pytest -q                          # tests
    python src/train.py                # entrainement + MLflow (mlruns/) + SHAP (models/shap.png)
    mlflow ui --backend-store-uri mlruns      # http://localhost:5000
    dvc init ; dvc add data/Chapter2_Shale_Gas_Wells_DataSet.csv ; dvc repro   # donnees + pipeline
    docker compose up --build          # API 8000 + site 5001 (apres train.py)
    kubectl apply -f k8s/deploiement.yaml     # optionnel, apres : docker build -t puits-ia:1.0 .
CI : .github/workflows/ci.yml (tests + build Docker a chaque push).
