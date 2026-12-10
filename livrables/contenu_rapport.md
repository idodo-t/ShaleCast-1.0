# Simulateur intelligent d’estimation de la récupération ultime des puits de gaz de schiste

## École Marocaine des Sciences de l’Ingénieur (EMSI) — Rabat

Cycle d’Ingénieur d’État en Intelligence Artificielle et Data Science  
Module : Déploiement d’Applications Intelligentes

**Rapport de projet — version de travail**  
Auteur : [Nom et prénom]  
Établissement : École Marocaine des Sciences de l’Ingénieur (EMSI) — Rabat  
Filière : Cycle d’Ingénieur d’État en Intelligence Artificielle et Data Science  
Module : Déploiement d’Applications Intelligentes  
Professeur : Prof. H. NACIRI  
Année universitaire : 2026–2027

> Document préparatoire à personnaliser : insérer les captures d’écran de votre exécution, vérifier les unités demandées par votre encadrant et compléter les informations institutionnelles.

## Résumé

Ce projet met en œuvre une application de démonstration qui estime l’Estimated Ultimate Recovery (EUR), c’est-à-dire la récupération totale estimée d’un puits de gaz de schiste. L’application réunit un modèle supervisé de régression, une API de prédiction et une interface web interactive. L’utilisateur peut faire varier des paramètres de conception et de réservoir, consulter une prédiction ponctuelle et une plage d’incertitude, explorer l’influence isolée de certains facteurs et comparer des scénarios.

Le jeu de données local comprend 506 observations. Il contient 13 mesures numériques, deux colonnes catégorielles dont une devient une entrée binaire dans le pipeline, et une cible EUR. Le code transforme la catégorie `New_Design` en `new_design=1`, et `Vintage` en `0`. Le modèle du projet est un Gradient Boosting entraîné sur le logarithme de l’EUR. Trois régressions sont utilisées : une médiane et deux quantiles. La validation croisée GroupKFold à cinq plis regroupe les observations selon plusieurs attributs géologiques afin de limiter les fuites entre secteurs.

Les résultats présents dans le dépôt sont R² = 0,879, MAE = 0,73 dans l’unité de la cible et une couverture empirique de 0,804 pour l’intervalle visé à 80 %. L’application est construite avec Flask, FastAPI, Pydantic, scikit-learn et SQLite. Le dépôt comprend également des éléments de suivi MLflow, un pipeline DVC, des artefacts SHAP, une configuration Docker, un manifeste Kubernetes et une intégration continue.

Il s’agit d’un démonstrateur analytique, pas d’un outil d’ingénierie certifié. Les données ne sont pas un flux de production en temps réel. La vue « flux en direct » génère des entrées artificielles. Une modification d’un paramètre dans l’interface montre le comportement du modèle, mais ne prouve pas un effet causal sur un vrai puits.

**Mots-clés :** gaz de schiste, EUR, apprentissage automatique, Gradient Boosting, FastAPI, Flask, MLOps, Docker, intervalle de prédiction.

## Abstract

This project implements a demonstration application for estimating the Estimated Ultimate Recovery (EUR) of shale gas wells. It combines a supervised regression model, a prediction API and an interactive web interface. Users can change well-design and reservoir inputs, inspect a point estimate and an uncertainty interval, explore one-factor variations and compare scenarios. The local dataset contains 506 observations. The project trains a Gradient Boosting regressor on log-transformed EUR and evaluates it with grouped five-fold cross-validation. Reported repository metrics are R² = 0.879, MAE = 0.73 in target units and empirical interval coverage of 0.804. The software uses Flask, FastAPI, Pydantic, scikit-learn and SQLite, with Docker, DVC, MLflow, SHAP, Kubernetes and CI configuration. It is an exploratory prototype; it does not ingest live field data and its isolated parameter variations do not establish causal effects.

## Table des matières

1. Introduction et contexte  
2. Problématique, objectifs et périmètre  
3. État de l’art et concepts  
4. Analyse des données  
5. Préparation des données et cible  
6. Modélisation et validation  
7. Architecture logicielle  
8. API, interface et sécurité  
9. Déploiement et MLOps  
10. Résultats et démonstration  
11. Limites, risques et améliorations  
12. Conclusion  
Bibliographie et annexes

## 1. Introduction et contexte

### 1.1 Contexte énergétique et analytique

L’estimation de la récupération ultime d’un puits est une question importante pour caractériser son potentiel. Dans les réservoirs de schiste, la réponse dépend d’un ensemble de variables géologiques et d’ingénierie qui interagissent. Des outils d’apprentissage automatique peuvent apprendre des régularités dans des observations antérieures et produire rapidement une estimation à partir des paramètres disponibles.

Le projet traite cette idée comme un cas d’usage de déploiement d’application intelligente. L’objectif pédagogique est double : entraîner un modèle et rendre son usage accessible au moyen d’une API et d’une interface. L’utilisateur n’a pas besoin d’exécuter manuellement un notebook : il modifie des curseurs, envoie une requête, puis reçoit une réponse structurée.

### 1.2 Présentation du projet

Le dépôt `puits-ia` rassemble les données, le code d’entraînement, le modèle sérialisé, l’API, le site web, des tests et des fichiers de déploiement. Le projet expose une prédiction et des métadonnées du modèle. Le site Flask n’entraîne pas le modèle et ne le charge pas directement : il contacte l’API FastAPI. Cette séparation rend les rôles plus clairs et permet de faire évoluer l’interface et le service de prédiction indépendamment.

### 1.3 Enjeux

Les enjeux sont la qualité de la validation, la compréhension de la cible, la maîtrise des entrées, l’explication des résultats et la reproductibilité du déploiement. Une application utile doit rendre visibles les incertitudes et le domaine de validité. Une bonne performance sur un jeu de données limité ne garantit pas une bonne généralisation à d’autres bassins, pays ou techniques d’exploitation.

## 2. Problématique, objectifs et périmètre

### 2.1 Problématique

Comment transformer un modèle de régression entraîné sur des données tabulaires de puits de gaz de schiste en une application web manipulable, contrôlée et déployable, tout en présentant ses limites de façon honnête ?

### 2.2 Objectif général

Construire un prototype de bout en bout qui reçoit des caractéristiques de puits, vérifie leur validité, estime l’EUR avec un modèle entraîné, présente une plage d’incertitude et permet d’explorer plusieurs scénarios.

### 2.3 Objectifs spécifiques

- Inspecter le jeu de données et séparer variables explicatives et variable cible.
- Transformer la cible et entraîner un modèle de régression.
- Mesurer les performances hors pli et vérifier la couverture d’un intervalle empirique.
- Construire une API avec schéma de validation et clé d’accès.
- Créer une interface de simulation, d’historique, de comparaison et d’exploration.
- Décrire des chemins de reproductibilité et de déploiement avec DVC, MLflow, Docker et CI.

### 2.4 Périmètre fonctionnel

Le prototype fournit une estimation basée sur les paramètres du formulaire. Il ne modélise pas une courbe de production mensuelle, n’intègre pas de coordonnées, ne se connecte pas à des capteurs, ne calcule pas de coûts ou de rentabilité et ne fournit pas d’optimisation économique. Les scénarios sont des entrées construites pour explorer la réponse du modèle.

### 2.5 Parties prenantes

Les utilisateurs visés sont les étudiants, enseignants et personnes souhaitant comprendre un pipeline de machine learning déployé. Les équipes qui prendraient des décisions réelles de forage nécessiteraient des données de terrain traçables, une validation géologique locale et une revue par des spécialistes.

## 3. Concepts et état de l’art

### 3.1 Régression supervisée

En apprentissage supervisé, le modèle observe des exemples décrits par des entrées X et une sortie y connue. Il ajuste une fonction afin d’approcher la relation entre les paramètres du puits et l’EUR. Dans ce dépôt, les variables explicatives sont les colonnes de conception, de fracturation et de réservoir ; la cible est `EUR`.

### 3.2 Gradient Boosting

Le Gradient Boosting construit une séquence d’arbres de décision peu profonds. Chaque nouvel arbre corrige une partie de l’erreur laissée par les arbres précédents. Le code utilise 400 estimateurs, un taux d’apprentissage de 0,03, une profondeur maximale de 3 et un sous-échantillonnage de 0,7. Le choix représente un compromis de démonstration ; il ne doit pas être présenté comme la meilleure architecture possible sans comparaison expérimentale reproductible.

### 3.3 Transformation logarithmique

Le code entraîne les modèles sur `log(EUR)`, puis applique l’exponentielle aux prédictions. Cette transformation réduit l’influence d’une cible asymétrique et rend les erreurs plus relatives. Il faut interpréter les prédictions retransférées dans l’échelle EUR, car les métriques rapportées sont alors calculées sur cette échelle.

### 3.4 Quantiles et incertitude

Deux Gradient Boosting supplémentaires estiment les quantiles 10 % et 90 % sur l’échelle logarithmique. Le code adapte ensuite un facteur d’élargissement par validation afin d’atteindre environ 80 % de couverture empirique. Cet intervalle est un intervalle de prédiction calibré sur le jeu et le protocole considérés ; il ne représente pas une garantie universelle pour de nouvelles régions.

### 3.5 MLOps

Le MLOps associe développement logiciel, gestion de données, entraînement reproductible, suivi d’expériences, validation, empaquetage et exploitation. Le dépôt contient des briques représentatives : DVC décrit une étape d’entraînement, MLflow enregistre des paramètres et métriques, Docker empaquette le service et CI lance les contrôles.

## 4. Analyse des données

### 4.1 Provenance et taille

Le fichier utilisé est `data/Chapter2_Shale_Gas_Wells_DataSet.csv`. Il comporte 506 lignes et 15 colonnes brutes. Les observations représentent des enregistrements de puits, pas une série temporelle de mesures mensuelles. Le jeu est décrit dans la littérature comme un jeu de données public de 506 observations d’EUR de puits de gaz de schiste. La licence et les conditions de redistribution doivent être vérifiées auprès de la source originale avant toute publication des données.

### 4.2 Variables explicatives

| Variable brute | Sens opérationnel synthétique | Traitement dans le projet |
|---|---|---|
| Stage Spacing | Espacement entre étapes/sections de fracturation | Numérique, `stage_spacing` |
| bbl/ft | Volume de fluide par pied de section | Numérique, `bbl_ft` |
| Well Spacing | Distance entre puits | Numérique, `well_spacing` |
| Dip | Catégorie d’inclinaison / pendage codée 0 ou 1 | Binaire, `dip` |
| Thickness | Épaisseur de la formation | Numérique, `thickness` |
| Lateral Length | Longueur de la branche horizontale | Numérique, `lateral_length` |
| Injection Rate | Débit d’injection de fluide | Numérique, `injection_rate` |
| Porosity | Fraction de vides de la roche, généralement en pourcentage | Numérique, `porosity` |
| ISIP | Pression instantanée après arrêt du pompage | Numérique, `isip` |
| Water Saturation | Part des pores occupée par l’eau | Numérique, `water_saturation` |
| Percentage of LG | Pourcentage noté LG dans la source | Numérique, `percentage_of_lg`; expansion de LG à confirmer |
| Pressure Gradient | Variation de pression avec la profondeur | Numérique, `pressure_gradient` |
| Proppant Loading | Charge de proppant utilisée en fracturation | Numérique, `proppant_loading`; unité exacte à confirmer |
| Category | `Vintage` ou `New_Design` | Encodée en `new_design` (0/1) |

Les champs d’origine ne documentent pas tous explicitement leurs unités dans le CSV. Il faut donc ajouter au rapport la fiche technique originale comme référence d’unités et éviter de déduire une unité à partir du seul nom d’une colonne. Des sources secondaires donnent des interprétations différentes de `LG` ; cette ambiguïté doit être vérifiée, pas masquée.

### 4.3 Cible

La cible est la colonne `EUR`, pour Estimated Ultimate Recovery : quantité totale estimée récupérable sur la durée de vie du puits. La source de référence associée au jeu exprime l’EUR en Bcf (milliards de pieds cubes). Dans le CSV local, l’EUR varie de 7 à 22 ; sa moyenne est 12,85, son écart-type 3,07 et sa médiane 12,4. EUR est une estimation de récupération ultime, non un débit instantané.

### 4.4 Statistiques descriptives locales

| Variable | Min | Médiane | Moyenne | Max |
|---|---:|---:|---:|---:|
| Stage spacing | 140 | 141 | 147,64 | 330 |
| bbl/ft | 30 | 30 | 35,13 | 75 |
| Well spacing | 650 | 800 | 820,16 | 1 350 |
| Thickness | 120 | 165 | 162,37 | 185 |
| Lateral length | 4 500 | 8 051 | 8 153,09 | 11 500 |
| Injection rate | 55 | 61 | 63,08 | 80 |
| Porosity | 5,5 | 7,5 | 7,34 | 8,5 |
| ISIP | 5 000 | 7 643 | 7 010,49 | 8 200 |
| Water saturation | 15 | 17,7 | 19,21 | 25 |
| Percentage of LG | 15 | 69,9 | 64,85 | 95 |
| Pressure gradient | 0,75 | 0,95 | 0,93 | 0,95 |
| Proppant loading | 1 100 | 2 642 | 2 567,07 | 3 200 |
| EUR | 7 | 12,4 | 12,85 | 22 |

Les champs `Dip` et `Category` sont catégoriels : leurs moyennes numériques ne représentent pas un phénomène physique continu. Le jeu local ne contient pas de valeurs manquantes ni de lignes exactement dupliquées lors de l’inspection effectuée pour ce rapport. Cela ne remplace pas une étude complète des valeurs atypiques, de la cohérence métier ou de la provenance des données.

### 4.5 Qualité et représentativité

506 observations sont suffisantes pour un prototype, mais restent limitées pour couvrir toute la variabilité géologique et opérationnelle. Le dépôt ne présente pas de région cible, d’identifiants de puits, de date, de coordonnées ou de trajectoires de production. Il n’est donc pas possible d’évaluer un transfert à un pays ou à un bassin différent à partir de ces seules données.

## 5. Préparation des données

### 5.1 Normalisation des noms

Le script convertit les noms en minuscules, remplace les espaces et `/`, et transforme `%` en `percentage`. Ainsi `Lateral Length` devient `lateral_length`, `bbl/ft` devient `bbl_ft` et `Category` devient `category` avant son encodage.

### 5.2 Encodage

La variable Category est remplacée par `new_design`, égale à 1 si sa valeur est `New_Design`, sinon 0. `Dip` reste une variable binaire telle qu’elle apparaît dans le CSV. Les modèles de scikit-learn acceptent ces colonnes numériques. Le schéma API reconstruit les 14 entrées numériques attendues.

### 5.3 Contrôle de domaine

Le modèle d’arbres n’est pas conçu pour extrapoler de manière fiable au-delà des valeurs de l’échantillon. L’API construit donc des champs Pydantic avec minimum et maximum observés. Une valeur hors plage est rejetée avec une réponse de validation. Ce contrôle borne les entrées, mais ne garantit pas qu’une combinaison située dans chaque plage individuelle soit représentée dans les observations conjointes.

### 5.4 Définition des groupes

Le code regroupe les observations qui partagent les valeurs de `thickness`, `porosity`, `water_saturation`, `isip`, `pressure_gradient` et `dip`. `GroupKFold(5)` maintient un groupe entier dans un seul pli. Le but est de réduire les fuites lorsque des puits similaires appartiennent au même secteur géologique.

## 6. Modélisation et validation

### 6.1 Entraînement

Le script définit trois modèles `GradientBoostingRegressor` : `median`, `low` et `high`. La médiane est la prédiction centrale affichée ; les modèles `low` et `high` utilisent les pertes quantiles avec alpha 0,1 et 0,9. La cible est transformée par logarithme naturel avant entraînement. Après validation, les trois modèles sont réentraînés sur toutes les observations puis sérialisés dans `models/model.pkl` avec les champs, métriques, seuils de classe et version.

### 6.2 Validation hors pli

`cross_val_predict` génère une prédiction pour chaque observation lorsqu’elle appartient au pli de validation. Les métriques rapportées sont ainsi calculées à partir des prédictions hors pli, au lieu d’évaluer seulement les prédictions du modèle déjà ajusté sur ces observations. Le regroupement par secteur est préférable à un découpage aléatoire simple lorsque des observations corrélées risqueraient d’être présentes des deux côtés.

### 6.3 Métriques

| Indicateur | Valeur enregistrée | Interprétation correcte |
|---|---:|---|
| R² | 0,879 | Part de variance expliquée selon le protocole évalué ; ce n’est pas « 87,9 % de précision ». |
| MAE | 0,73 | Écart absolu moyen, dans l’unité de la cible EUR. |
| Couverture de l’intervalle 80 % | 0,804 | Environ 80,4 % des cibles observées hors pli tombent dans l’intervalle calculé. |
| Nombre de puits | 506 | Taille de l’échantillon utilisé pour les prédictions hors pli. |

Ces valeurs proviennent de `models/metrics.json` et du modèle fourni. Elles peuvent changer si les données, le code ou les dépendances changent. La couverture est un résultat empirique sur cet échantillon, non une garantie pour tout puits futur.

### 6.4 Construction de l’intervalle

Pour chaque entrée, le service calcule une médiane EUR et deux estimations quantiles. Un facteur d’élargissement `k` est choisi sur les prédictions de validation pour obtenir au moins 80 % de couverture empirique. Les bornes sont ensuite éloignées de la médiane selon les écarts aux quantiles bas et haut. Cette calibration est un choix pragmatique du prototype ; le rapport final doit distinguer intervalle empirique et intervalle probabiliste théorique.

### 6.5 Explicabilité locale actuelle

Pour chaque variable, le prédicteur remplace cette variable par les valeurs p10 et p90 observées en conservant les autres entrées constantes, puis calcule l’écart EUR. Les six plus grands écarts absolus sont affichés. Ce sont des variations univariées locales de la sortie du modèle, pas des valeurs SHAP et pas des effets causaux. Des interactions entre variables peuvent modifier ces effets.

## 7. Architecture logicielle

### 7.1 Vue d’ensemble

**Navigateur → Flask (port 5001) → FastAPI (port 8000) → Predictor → modèle `model.pkl`.** Flask sert le HTML et relaie les requêtes. FastAPI valide les entrées, protège les routes par une clé API, appelle la logique de prédiction et ajoute un identifiant de requête. SQLite est utilisé côté site pour stocker l’historique.

### 7.2 Organisation du dépôt

| Chemin | Responsabilité |
|---|---|
| `data/` | CSV source |
| `src/train.py` | Préparation, validation croisée, entraînement, sauvegarde, MLflow et SHAP optionnels |
| `src/predictor.py` | Chargement du bundle et logique de prédiction réutilisable |
| `models/` | Modèle sérialisé, métriques et artefacts d’importance |
| `api/main.py` | API FastAPI, schéma Pydantic, clé, journalisation |
| `web/app.py` | Site Flask, proxy HTTP, historique SQLite |
| `web/templates/index.html` | Interface de simulation et vues |
| `tests/test_projet.py` | Tests du prédicteur, métriques et proxy Flask |
| `dvc.yaml` | Étape du pipeline d’entraînement |
| `Dockerfile`, `docker-compose.yml` | Conteneurisation de l’API et du site |
| `.github/workflows/ci.yml` | Entraînement, tests et build Docker sur CI |
| `k8s/deploiement.yaml` | Exemple de configuration Kubernetes |

### 7.3 Cycle d’une requête

1. Le navigateur lit les champs numériques et envoie le JSON au point `/predict` du site.
2. Flask appelle `/v1/predict` avec le header `X-API-Key`.
3. FastAPI vérifie la clé et Pydantic valide types, champs et bornes.
4. Predictor forme un DataFrame dans l’ordre connu des colonnes, calcule la médiane, les bornes et effets isolés.
5. L’API renvoie EUR, intervalle, niveau, effets, version et ID.
6. Le navigateur met à jour l’affichage ; l’utilisateur peut sauvegarder le scénario via SQLite.

### 7.4 Performance du calcul d’influence

Le prédicteur calcule les variantes p10/p90 des variables dans un lot de lignes et fait une prédiction vectorisée pour la médiane. Les bornes quantiles sont calculées en deux appels supplémentaires. Le lot diminue le surcoût des nombreux petits appels par variable lors d’un déplacement de curseur.

## 8. API, interface et sécurité

### 8.1 API

Les routes principales sont `GET /health`, `GET /v1/model-info` et `POST /v1/predict`. Les deux routes de modèle requièrent une clé, sauf le healthcheck. Le endpoint de prédiction reçoit les 14 champs. FastAPI produit également une documentation interactive `/docs` lorsque le service est lancé.

### 8.2 Validation et erreurs

Le schéma interdit les champs supplémentaires et impose des valeurs numériques dans les bornes du CSV. La couche Flask traduit l’indisponibilité de l’API et certains statuts en messages pour le navigateur. Une amélioration serait de conserver les codes HTTP du service au lieu de convertir toutes les erreurs de prédiction vers un statut proxy générique.

### 8.3 Interface

Les vues disponibles dans le template comprennent le simulateur, l’exploration des leviers, le flux simulé, la comparaison de scénarios et la qualité du modèle. Les sliders sont générés à partir des métadonnées de l’API. Une coupe géologique vectorielle est explicitement illustrative. Les valeurs et graphiques doivent être présentés comme sortie du modèle, non comme mesure de terrain.

### 8.4 Historique

La table SQLite stocke date, EUR, niveau et référence de requête. Le prototype conserve un petit nombre d’entrées affichées. La prochaine version devrait enregistrer aussi le JSON complet des paramètres, la version du modèle, l’intervalle et un nom de scénario afin de rendre une comparaison reproductible.

### 8.5 Sécurité

La clé API est chargée depuis l’environnement ; elle ne doit jamais être intégrée dans le dépôt ou partagée dans le rapport. Le service journalise l’identifiant, la version et le temps d’exécution. Pour un usage public, il faudrait HTTPS, gestion de secrets dédiée, authentification utilisateur, limitation de débit côté service, stratégie CORS maîtrisée, logs sans données sensibles et surveillance des erreurs.

## 9. Déploiement et MLOps

### 9.1 Exécution locale

Le README documente un environnement virtuel, l’installation des dépendances, la copie d’un fichier d’environnement, l’entraînement et le lancement des deux services. L’API est lancée sur le port 8000 ; le site sur le port 5001. Il faut vérifier que `API_KEY` est cohérente entre les processus.

### 9.2 MLflow

Le script tente d’ouvrir une expérience `puits-ia` dans une base SQLite locale, d’enregistrer les paramètres principaux, métriques et artefact JSON. Cette étape est conditionnelle à la présence de MLflow. Pour une expérience reproductible, les versions de données, dépendances, commit de code et paramètres complets doivent aussi être consignés.

### 9.3 DVC

`dvc.yaml` définit la dépendance au CSV et au script d’entraînement et déclare le modèle et le JSON de métriques comme sorties. Le suivi des données doit être initialisé et configuré avec un remote avant que DVC ne fournisse une version distante partageable. Le fichier seul ne signifie pas que le remote est configuré.

### 9.4 Docker et Compose

Le Dockerfile installe les bibliothèques nécessaires à l’exécution, copie le modèle, l’API, le site et le prédicteur. Compose lance deux services à partir de l’image ; le service web contacte `http://api:8000`. Cette configuration facilite une démonstration locale reproductible. Pour la production, il faudrait un utilisateur non privilégié, une image minimale, des versions épinglées, un healthcheck et une gestion sécurisée des secrets.

### 9.5 CI et Kubernetes

Le workflow GitHub Actions installe les requirements, entraîne le modèle, exécute pytest et construit une image Docker. Un manifeste Kubernetes est présent comme exemple. Il faudra vérifier ses noms, ressources, image, secrets, probes et namespace avant de le présenter comme déploiement fonctionnel. Le dépôt contient une configuration, mais la présence d’un manifeste n’atteste pas qu’un cluster ait été utilisé.

## 10. Résultats et démonstration

### 10.1 Lecture des résultats

Le score R² de 0,879 indique que le modèle reproduit une grande partie de la variation observée lors du protocole de validation choisi. La MAE de 0,73 est plus directement interprétable : l’écart absolu moyen est d’environ 0,73 unité EUR. L’intervalle calibré couvre 80,4 % des observations de validation. Il reste donc des erreurs et environ un cinquième des observations sort de l’intervalle.

### 10.2 Démonstration reproductible

Les réglages par défaut viennent des médianes des colonnes numériques et de la classe la plus fréquente/arrondie pour les champs binaires. Ce jeu de réglages synthétique n’est pas nécessairement une ligne réelle du CSV. Avec le bundle présent, l’estimation centrale de référence est environ **12,31 Bcf**, intervalle **11,51–13,69 Bcf**. En fixant la longueur latérale à 11 000 et la charge de proppant à 3 100, sans modifier les autres paramètres, l’estimation devient environ **18,50 Bcf**, intervalle **13,36–20,56 Bcf**. Ces chiffres sont les sorties vérifiées du bundle actuel ; ils peuvent changer après un nouvel entraînement.

### 10.3 Script oral de démonstration

« Je commence par le scénario de référence, construit avec les valeurs médianes des données. Le modèle prévoit ici environ 12,31 Bcf, avec une plage calibrée affichée de 11,51 à 13,69 Bcf. Je modifie maintenant la longueur latérale et la charge de proppant dans les plages des observations, puis l’estimation du modèle passe à environ 18,50 Bcf. L’onglet Laboratoire aide à observer les variations facteur par facteur, et Comparer met deux cas côte à côte. Ce résultat illustre le comportement appris par le modèle ; il ne prouve pas que ces modifications causent cette hausse dans un puits réel. »

### 10.4 Parcours de démonstration en direct

1. Ouvrir le simulateur et montrer les entrées réparties entre conception et réservoir.
2. Présenter la définition de l’EUR et lire valeur centrale et intervalle.
3. Relever les valeurs de référence et enregistrer le scénario A.
4. Déplacer uniquement longueur latérale et charge de proppant vers 11 000 et 3 100.
5. Lire la nouvelle estimation et enregistrer le scénario B.
6. Utiliser Comparer et commenter l’écart.
7. Ouvrir Laboratoire pour voir que les variations sont isolées.
8. Terminer par la vue Modèle et rappeler les limites.

## 11. Limites, risques et pistes d’amélioration

### 11.1 Limites des données

L’échantillon est réduit et le CSV ne fournit pas les métadonnées géographiques et temporelles nécessaires pour examiner la dérive ou une validation externe régionale. L’origine et les licences doivent être consignées. Les unités et l’expansion de `LG` doivent être confirmées à partir de la documentation primaire.

### 11.2 Limites méthodologiques

Le modèle prédit une association apprise à partir d’observations ; il ne réalise pas une simulation physique de réservoir. GroupKFold est une précaution, mais la définition des groupes et le choix des variables de regroupement doivent être justifiés. Il faudrait comparer à une baseline (médiane, régression linéaire, Random Forest), publier MAE/RMSE/R² par pli, contrôler les résidus et tester la calibration par sous-population.

### 11.3 Limites de l’explication

Les effets affichés sont univariés et évalués sur les p10/p90 observés. Les entrées sont corrélées, si bien que la combinaison « un facteur changé, tout le reste fixe » peut être rare ou irréaliste. La sortie ne permet pas d’affirmer une causalité. SHAP est calculé séparément dans le script d’entraînement, mais les barres de l’interface ne sont pas ces valeurs SHAP.

### 11.4 Limites de l’application

Le flux « en direct » fabrique des entrées aléatoires : il sert à montrer le rafraîchissement et le graphique, pas à représenter une exploitation réelle. La comparaison et l’historique sont locaux et limités. L’application ne fournit ni coût, ni prix du gaz, ni NPV/IRR, donc elle ne permet pas de conclure à une rentabilité.

### 11.5 Feuille de route

**Priorité 1 — fiabilité :** confirmer unités et provenance, ajouter version des données, conserver paramètres dans l’historique, améliorer gestion d’erreurs, documenter les secrets.  
**Priorité 2 — science des données :** baseline, analyse résiduelle, intervalles par groupes, comparaison de modèles, validation externe et test d’entrées hors distribution.  
**Priorité 3 — produit :** import/export CSV, export PDF de scénario, noms/commentaires, graphiques de sensibilité, affichage des unités, expérience mobile et accessibilité.  
**Priorité 4 — extension métier :** intégrer données production réelles avec droits d’utilisation, coûts et hypothèses économiques ; ne le faire qu’avec des sources adaptées et validation experte.

## 12. Conclusion

Le projet relie un modèle tabulaire à une API sécurisée et à une interface accessible. Sa principale valeur pédagogique est la démonstration complète d’un cycle de modèle : données, préparation, validation, sérialisation, service, présentation et déploiement. Les métriques hors pli et l’intervalle donnent plus de contexte qu’une valeur ponctuelle seule. L’application facilite l’exploration de scénarios.

La conclusion doit rester proportionnée aux éléments disponibles : un modèle sur 506 exemples ne suffit pas à recommander une conception de puits ou une décision financière. La suite logique est de consolider la documentation des données, renforcer l’évaluation et préciser le périmètre de toute utilisation réelle.

## Bibliographie indicative

1. Pang, M. et al. (2025), *Estimated ultimate recovery prediction of shale gas wells based on stacked integrated learning algorithm*, Scientific Reports 15, 19258. DOI : https://doi.org/10.1038/s41598-025-03801-2. Article utile pour situer le jeu de 506 observations et les variables ; son modèle publié n’est pas le modèle entraîné par ce dépôt.
2. Scikit-learn, *Gradient Boosting regression*, https://scikit-learn.org/stable/modules/ensemble.html#gradient-boosting-regression.
3. Scikit-learn, *GroupKFold*, https://scikit-learn.org/stable/modules/cross_validation.html#group-k-fold.
4. FastAPI, *Request Body and Validation*, https://fastapi.tiangolo.com/tutorial/body/.
5. Flask, *Quickstart*, https://flask.palletsprojects.com/en/stable/quickstart/.
6. MLflow, *Tracking*, https://mlflow.org/docs/latest/ml/tracking/.
7. DVC, *Pipelines*, https://dvc.org/doc/user-guide/pipelines.
8. Docker, *Docker Compose*, https://docs.docker.com/compose/.
9. Jeu source : `Chapter2_Shale_Gas_Wells_DataSet.csv`; vérifier la fiche Kaggle/book-companion et sa licence avant réutilisation.

## Annexe A — glossaire

**API** : interface de communication entre logiciels. **Bcf** : milliard de pieds cubes. **Cible** : variable que le modèle cherche à prédire. **EUR** : Estimated Ultimate Recovery. **Feature/variable explicative** : mesure fournie au modèle en entrée. **GroupKFold** : validation croisée qui garde un groupe entier dans le même pli. **MAE** : moyenne des écarts absolus. **MLOps** : pratiques de développement et d’exploitation des systèmes de machine learning. **P10/P90** : 10e et 90e percentiles. **Proppant** : matériau utilisé pour maintenir ouvertes les fractures hydrauliques. **R²** : coefficient de détermination. **SHAP** : méthode d’attribution de contributions aux variables. **Validation hors pli** : prédiction générée sur l’échantillon laissé de côté pendant un pli.

## Annexe B — plan de pagination pour viser 60 pages

La pagination finale dépend du modèle de l’école, de la police, de l’interligne, des figures et des annexes. Répartition indicative à compléter sans gonfler artificiellement le texte : page 1 couverture ; 2 engagement/attestation si exigée ; 3 remerciements ; 4 résumé ; 5 abstract ; 6 mots-clés ; 7–8 sommaire et listes ; 9–13 introduction/contexte ; 14–17 problématique et exigences ; 18–22 état de l’art ; 23–29 données et analyse exploratoire ; 30–34 préparation ; 35–41 modélisation et validation ; 42–47 architecture et API ; 48–52 interface et sécurité ; 53–55 MLOps et déploiement ; 56–58 résultats et démonstration ; 59 conclusion/perspectives ; 60 bibliographie. Annexes complémentaires à placer ensuite si le règlement exige que les annexes comptent dans les 60 pages : captures d’écran, contrat API, exemple JSON anonymisé, résultats par pli, extraits de configuration et guide utilisateur.

## Annexe C — éléments à compléter avant remise

- Remplacer le champ auteur entre crochets et ajouter le logo officiel de l’établissement si autorisé.
- Insérer des captures réelles de l’application et légender chaque figure.
- Joindre le plan de l’école et ajuster les niveaux de titre.
- Vérifier chaque unité dans la source de données primaire, en particulier `LG` et proppant loading.
- Générer les métriques à partir du commit remis et conserver la sortie de validation.
- Ajouter les références consultées avec une norme bibliographique uniforme.
- Vérifier la pagination dans Word et enrichir les analyses jusqu’au nombre de pages exigé.

## Annexe D — dictionnaire détaillé des variables

Cette annexe explique chaque entrée à partir de son nom et des descriptions publiques du jeu de puits. Les unités qui ne sont pas explicitement garanties dans le CSV sont marquées « à confirmer ». Dans le modèle, les champs continus sont convertis en nombres flottants et les champs binaires en 0/1.

### D.1 Stage Spacing — espacement des étapes

Cette variable décrit l’espacement associé aux étapes de complétion ou de fracturation. Elle vaut de 140 à 330 dans le CSV, avec une médiane de 141 et une moyenne de 147,64. L’écart marqué entre maximum et médiane suggère que quelques observations se situent loin de la majorité. Cela mérite un histogramme et une vérification des valeurs élevées. L’unité linéaire doit être prise dans la documentation source.

Dans l’application, un curseur expose cette variable. La validation empêche de sortir de l’intervalle observé. Cette validation ne vérifie toutefois pas une cohérence géométrique avec le nombre d’étapes ou la longueur latérale, car le modèle et le contrat API ne disposent pas ici d’une telle règle métier.

### D.2 bbl/ft — fluide par longueur

Le nom indique un volume en barils rapporté à un pied de section. L’intervalle observé est 30–75 ; la médiane est 30 et la moyenne 35,13. Cette variable est une densité opérationnelle de fluide et non un volume total. Pour obtenir un volume total, il faudrait au minimum préciser la longueur à laquelle cette intensité s’applique. Le simulateur ne calcule pas ce volume total.

### D.3 Well Spacing — distance entre puits

La variable représente l’espacement des puits. Dans le fichier, elle varie entre 650 et 1 350, avec médiane 800. Une interprétation géométrique complète demanderait de savoir si l’espacement se mesure latéralement, entre axes de puits, ou selon une autre convention de la source. Le modèle ne calcule pas de drainage ni de conflit d’interférence entre puits.

### D.4 Dip — variable binaire

Les valeurs sont 0 ou 1 ; le code la traite comme binaire. Sa proportion de 1 dans le jeu est d’environ 6,9 % (moyenne brute 0,069). Cette forte asymétrie explique pourquoi la valeur par défaut devient 0. Il ne faut pas interpréter cette valeur comme un angle mesuré : la variable source est catégorielle et son codage doit être clarifié avec le dictionnaire d’origine.

### D.5 Thickness — épaisseur de formation

Les valeurs vont de 120 à 185, médiane 165 et moyenne 162,37. Une plus grande épaisseur peut représenter un intervalle de réservoir plus important, mais une épaisseur seule ne décrit ni la qualité de roche ni la continuité latérale. Le code utilise cette variable dans la définition du groupe géologique de validation.

### D.6 Lateral Length — longueur latérale

La longueur varie de 4 500 à 11 500, médiane 8 051 et moyenne 8 153. Elle représente l’extension horizontale du puits dans le réservoir. La littérature associée au jeu la signale parmi les facteurs ayant une forte influence statistique sur l’EUR. Cette observation ne signifie pas que chaque pied supplémentaire produira un gain fixe : le modèle est non linéaire et les autres caractéristiques peuvent modifier la réponse.

### D.7 Injection Rate — débit d’injection

Cette variable représente le débit auquel le fluide est injecté lors de la stimulation. L’intervalle est 55–80, médiane 61, moyenne 63,08. Des unités telles que barils par minute sont courantes, mais doivent être confirmées par la fiche dataset. Le prototype ne reconstitue pas le programme de pompage ni les étapes temporelles d’une opération.

### D.8 Porosity — porosité

La porosité indique la fraction de volume rocheux occupée par des pores. Les valeurs vont de 5,5 à 8,5 ; médiane 7,5, moyenne 7,34. L’échelle suggère un affichage en pourcentage, mais les unités et la méthode de mesure doivent être confirmées. La porosité n’est pas identique à la perméabilité : une roche poreuse peut conserver une faible capacité d’écoulement si les pores communiquent mal.

### D.9 ISIP — pression après arrêt de l’injection

ISIP signifie Instantaneous Shut-In Pressure. Le jeu indique 5 000–8 200, médiane 7 643 et moyenne 7 010. La définition opérationnelle exacte dépend du protocole de fracturation et de la convention de mesure. Le modèle l’utilise également dans les groupes de validation. Une différence de nomenclature ou d’unité entre source et nouveau bassin peut rendre une entrée incomparable.

### D.10 Water Saturation — saturation en eau

La saturation en eau correspond à la part des pores occupée par l’eau ; les valeurs du jeu sont 15–25, médiane 17,7. Elle est liée au volume poreux et à d’autres propriétés de formation. Dans le jeu utilisé ici, ISIP et saturation en eau ont une relation très marquée dans une analyse publiée. Cela rappelle qu’un modèle peut exploiter des variables corrélées et que les effets isolés sont à interpréter prudemment.

### D.11 Percentage of LG — abréviation à lever

La colonne varie de 15 à 95, médiane 69,9. L’acronyme LG est développé différemment dans les sources consultées ; le rapport ne doit donc pas imposer une signification sans preuve de la source primaire. Cette vérification est un point bloquant pour une interprétation métier solide. Dans l’interface et le code, conserver le libellé du CSV jusqu’à résolution est plus honnête que l’expansion erronée.

### D.12 Pressure Gradient — gradient de pression

Les valeurs se situent de 0,75 à 0,95, médiane 0,95 et moyenne 0,930. La distribution est concentrée vers la limite haute : le quartile supérieur et le maximum sont tous deux à 0,95. Cette concentration peut limiter la capacité à apprendre la réponse dans la partie basse de la plage. Une unité pression/profondeur est courante, mais le CSV local ne l’indique pas.

### D.13 Proppant Loading — charge de proppant

Les valeurs vont de 1 100 à 3 200, médiane 2 642 et moyenne 2 567. Le proppant est un matériau injecté avec le fluide de fracturation pour contribuer au maintien de fractures ouvertes. La convention de chargement et son unité doivent être confirmées. La littérature associée au jeu classe cette variable parmi les facteurs importants de l’EUR ; l’influence n’est ni indépendante de la longueur ni une relation causale prouvée par le prototype.

### D.14 Category / new_design — catégorie encodée

Le CSV contient 262 observations `New_Design` et 244 `Vintage`. Le script d’entraînement transforme `New_Design` en 1 et toutes les autres catégories en 0. Comme seules ces deux modalités sont observées, le mapping est défini dans le code, pas appris par un encodeur générique. Si une troisième catégorie apparaît, le script actuel la classerait à tort à 0 ; une validation explicite des catégories améliorerait la robustesse.

## Annexe E — analyse exploratoire approfondie

### E.1 Vérification de structure

L’inspection locale a identifié 506 observations, 15 colonnes brutes et aucune valeur manquante dans le fichier fourni. Aucune ligne entière dupliquée n’a été repérée. Ces constats simplifient le prétraitement mais ne prouvent pas que les valeurs soient sans erreur : une ligne peut être dupliquée avec une différence minime, un puits peut être décrit dans des unités incohérentes, et une valeur extrême peut être valide ou résulter d’une erreur de saisie.

### E.2 Distributions et asymétries

Stage Spacing possède un maximum de 330 alors que sa médiane est 141. Un contrôle graphique des valeurs extrêmes est prioritaire. Proppant Loading et Lateral Length couvrent plusieurs ordres de grandeur d’un point de vue numérique, mais leur échelle est cohérente avec les mesures d’ingénierie. La modélisation par arbres ne requiert pas la même normalisation que les modèles linéaires ou les réseaux, mais des unités incompatibles restent problématiques.

Pressure Gradient est concentré près de 0,95. Le modèle peut donc avoir moins d’exemples pour distinguer les valeurs basses. Les champs binaires sont déséquilibrés : la catégorie New_Design constitue un peu plus de la moitié du jeu, tandis que Dip=1 est rare. Il est utile de présenter les effectifs et non uniquement les moyennes.

### E.3 Statistiques robustes

Les médianes ont été choisies comme valeurs par défaut du formulaire car elles sont moins sensibles aux observations extrêmes que les moyennes. Dans le cas de Dip et du design, le pipeline prend une médiane numérique puis l’arrondit. Il serait plus explicite de choisir le mode pour les variables catégorielles. La valeur médiane de chaque colonne ne forme pas nécessairement une observation réelle : elle peut assembler des valeurs provenant de puits différents.

### E.4 Corrélations

La corrélation mesure une association bivariée, pas un mécanisme causal. Une forte corrélation entre porosité et épaisseur ou entre variables de conception peut rendre la variation isolée d’un facteur artificielle. Les sources publiées sur le dataset mentionnent des associations entre porosité et épaisseur, entre longueur latérale et charge de proppant, ainsi qu’une relation forte entre ISIP et saturation en eau. Une matrice calculée sur le CSV local devrait être incluse comme figure après reproduction sur le commit remis.

### E.5 Graphiques recommandés pour le rapport final

1. Histogramme EUR avec moyenne et médiane.
2. Boxplots pour Stage Spacing, Lateral Length et Proppant Loading.
3. Barres des effectifs pour Dip et Category.
4. Matrice de corrélation annotée avec Pearson et Spearman.
5. Nuages de points EUR–Lateral Length et EUR–Proppant Loading, colorés par Category.
6. Carte des valeurs manquantes et tableau de qualité.
7. Graphique cible prédite contre cible observée hors pli.
8. Résidus contre prédictions et distribution des résidus.

Ces figures doivent être générées à partir du jeu local et enregistrées avec le code source pour garder la traçabilité. Une figure reprise d’un article ne doit pas être présentée comme une analyse effectuée par le projet.

## Annexe F — formulation mathématique du modèle

### F.1 Notation

Soit une observation (x_i=(x_{i1},\ldots,x_{ip})) composée des entrées du puits et une cible (y_i=EUR_i>0). Le projet applique (z_i=\ln(y_i)), puis apprend une fonction de régression (f(x_i)\approx z_i). La prédiction sur l’échelle originale est ŷᵢ = exp(f(xᵢ)).

### F.2 Gradient Boosting

Le modèle additive construit une suite de fonctions faibles : (F_M(x)=F_0(x)+\sum_{m=1}^{M}\eta h_m(x)). Ici M=400 et le taux d’apprentissage η=0,03. À chaque étape, un arbre apprend à réduire le gradient de la fonction de perte par rapport aux prédictions courantes. Une profondeur de 3 limite la complexité individuelle des arbres. Le paramètre subsample=0,7 utilise une fraction de l’échantillon à chaque itération et introduit une forme de régularisation stochastique.

### F.3 Quantile bas et haut

Les modèles bas et haut minimisent une perte quantile. Pour un quantile α, la perte pinball peut s’écrire ρα(u)=u(α−1[u<0]). Le modèle bas utilise α=0,1 et le modèle haut α=0,9. Les sorties sont entraînées sur log(EUR), puis exponentiées pour revenir à l’échelle EUR.

### F.4 Calibrage de couverture

À partir des prédictions hors pli (m_i,l_i,h_i), le code recherche un multiplicateur k parmi 1,00 à 3,00 par pas de 0,05 jusqu’à ce que la proportion des cibles dans l’intervalle atteigne au moins 0,80. Les bornes sont construites comme (L_i=m_i-k\max(m_i-l_i,0)), (U_i=m_i+k\max(h_i-m_i,0)). Cette règle conserve des bornes non inversées autour de la médiane. Elle est calibrée globalement, sans conditionnement par type de puits ou zone.

### F.5 Interprétation de R² et MAE

R² compare l’erreur quadratique résiduelle à la variabilité de la cible autour de sa moyenne. Il peut être négatif sur un mauvais modèle et ne donne pas un taux de bonne réponse. La MAE est l’espérance empirique de ∣y−ŷ∣ ; elle est exprimée dans la même unité que la cible. Pour présenter la MAE 0,73, le rapport doit préciser l’unité EUR annoncée par la source, ici Bcf, et signaler que la métrique est obtenue selon les prédictions hors pli du protocole local.

## Annexe G — protocole de validation et reproductibilité scientifique

### G.1 Pourquoi grouper les plis ?

Si plusieurs puits d’un même contexte géologique se retrouvent simultanément en apprentissage et validation, le score peut refléter la reconnaissance d’exemples proches plutôt qu’une généralisation à un nouveau contexte. Le groupement est donc utile lorsque les attributs de secteur sont connus. Dans ce dépôt, la clé de groupe est construite par `groupby` sur six colonnes géologiques. Ce choix doit être expliqué et testé : des groupes très petits ou un découpage déterminé par des variables directement présentes comme prédicteurs peuvent produire une mesure différente d’un split par bassin identifié.

### G.2 Validation croisée à cinq plis

GroupKFold répartit les groupes dans cinq plis. Chaque itération entraîne sur quatre parts en termes de groupes et valide sur la part restante. `cross_val_predict` reconstitue une prédiction hors pli pour chaque observation. Il est important de ne pas mélanger ces prédictions avec celles d’un modèle réentraîné sur tout le CSV lors du calcul des métriques.

### G.3 Risques de fuite

Les statistiques d’entrée servant à définir bornes et valeurs par défaut sont calculées avant la validation et sur tout le jeu. Pour une estimation strictement indépendante, les transformations apprises devraient être ajustées dans chaque pli. Ici les transformations sont faibles (renommage et encodage binaire), mais la définition de groupes sur des colonnes explicatives et l’ajustement des quantiles de calibration doivent être explicités. Le multiplicateur k choisi sur les mêmes prédictions OOF qui servent à rapporter la couverture peut rendre la couverture optimiste ; une séparation de calibration dédiée ou une validation imbriquée serait plus rigoureuse.

### G.4 Répétabilité

Les arbres utilisent `random_state=0`. Cela stabilise une partie de l’aléa du sous-échantillonnage. Pour une répétabilité complète, documenter les versions Python, numpy, pandas et scikit-learn, la somme de contrôle du CSV, l’identifiant de commit, les paramètres, le système et l’artefact final. DVC et MLflow constituent des points d’appui, mais ils ne remplacent pas un manifeste complet.

## Annexe H — contrat API illustré

### H.1 Exemple de corps de requête

```json
{
  "stage_spacing": 141,
  "bbl_ft": 30,
  "well_spacing": 800,
  "dip": 0,
  "thickness": 165,
  "lateral_length": 8051,
  "injection_rate": 61,
  "porosity": 7.5,
  "isip": 7643,
  "water_saturation": 17.7,
  "percentage_of_lg": 69.9,
  "pressure_gradient": 0.95,
  "proppant_loading": 2642,
  "new_design": 1
}
```

### H.2 En-têtes et réponse

La requête HTTP utilise `Content-Type: application/json` et `X-API-Key`. La réponse réussie contient les champs `eur`, `bas`, `haut`, `niveau`, `effets`, `version_modele` et `id_requete`. Chaque effet expose le nom, le libellé, les valeurs basse et haute testées, les EUR correspondantes et leur différence.

### H.3 Validation

Le modèle Pydantic est généré à partir du bundle. Chaque valeur doit être numérique et comprise entre minimum et maximum de l’entraînement. Les champs inconnus sont interdits. Le dip et new_design restent numériques dans le contrat même si l’interface les montre comme cases à cocher.

### H.4 Codes et erreurs à documenter

- 200 : prédiction calculée.
- 401 : clé absente ou incorrecte.
- 422 : JSON ou valeur en dehors du schéma.
- 503 côté site : service d’API inaccessible.
- 502 côté site : échec générique renvoyé par l’API via le proxy.

La documentation `/docs` de FastAPI peut être montrée lors de la démonstration. Ne jamais copier une vraie clé API dans une capture d’écran ou dans ce rapport.

## Annexe I — conception logicielle et flux de données

### I.1 Séparation des responsabilités

Le site Flask gère les pages et la navigation ; la fonction `predict` du site transmet les données au service modèle. L’API FastAPI porte les responsabilités de validation, d’accès au modèle et de réponse JSON. `src/predictor.py` garde la logique métier testable sans démarrer de serveur. `src/train.py` est le point d’entrée de la construction du bundle. Cette séparation aide à tester et à faire évoluer le code.

### I.2 Séquence d’une prédiction

**Utilisateur** règle un curseur → **JavaScript** met à jour V et attend le délai anti-rafale → **Flask** reçoit JSON → **requests** appelle FastAPI avec clé → **Pydantic** valide → **Predictor** exécute médiane/quantiles/variantes → **FastAPI** ajoute ID/version → **Flask** renvoie JSON → **JavaScript** actualise résultat, barre et laboratoire.

### I.3 Séquence d’enregistrement

Après la prédiction, l’utilisateur clique sur enregistrer. Le navigateur transmet EUR, niveau et identifiant au endpoint `/historique`. Flask ouvre SQLite, crée la table si nécessaire, insère une ligne et renvoie les dernières entrées. Les paramètres d’origine ne sont pas enregistrés dans la structure actuelle ; donc l’historique n’est pas suffisant pour reconstituer intégralement le scénario. C’est une amélioration prioritaire.

### I.4 Gestion des appels concurrents

Les curseurs déclenchent plusieurs demandes au fil du geste, avec un délai de 200 ms. Cette technique réduit le nombre de requêtes, mais ne garantit pas que les réponses reviennent dans l’ordre si le réseau ralentit. Une amélioration serait d’utiliser un identifiant monotone ou AbortController pour ignorer les réponses anciennes. Le flux simulé gère déjà un token et un contrôleur pour annuler une requête en cours.

## Annexe J — assurance qualité et tests existants

### J.1 Tests présents

Le fichier `tests/test_projet.py` contient quatre contrôles : (1) l’intervalle encadre la valeur centrale et le niveau est autorisé ; (2) une configuration de longueur/proppant plus élevés produit une estimation supérieure au défaut selon le bundle courant ; (3) les seuils de métriques sont respectés ; (4) le site Flask peut être exercé avec des réponses API simulées.

### J.2 Portée des tests

Ces tests vérifient quelques invariants et une intégration proxy simplifiée. Ils ne testent pas un serveur FastAPI réel, les erreurs d’authentification, les données mal formées, l’interface dans un navigateur, la sécurité, la compatibilité d’image Docker ou la couverture de tous les champs. Le test de tendance est propre au modèle fourni et ne devrait pas devenir une règle universelle si un nouveau modèle est entraîné.

### J.3 Stratégie complémentaire recommandée

- Test unitaire du Predictor sur types, champs manquants et valeurs extrêmes.
- Tests API avec clé valide/invalide, requête valide et réponse 422.
- Tests du routeur Flask sur timeout, 401, 422 et réponse invalide.
- Tests du stockage de l’historique avec une base temporaire.
- Test de contrat qui compare le nombre de champs du modèle et du schéma API.
- Test smoke Docker qui lance le conteneur puis appelle `/health`.
- Contrôle visuel responsive et clavier des onglets et curseurs.

La CI du dépôt prévoit déjà entraînement, pytest et construction Docker à chaque push ou pull request. Cela donne une bonne base automatisée, mais un build réussi n’équivaut pas à une validation métier.

## Annexe K — exploitation et procédures

### K.1 Démarrage local

1. Ouvrir un terminal dans le dossier `puits-ia`.
2. Créer puis activer l’environnement virtuel Python.
3. Installer les packages indiqués par `requirements.txt`.
4. Créer `.env` à partir du modèle et définir une clé secrète locale.
5. Vérifier la présence de `models/model.pkl` ou exécuter `python src/train.py`.
6. Lancer `uvicorn api.main:app --port 8000 --env-file .env` dans un terminal.
7. Lancer `flask --app web/app run --port 5001` dans un second terminal.
8. Ouvrir `http://localhost:5001` et vérifier que l’API répond à `/health`.

### K.2 Arrêt et sauvegarde

Arrêter les deux services avec Ctrl+C. L’historique est stocké dans `web/historique.db`. Le fichier `.env` contient un secret et doit rester local. Les modifications expérimentales du modèle devraient être associées à une copie versionnée du CSV ou gérées avec DVC.

### K.3 Docker Compose

Compose fournit deux conteneurs : api et web. Le service web utilise le nom réseau Docker `api` pour joindre le service de prédiction. Les variables d’environnement doivent être présentes dans `.env`. Les ports 8000 et 5001 sont publiés sur l’hôte. Pour une présentation, vérifier qu’aucun service local concurrent n’utilise ces ports.

### K.4 Observabilité

L’API écrit un journal de chaque requête réussie avec ID, version, EUR et durée. Un service réel demanderait aussi un compteur d’erreurs, latence p50/p95, ratio de réponses 401/422/5xx, disponibilité, dérive des entrées et journalisation sécurisée. Éviter de stocker des secrets ou des informations de puits non autorisées.

## Annexe L — fiche de démonstration et questions de jury

### L.1 Avant la soutenance

- Lancer l’application assez tôt et vérifier les deux processus.
- Préparer une capture d’écran de l’onglet Simulateur et du comparateur.
- Réinitialiser l’historique ou noter les lignes déjà présentes.
- Vérifier que la clé API n’apparaît dans aucun terminal projeté.
- Garder le scénario de base et les valeurs de variante dans une fiche de notes.
- Avoir le PPT et une copie PDF de secours si l’ordinateur le permet.

### L.2 Questions probables

**Pourquoi EUR plutôt que production quotidienne ?** Le CSV disponible contient une cible EUR mais pas une série temporelle de production mensuelle ; le périmètre suit donc ce que les données permettent.

**Pourquoi log-transformer la cible ?** Les valeurs positives et asymétriques sont modélisées sur une échelle logarithmique ; l’exponentielle restitue l’échelle EUR et peut améliorer la stabilité sur des écarts proportionnels.

**R² = 0,879 veut-il dire que le modèle est juste à 87,9 % ?** Non. R² décrit une proportion de variance expliquée par rapport à une baseline de moyenne dans le protocole de validation.

**Pourquoi trois modèles ?** Une régression centrale fournit l’estimation ponctuelle ; les modèles quantiles donnent des bornes qui sont ensuite élargies pour calibrer la couverture empirique.

**Le scénario 18,50 Bcf est-il un puits réel ?** Non. C’est une combinaison de paramètres utilisée comme démonstration du modèle, à l’intérieur des bornes marginales du CSV, sans identifiant de puits observé.

**L’application est-elle en temps réel ?** Non. Le flux en direct génère des entrées artificielles ; il illustre le mécanisme de prédiction et le graphique.

**Le modèle recommande-t-il une opération ?** Non. Il ne calcule ni coûts ni rentabilité, ne prouve pas de causalité et n’a pas de validation externe documentée.

**Que veut dire la barre d’influence ?** C’est la différence entre deux prédictions en changeant une seule variable entre ses p10 et p90, toutes les autres restant constantes. Ce n’est pas SHAP.

**Pourquoi utiliser une API séparée du site ?** Elle sépare interface et calcul, facilite la validation centralisée et permet à d’autres clients de réutiliser le service.

**Quelle est la principale amélioration ?** Vérifier la source, les unités et la représentativité du jeu, puis réaliser une validation externe sur un ensemble indépendant avec identifiants géologiques connus.

### L.3 Version courte de la démonstration (90 secondes)

« Le simulateur reçoit quatorze variables issues du jeu de données. Au départ, les valeurs sont les médianes des colonnes, donc il s’agit d’un scénario de référence synthétique. Le modèle prévoit environ 12,31 Bcf avec une fourchette de 11,51 à 13,69. Je passe la longueur latérale à 11 000 et la charge de proppant à 3 100 ; la prédiction devient environ 18,50 Bcf. Je peux enregistrer les deux cas et les comparer. La fourchette rappelle que le résultat est incertain. Il s’agit d’un outil exploratoire : le changement de la prédiction ne prouve pas que la modification causerait la même hausse sur le terrain. »

## Annexe M — registre des risques

| Risque | Probabilité / impact | Signal | Mesure de réduction |
|---|---|---|---|
| Unités mal interprétées | Moyenne / élevée | Valeurs impossibles à comparer aux références | Source primaire, dictionnaire et unités dans UI |
| Jeu non représentatif d’un nouveau bassin | Élevée / élevée | Erreurs fortes par région | Validation externe, rejet hors distribution |
| Fuite de données / groupes inadaptés | Moyenne / élevée | Scores validation supérieurs au terrain | Revoir les groupes, séparer bassin/puits indépendants |
| Intervalle mal calibré sur sous-groupes | Moyenne / élevée | Couverture variable par classe | Calibrage dédié et couverture conditionnelle |
| Scénario contrefactuel irréaliste | Élevée / moyenne | Combinaison rare dans les données | Alerte hors distribution, contraintes de domaine conjoint |
| Clé API exposée | Faible / élevée | Secret dans dépôt ou capture | Secret store, rotation et revue CI |
| Modèle obsolète | Moyenne / élevée | Dérive de données ou dépendances | Versionner modèle et données, suivi périodique |
| Confusion flux synthétique/réel | Moyenne / moyenne | Utilisateur interprète la vue comme télémétrie | Libellé explicite et données réelles séparées |

## Annexe N — éléments de conception produit à améliorer

### N.1 Unités visibles

Chaque libellé de curseur devrait afficher l’unité validée, son intervalle admissible et une infobulle d’explication. Tant qu’une unité reste ambiguë, la masquer ou l’annoter « unité à confirmer » plutôt que de donner une précision trompeuse. Le schéma géologique devrait indiquer « illustration » et éviter toute apparence d’imagerie de terrain authentique.

### N.2 Scénarios reproductibles

Un scénario devrait inclure un nom, date, version du modèle, version des données, tous les paramètres, EUR centrale, bornes et niveau. Les exports CSV/JSON peuvent alors servir à reproduire l’analyse. La comparaison pourrait afficher un tableau de différences des paramètres, pas uniquement l’écart de cible.

### N.3 Alerte de domaine

Les bornes univariées sont insuffisantes pour dire qu’une combinaison est similaire aux données d’entraînement. Une prochaine version pourrait mesurer une distance multivariée ou une densité locale, puis afficher une alerte « combinaison peu représentée » sans bloquer automatiquement l’exploration.

### N.4 Accessibilité

Les curseurs doivent conserver un label lisible, une valeur textuelle et un focus clavier visible. Les niveaux faible/moyen/élevé ne doivent pas être différenciés seulement par la couleur. Les graphiques doivent avoir un résumé textuel, les erreurs doivent être annoncées et les onglets doivent suivre le modèle clavier ARIA.

## Annexe O — matrice de traçabilité des objectifs

| Objectif | Composant / preuve dans le dépôt | État à présenter |
|---|---|---|
| Utiliser une cible EUR | `data/Chapter2_Shale_Gas_Wells_DataSet.csv` | Réalisé pour le dataset présent |
| Entraîner un modèle | `src/train.py`, `models/model.pkl` | Réalisé selon le pipeline local |
| Valider les performances | GroupKFold et `models/metrics.json` | Réalisé ; compléter analyse par pli |
| Exposer une API | `api/main.py` | Réalisé ; routes et clé API |
| Créer une interface | `web/app.py`, template | Réalisé ; simulateur interactif |
| Expliquer les variations | `src/predictor.py` | Réalisé avec variation univariée, pas SHAP local |
| Comparer et historiser | routes Flask / SQLite | Réalisé partiellement ; paramètres non persistés |
| Répéter le pipeline | DVC/MLflow/CI | Configuration présente ; dépend de l’environnement |
| Déployer en conteneur | Dockerfile / Compose | Configuration présente ; à démontrer localement |
| Décider une opération réelle | Aucune donnée de coût/terrain indépendante | Hors périmètre actuel |

## Annexe P — plan de pagination révisé pour le mémoire

Cette répartition vise environ 60 pages de contenu principal avec une mise en page académique, des figures produites par le projet et des annexes. Elle reste à ajuster selon la règle de l’école et le volume réellement obtenu dans Word.

| Pages indicatives | Contenu | Matériel à produire |
|---|---|---|
| 1–6 | Couverture, remerciements, résumés, mots-clés | Informations personnelles |
| 7–10 | Sommaire, liste figures/tableaux, glossaire | Champs et pagination Word |
| 11–15 | Introduction, contexte, problématique, objectifs | Schéma du besoin |
| 16–20 | Concepts et état de l’art | Sources correctement citées |
| 21–28 | Description des données et EDA | Histogrammes, corrélations, tableau statistique |
| 29–33 | Prétraitement et définition de la cible | Diagramme du pipeline de données |
| 34–40 | Modélisation, choix des paramètres et validation | Formules, protocole, comparaisons baselines |
| 41–45 | Architecture, API et contrat de données | Diagrammes de composants et séquence |
| 46–50 | Interface, scénarios, historique et ergonomie | Captures d’écran commentées |
| 51–54 | MLOps, CI, Docker, DVC, MLflow | Extraits de configuration et captures de runs |
| 55–57 | Résultats, analyse, démonstration | Figures prédiction/résidu et protocole live |
| 58–60 | Discussion, conclusion, perspectives | Synthèse et recommandations |

Les annexes techniques — contrat JSON, guide d’installation, tests, configuration, FAQ soutenance — pourront suivre après la page 60 si l’école ne les inclut pas dans le compte principal.
