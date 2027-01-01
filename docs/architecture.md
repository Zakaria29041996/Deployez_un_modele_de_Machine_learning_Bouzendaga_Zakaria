# Architecture

## Vue générale

```mermaid
flowchart LR
    Client[Client HTTP] --> API[FastAPI]
    API --> Validation[Pydantic]
    Validation --> Service[ModelService]
    Service --> ElasticNet[ElasticNet]
    ElasticNet --> Inverse[expm1]
    Service --> SQL[SQLAlchemy]
    SQL --> Postgres[(PostgreSQL)]
    API --> Swagger[Swagger/OpenAPI]
```

## Flux `/predict`

1. Le client envoie un JSON contenant les 15 features.
2. Pydantic vérifie les types, bornes et champs obligatoires.
3. FastAPI crée une ligne `prediction_requests` avec les inputs JSON.
4. `ModelService` prédit avec le pipeline ElasticNet sur l’échelle log.
5. `expm1` transforme la sortie en kBtu.
6. FastAPI crée une ligne `predictions` liée à la requête.
7. L’API retourne `request_id` et la prédiction.

## Choix techniques

- FastAPI : génération automatique de documentation OpenAPI et validation par Pydantic.
- ElasticNet : modèle linéaire régularisé plus stable et interprétable que les tests à base d’arbres.
- SQLAlchemy : accès PostgreSQL Python sans SQL directement dans les endpoints.
- PostgreSQL : persistance longue durée des demandes et prédictions.
- Docker Compose : environnement PostgreSQL reproductible localement.

## Base de données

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

    PREDICTION_REQUESTS ||--|| PREDICTIONS : génère
```
