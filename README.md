## Modèle

Le projet utilise un modèle ElasticNet optimisé avec une recherche par grille.

Il apprend à prédire la cible `SiteEnergyUse(kBtu)` sur les bâtiments non résidentiels.

Pendant l’entraînement, la cible est transformée avec :

```python
y_train = np.log1p(train_df["SiteEnergyUse(kBtu)"])
```

## Pipeline CI

La CI GitHub Actions est définie dans `.github/workflows/ci.yml`. Elle est déclenchée sur les changements vers `main`, `dev` et les branches `feature/**`, ainsi que pour les pull requests vers `main` ou `dev`.

Elle exécute automatiquement :

1. l’installation de Python 3.12 avec `uv`;
2. la synchronisation verrouillée des dépendances avec `uv sync --locked`;
3. les tests du dépôt avec `uv run pytest -v`.

## Tests locaux

```bash
uv lock
uv sync --locked
uv run pytest -v
```

## Configuration locale

Copiez le modèle d’environnement sans enregistrer vos secrets réels dans Git :

```bash
cp .env.example .env
```

Les variables réelles doivent rester dans `.env`, les secrets GitHub Actions ou la plateforme de déploiement. Elles ne doivent jamais être ajoutées au dépôt.
