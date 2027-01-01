# Modèle

## Jeu de données

Le fichier `data/raw/2016_Building_Energy_Benchmarking.csv` contient 3376 lignes du jeu Seattle 2016.

La cible retenue est `SiteEnergyUse(kBtu)`. Les lignes hors périmètre, les relevés non conformes, les incohérences métier et les valeurs extrêmes de cible ont été filtrés pendant l’exploration et la préparation.

## Transformation

La cible est transformée par :

```python
y = np.log1p(target)
```

L’ElasticNet apprend donc sur une cible logarithmique. La sortie est inversée par :

```python
prediction_kbtu = np.expm1(prediction_log)
```

## Modèle retenu

ElasticNet combine les pénalités L1 et L2. Les meilleurs hyperparamètres enregistrés sont :

- `alpha = 0.01` ;
- `l1_ratio = 0.5` ;
- `fit_intercept = True`.

## Performances

Les performances documentées sont :

- meilleure validation croisée : R² = 0,732 ;
- test : R² = 0,670 ;
- test : MAE = 0,503 en échelle log ;
- test : RMSE = 0,676 en échelle log.

Une erreur de 0,5 en échelle log correspond approximativement à un facteur multiplicatif de 1,65 sur la consommation.

## Features principales

Les features attendues par l’API sont les 15 colonnes enregistrées dans l’artefact `elasticnet_energy_model.joblib`, notamment :

- quartier ;
- usage principal et usages secondaires ;
- nombre de bâtiments ;
- surfaces dérivées ;
- âge du bâtiment ;
- ratios de parking et d’usage principal ;
- présence de gaz et vapeur ;
- logarithme de la surface.

## Limites

- les modèles testés plafonnent autour d’un R² test de 0,67 ;
- la prédiction peut être moins précise pour les bâtiments rares ou atypiques ;
- les indicateurs `has_gas` et `has_steam` proviennent de données potentiellement liées à la consommation ;
- de nouvelles informations structurelles seraient nécessaires pour améliorer significativement le modèle.

## Mise à jour

Une nouvelle formation doit être réalisée lorsque :

- les données deviennent obsolètes ;
- le modèle perd en performance sur des données récentes ;
- de nouvelles features fiables sont disponibles ;
- les règles métier changent.

Toute nouvelle version doit mettre à jour l’artefact `.joblib` et ajouter des tests sur des données représentatives.
