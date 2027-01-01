# Tests

## Outil

La suite utilise Pytest et pytest-cov.

## Exécution locale

```bash
DATABASE_URL="postgresql+psycopg://energy_app:change-me@localhost:5432/energy" \
uv run pytest --cov=app --cov-report=term-missing --cov-report=html -v
```

## Suites actuelles

- API : `/health` et `/predict` ;
- Pydantic : champs négatifs, NaN, 0/1, chaîne vide ;
- artefact modèle : chargement, cible, features, inverse log ;
- service modèle : prédiction sur valeurs artificielles et données réelles ;
- modèle : seuil de score CV enregistré ;
- PostgreSQL : import des 3376 lignes et traçabilité API.

## Couverture

La couverture actuelle couvre 100 % des lignes des modules `app/` lors de la suite locale. Cette mesure vérifie l’exécution du code, mais pas automatiquement la qualité métier complète.

## Cas limites à ajouter

- valeurs numériques dans les limites exactes ;
- catégories entièrement inconnues ;
- bâtiments d’âges ou surfaces improbables ;
- indisponibilité PostgreSQL ;
- artefact modèle absent ou invalide ;
- données du CSV avec valeurs manquantes ;
- comparaison entre plusieurs jeux représentatifs.

## CI

GitHub Actions exécute les tests sur les branches configurées avec PostgreSQL 16 temporaire. Elle produit aussi un rapport XML de couverture.
