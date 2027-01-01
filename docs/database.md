# Base de données

## PostgreSQL local

PostgreSQL est lancé avec Docker Compose :

```bash
docker compose up -d postgres
docker compose ps
```

## Tables

### `building_dataset`

Contient les 3376 lignes du jeu CSV brut, chargées avec les scripts SQL.

### `prediction_requests`

Garde les données JSON envoyées au modèle :

- `id` : identifiant unique ;
- `features` : JSONB des 15 features ;
- `created_at` : date de la requête.

### `predictions`

Garde la sortie du modèle :

- `id` : identifiant unique ;
- `request_id` : clé étrangère vers une requête ;
- `predicted_site_energy_kbtu` : prédiction réelle ;
- `model_name` : nom du modèle ;
- `model_version` : version éventuelle ;
- `created_at` : date de la prédiction.

Chaque requête possède une seule prédiction grâce à l’unicité de `request_id`.

## Initialisation

```bash
docker compose --env-file .env.example exec -T postgres \
  psql -v ON_ERROR_STOP=1 -U energy_app -d energy -f /sql/01_create_tables.sql

docker compose --env-file .env.example exec -T postgres \
  psql -v ON_ERROR_STOP=1 -U energy_app -d energy -f /sql/02_import_data.sql
```

Une base vierge initialise aussi les scripts placés dans `docker-entrypoint-initdb.d`.

## Choix techniques

- SQL est utilisé comme source de vérité du schéma.
- SQLAlchemy effectue les opérations applicatives.
- `JSONB` permet de conserver les inputs structurés.
- Les scripts SQL évitent les créations implicites selon l’environnement.

## Sécurité

- ne jamais committer le vrai mot de passe ;
- remplacer `change-me` avant tout partage ou déploiement ;
- limiter les droits applicatifs au strict nécessaire ;
- sauvegarder régulièrement les données en production.
