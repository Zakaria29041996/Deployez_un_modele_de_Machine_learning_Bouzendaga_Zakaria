# Maintenance

## Mise à jour du code

1. Partir de `dev`.
2. Créer une branche `feature/<nom>`.
3. Ajouter ou modifier les tests.
4. Exécuter localement les tests et la couverture.
5. Pousser la branche.
6. Ouvrir une pull request vers `dev`.
7. Attendre que GitHub Actions réussisse.
8. Fusionner après revue.

## Mise à jour du modèle

Une nouvelle formation est recommandée lorsque :

- le jeu de données change significativement ;
- les performances mesurées diminuent ;
- de nouvelles features fiables deviennent disponibles ;
- les règles métier évoluent.

Avant remplacement de `.joblib` :

1. réaliser le nouveau découpage train/test ;
2. comparer plusieurs modèles ou réglages ;
3. documenter les nouvelles métriques ;
4. tester 20 lignes représentatives du dataset ;
5. mettre à jour la version du modèle ;
6. sauvegarder les anciennes versions afin de permettre un retour arrière.

## Mise à jour PostgreSQL

- utiliser les scripts SQL versionnés ;
- éviter `create_all()` comme mécanisme principal ;
- tester les migrations sur une base vide puis sur une copie ;
- sauvegarder les données avant toute modification destructive.

## Mise à jour de la documentation

```bash
uv run mkdocs serve
uv run mkdocs build
```

Le dossier généré `site/` ne doit pas être committé.

## Surveillance

À surveiller dans une version déployée :

- disponibilité `/health` ;
- nombre d’erreurs HTTP `422` ;
- erreurs SQL/SQLAlchemy ;
- temps de réponse `/predict` ;
- distribution des prédictions ;
- dérive des données d’entrée ;
- taille de PostgreSQL et nombre de requêtes.

## Secrets

Les mots de passe réels ne doivent jamais apparaître dans :

- `pyproject.toml` ;
- `compose.yaml` ;
- GitHub Actions ;
- les scripts SQL ;
- les logs.

Ils devront être fournis via `.env` local ou les environnements/secrets GitHub.
