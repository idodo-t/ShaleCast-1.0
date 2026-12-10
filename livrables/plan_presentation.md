# Présentation de soutenance — Simulateur intelligent de puits

**Format visé :** 12 diapositives, 10–15 minutes.  
**Auteur :** [Nom] · **EMSI — Rabat** · **Professeur : Prof. H. NACIRI**  
**Cycle :** Ingénieur d’État en Intelligence Artificielle et Data Science · **Module :** Déploiement d’Applications Intelligentes · **Année :** 2026–2027

## 1 — Titre
**Simulateur intelligent d’estimation de la récupération ultime des puits de gaz de schiste**  
École Marocaine des Sciences de l’Ingénieur (EMSI) — Rabat · Cycle d’Ingénieur d’État IA & Data Science  
Module : Déploiement d’Applications Intelligentes · Prof. H. NACIRI · 2026–2027  
*À l’oral :* « Je vais présenter un prototype qui transforme un modèle de régression en une application web interactive. »

## 2 — Contexte et motivation
- L’EUR résume la récupération totale estimée sur la durée de vie d’un puits.
- Elle dépend de paramètres de conception, de fracturation et de réservoir.
- Les données tabulaires permettent d’entraîner un modèle d’estimation rapide.
- Enjeu du projet : relier modèle, API, interface et déploiement.
*À l’oral :* préciser que le projet est un démonstrateur pédagogique, pas un logiciel d’ingénierie.

## 3 — Problématique et objectifs
**Problématique :** comment rendre un modèle tabulaire utilisable, contrôlé et explicable dans une application web ?
- Inspecter et préparer les données.
- Entraîner et évaluer un modèle de régression.
- Exposer la prédiction à travers une API sécurisée.
- Permettre la simulation et la comparaison de scénarios.

## 4 — Données et cible
- 506 observations dans le CSV.
- 14 entrées après encodage de `Category` ; une cible `EUR`.
- Entrées : paramètres de complétion et propriétés du réservoir.
- EUR : récupération ultime estimée, exprimée en Bcf selon la documentation associée.
- Valeurs EUR observées : 7–22 Bcf ; moyenne 12,85 Bcf.
*À l’oral :* signaler que ce jeu est petit et qu’il ne contient pas de flux temporel réel.

## 5 — Variables explicatives
- Conception : espacements, longueur latérale et design moderne/vintage.
- Fracturation : fluide par pied, débit d’injection, charge de proppant.
- Réservoir : épaisseur, porosité, ISIP, saturation en eau, gradient de pression, dip.
- Les valeurs binaires `Dip` et `Category` sont encodées numériquement.
- Unités de certains champs et sens exact de `LG` à confirmer dans la source primaire.

## 6 — Pipeline de machine learning
**CSV → nettoyage des noms → encodage → groupes géologiques → validation croisée → Gradient Boosting → bundle du modèle**
- Cible transformée par logarithme naturel.
- Trois régressions : médiane, quantile bas 10 %, quantile haut 90 %.
- 400 arbres, taux d’apprentissage 0,03, profondeur 3, sous-échantillonnage 0,7.
- Modèle rechargé en production depuis `models/model.pkl`.

## 7 — Validation et résultats
- GroupKFold à 5 plis, groupes définis par des attributs de réservoir.
- R² = 0,879 ; MAE = 0,73 dans l’unité de la cible.
- Couverture de l’intervalle calibré : 0,804 pour une cible de 0,80.
- Ces chiffres sont ceux du bundle fourni ; ils ne sont pas une garantie universelle.
*À l’oral :* R² n’est pas un pourcentage de précision.

## 8 — Architecture de l’application
**Navigateur → Flask → FastAPI → Predictor / modèle**
- Flask rend la page et relaie les requêtes.
- FastAPI valide le JSON avec Pydantic et contrôle la clé API.
- Predictor retourne EUR, intervalle, niveau et facteurs exploratoires.
- SQLite mémorise l’historique de scénarios.

## 9 — Fonctions de l’interface
- Simulateur avec curseurs et schéma géologique illustratif.
- Laboratoire : variations p10/p90 d’un facteur à la fois.
- Comparaison et historique de scénarios.
- Vue métriques du modèle.
- « Flux en direct » : données artificielles générées pour la démonstration, pas télémétrie réelle.

## 10 — Démonstration
- Référence : médianes du jeu, EUR prédit ≈ 12,31 Bcf ; intervalle 11,51–13,69.
- Variante : longueur latérale 11 000, proppant 3 100 ; EUR ≈ 18,50 Bcf.
- Intervalle variante : 13,36–20,56 Bcf.
- Enregistrer A/B, puis ouvrir « Comparer ».
*À l’oral :* « Cela montre la réaction du modèle. Cette comparaison ne prouve pas une causalité et le scénario n’est pas un puits observé. »

## 11 — MLOps, limites et perspectives
- DVC décrit le pipeline d’entraînement ; MLflow suit paramètres et métriques.
- SHAP est calculé à l’entraînement ; CI prévoit entraînement, tests et build Docker.
- Docker Compose lance site et API ; manifest Kubernetes fourni comme exemple.
- Limites : 506 lignes, pas de validation externe, pas de données temps réel ni de coûts.
- Perspectives : vérifier métadonnées/unités, tester d’autres modèles, validation externe, export de rapports.

## 12 — Conclusion
- Chaîne complète : données → modèle → API → interface → déploiement.
- Valeur : rendre l’exploration de scénarios accessible et rendre visibles des incertitudes.
- Usage actuel : pédagogique et exploratoire.
**Merci — Questions ?**

## Sources courtes à afficher en dernière diapositive ou en notes
- Pang et al., *Scientific Reports* (2025), DOI 10.1038/s41598-025-03801-2 — contexte du dataset shale gas.
- Scikit-learn, documentation Gradient Boosting et GroupKFold.
- Documentation FastAPI, Flask, MLflow, DVC et Docker.

## Conseils de présentation
- Durée : environ 1 minute par diapositive ; garder 2–3 minutes pour la démo et les questions.
- Montrer une capture du simulateur réel sur la diapositive 9 ou 10.
- Ne pas dire « le modèle a 88 % de précision » ; dire « R² = 0,879 sur le protocole de validation utilisé ».
- Toujours distinguer le modèle appris, les observations source et les entrées synthétiques du flux.
- Remplacer les champs entre crochets et ajouter logo/couleurs de l’établissement si le règlement l’autorise.
