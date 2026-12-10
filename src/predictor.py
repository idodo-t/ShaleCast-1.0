"""Logique de prediction partagee par l'API (et testable seule)."""
import joblib
import numpy as np
import pandas as pd


class Predictor:
    def __init__(self, chemin):
        self.b = joblib.load(chemin)
        self.fields, self.version = self.b["fields"], self.b["version"]
        self.names = [f["name"] for f in self.fields]

    def _eur(self, X, cle="median"):
        return float(np.exp(self.b[cle].predict(X)[0]))

    def _eurs(self, X, cle="median"):
        return np.exp(self.b[cle].predict(X))

    def info(self):
        return dict(version=self.version, fields=self.fields, metrics=self.b["metrics"],
                    eur_min=self.b["eur_min"], eur_max=self.b["eur_max"])

    def predict(self, d):
        X = pd.DataFrame([d])[self.names].astype(float)
        # Évalue toutes les variantes dans un seul appel au modèle : le simulateur
        # affiche les leviers de chaque prédiction, donc les appels unitaires coûtaient
        # jusqu'à 2 × le nombre de variables à chaque déplacement de curseur.
        variantes = []
        for f in self.fields:
            for valeur in (f["p10"], f["p90"]):
                ligne = X.copy()
                ligne[f["name"]] = valeur
                variantes.append(ligne)
        matrice = pd.concat([X, *variantes], ignore_index=True)
        scores = self._eurs(matrice)
        eur = float(scores[0])
        k = self.b["metrics"]["elargissement"]   # calibre sur les predictions de validation
        bas = eur - k * max(eur - self._eur(X, "low"), 0)
        haut = eur + k * max(self._eur(X, "high") - eur, 0)
        effets = []
        for i, f in enumerate(self.fields):
            bas_var, haut_var = scores[1 + i * 2:3 + i * 2]
            effets.append(dict(name=f["name"], label=f["label"],
                               valeur_basse=f["p10"], valeur_haute=f["p90"],
                               eur_bas=round(float(bas_var), 2), eur_haut=round(float(haut_var), 2),
                               effet=round(float(haut_var - bas_var), 2)))
        effets.sort(key=lambda e: -abs(e["effet"]))
        q = self.b["q"]
        niveau = "eleve" if eur >= q[1] else "moyen" if eur >= q[0] else "faible"
        return dict(eur=round(eur, 2), bas=round(bas, 2), haut=round(haut, 2),
                    niveau=niveau, effets=effets[:6])
