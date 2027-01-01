# Déploiement d’un modèle de consommation énergétique

Ce projet expose et trace les prédictions d’un modèle ElasticNet déjà entraîné, estimant la consommation annuelle totale d’un bâtiment non résidentiel. L’entraînement est réalisé dans le notebook d’analyse ; l’application charge uniquement l’artefact `elasticnet_energy_model.joblib`.

## Objectif

- prédire `SiteEnergyUse(kBtu)` ;
- exposer les prédictions avec FastAPI ;
- enregistrer les entrées et sorties dans PostgreSQL ;
- automatiser les tests avec Pytest et GitHub Actions ;
- préparer un POC reproductible avec Docker Compose.

## Modèle retenu

Le modèle final est un ElasticNet entraîné sur `log1p(SiteEnergyUse(kBtu))`. Les prédictions sont transformées avec `expm1` pour retrouver les kBtu.

Résultats principaux :

- validation croisée ElasticNet : R² = 0,732 ;
- test : R² = 0,670 ;
- test : MAE = 0,503 en échelle log ;
- test : RMSE = 0,676 en échelle log.

## Déploiement local

À ce stade, l’application n’est pas déployée sur un serveur public ni sur une plateforme cloud. Elle fonctionne uniquement en local avec Uvicorn, Docker Compose et PostgreSQL.

- API locale : `http://127.0.0.1:8000`
- Swagger local : `http://127.0.0.1:8000/docs`
- PostgreSQL local : port `5432`

## Architecture

```text
Client HTTP
  -> FastAPI /predict
  -> validation Pydantic
  -> ElasticNet
  -> inverse log1p/expm1
  -> SQLAlchemy
  -> PostgreSQL
  -> réponse HTTP avec request_id
```

Voir `docs/architecture.md`.

## Structure du dépôt

```text
app/                 API, schémas, modèle et accès PostgreSQL
data/                 dataset brut et données transformées
sql/                  scripts PostgreSQL
 tests/               tests unitaires et fonctionnels
.github/workflows/    CI GitHub Actions
docs/                 documentation MkDocs
elasticnet_energy_model.joblib
compose.yaml
pyproject.toml
uv.lock
README.md
```

## Installation

Prérequis : Docker Desktop, `uv` et Git.

```bash
cp .env.example .env
uv sync --locked
docker compose --env-file .env.example up -d postgres
docker compose --env-file .env.example ps
```

Initialiser les tables et importer le CSV :

```bash
docker compose --env-file .env.example exec -T postgres \
  psql -v ON_ERROR_STOP=1 -U energy_app -d energy -f /sql/01_create_tables.sql

docker compose --env-file .env.example exec -T postgres \
  psql -v ON_ERROR_STOP=1 -U energy_app -d energy -f /sql/02_import_data.sql
```

## Lancer l’API

```bash
uv run uvicorn app.main:app --reload
```

Swagger : <http://127.0.0.1:8000/docs>

## Endpoint de prédiction

`POST /predict` attend les 15 features du modèle et retourne la consommation en kBtu ainsi que l’identifiant de la requête.

```bash
curl -X POST http://127.0.0.1:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "Neighborhood":"BALLARD",
    "NumberofBuildings":1,
    "LargestPropertyUseType":"Office",
    "SecondLargestPropertyUseType":"Aucun",
    "SecondLargestPropertyUseTypeGFA":0,
    "ThirdLargestPropertyUseType":"Aucun",
    "ThirdLargestPropertyUseTypeGFA":0,
    "nb_usages":1,
    "has_gas":1,
    "has_steam":0,
    "AgeBatiment":30,
    "SurfaceParEtage":50000,
    "RatioParking":0.1,
    "RatioUsagePrincipal":1,
    "LogSurface":12
  }'
```

## Tests

```bash
DATABASE_URL="postgresql+psycopg://energy_app:change-me@localhost:5432/energy" \
uv run pytest --cov=app --cov-report=term-missing --cov-report=xml -v
```

La suite couvre l’API, Pydantic, l’artefact modèle, le service de prédiction, la configuration et PostgreSQL.

## CI/CD

GitHub Actions exécute les tests à chaque push vers `main`, `dev` ou `feature/**`, et pour les pull requests vers `main` ou `dev`.

Le CD n’est pas encore configuré : il faudra ajouter Docker, un environnement de destination, les secrets PostgreSQL et un déploiement automatisé.

## Documentation MkDocs

```bash
uv run mkdocs serve
```

Documentation disponible sur <http://127.0.0.1:8000>.

Pages :

- `docs/architecture.md`
- `docs/model.md`
- `docs/api.md`
- `docs/database.md`
- `docs/testing.md`
- `docs/maintenance.md`

## Sécurité

- `.env` est ignoré par Git ;
- `.env.example` ne contient que des valeurs locales fictives ;
- les vrais mots de passe doivent être gardés hors du dépôt ;
- les données confidentielles ne doivent pas être publiées.
