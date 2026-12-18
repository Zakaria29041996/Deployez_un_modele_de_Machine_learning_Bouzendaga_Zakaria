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

## API FastAPI

L’API charge le modèle sérialisé `elasticnet_energy_model.joblib` au démarrage.

### Lancer l’API localement

```bash
uv run uvicorn app.main:app --reload
```

Documentation interactive : <http://127.0.0.1:8000/docs>

### Endpoints

#### `GET /health`

Vérifie que l’application est démarrée et que le modèle est chargé.

Réponse :

```json
{
  "status": "ok",
  "model_loaded": true
}
```

#### `POST /predict`

Reçoit les caractéristiques d’un bâtiment non résidentiel et retourne la consommation annuelle prédite en kBtu.

Les données sont validées par Pydantic. Les champs supplémentaires sont rejetés et les champs obligatoires absents entraînent une réponse HTTP `422`.

```bash
curl -X POST http://127.0.0.1:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "Neighborhood": "BALLARD",
    "NumberofBuildings": 1,
    "LargestPropertyUseType": "Office",
    "SecondLargestPropertyUseType": "Aucun",
    "SecondLargestPropertyUseTypeGFA": 0,
    "ThirdLargestPropertyUseType": "Aucun",
    "ThirdLargestPropertyUseTypeGFA": 0,
    "nb_usages": 1,
    "has_gas": 1,
    "has_steam": 0,
    "AgeBatiment": 30,
    "SurfaceParEtage": 50000,
    "RatioParking": 0.1,
    "RatioUsagePrincipal": 1,
    "LogSurface": 12
  }'
```

Réponse exemple :

```json
{
  "predicted_site_energy_kbtu": 9365606.57771415
}
```
