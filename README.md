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

## Dataset et PostgreSQL

Le jeu complet utilisé pour l’entraînement est conservé dans :

```text
data/raw/2016_Building_Energy_Benchmarking.csv
```

Les scripts SQL sont dans `sql/` :

- `sql/01_create_tables.sql` crée la table `building_dataset` ainsi que les tables de traçabilité `prediction_requests` et `predictions`.
- `sql/02_import_data.sql` importe le CSV dans `building_dataset`.

Les sorties transformées ou nettoyées pourront être placées dans `data/processed/`.

### PostgreSQL local avec Docker

Docker Desktop doit être démarré. L’environnement local peut être créé à partir de l’exemple versionné :

```bash
cp .env.example .env
docker compose up -d postgres
docker compose ps
```

Le conteneur `energy-postgres` expose PostgreSQL sur le port `5432`. Il utilise un volume Docker persistant pour conserver la base entre les redémarrages.

Créer les tables puis importer les données dans le conteneur PostgreSQL avec :

```bash
docker compose --env-file .env.example exec -T postgres \
  psql -v ON_ERROR_STOP=1 -U energy_app -d energy -f /sql/01_create_tables.sql

docker compose --env-file .env.example exec -T postgres \
  psql -v ON_ERROR_STOP=1 -U energy_app -d energy -f /sql/02_import_data.sql
```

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
  "request_id": 1,
  "predicted_site_energy_kbtu": 9365606.57771415
}
```

## Rapport de couverture

Pour mesurer la couverture des modules `app/` :

```bash
DATABASE_URL="postgresql+psycopg://energy_app:change-me@localhost:5432/energy" \
uv run pytest --cov=app --cov-report=term-missing --cov-report=html -v
```

Le rapport HTML est généré dans `htmlcov/`. Ce dossier est ignoré par Git et ne doit pas être committé.

### Schéma de la base de données

```mermaid
erDiagram
    BUILDING_DATASET {
        text ose_building_id
        text neighborhood
        text largest_property_use_type
        text site_energy_use_kbtu
    }

    PREDICTION_REQUESTS {
        bigint id PK
        jsonb features
        timestamptz created_at
    }

    PREDICTIONS {
        bigint id PK
        bigint request_id FK
        double_precision predicted_site_energy_kbtu
        text model_name
        text model_version
        timestamptz created_at
    }

    PREDICTION_REQUESTS ||--|| PREDICTIONS : "génère"
```

`building_dataset` contient le jeu brut complet importé. `prediction_requests` garde les données reçues en JSON et `predictions` garde la sortie liée à chaque requête.

### Flux d’une prédiction

```text
Client HTTP
  -> validation Pydantic
  -> insertion de prediction_requests
  -> exécution du modèle ElasticNet
  -> insertion de predictions
  -> réponse HTTP avec request_id et prédiction kBtu
```
