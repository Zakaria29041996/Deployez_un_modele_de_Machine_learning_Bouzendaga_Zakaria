# Présentation

Ce projet fournit un POC complet pour prédire la consommation annuelle d’un bâtiment non résidentiel à partir de ses caractéristiques structurantes.

## Composants

- FastAPI pour les endpoints HTTP ;
- Pydantic pour valider les entrées ;
- ElasticNet pour prédire la consommation ;
- PostgreSQL pour importer le dataset et tracer les échanges ;
- SQLAlchemy pour accéder aux tables ;
- Docker Compose pour l’environnement PostgreSQL local ;
- Pytest et GitHub Actions pour les tests automatiques.

## Documentation rapide

- Lancez l’API avec `uv run uvicorn app.main:app --reload`.
- Consultez Swagger sur `http://127.0.0.1:8000/docs`.
- Lancez PostgreSQL avec `docker compose up -d postgres`.
- Lancez les tests avec `uv run pytest -v`.
