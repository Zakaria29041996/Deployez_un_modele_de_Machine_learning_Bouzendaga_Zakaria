# Déploiement

## État actuel

Le POC est configuré pour fonctionner localement. Il ne possède pas encore de CD, de Dockerfile API ou d’environnement de production.

## Déploiement futur

Une mise en production devra prévoir :

1. un `Dockerfile` pour FastAPI ;
2. un service PostgreSQL managé ou conteneurisé ;
3. des environnements GitHub `dev`, `test` et `prod` ;
4. des secrets `DATABASE_URL`, mot de passe PostgreSQL et variables applicatives ;
5. une étape CI réussie avant déploiement ;
6. un CD vers une plateforme choisie ;
7. un domaine HTTPS et des sauvegardes PostgreSQL ;
8. une surveillance et des alertes.

## Conteneurisation minimale prévue

```text
Client
  -> API FastAPI en conteneur
  -> PostgreSQL en conteneur ou service managé
```

## Séparation des environnements

- développement : machine locale et base locale ;
- test : PostgreSQL temporaire GitHub Actions ;
- production : base persistante distante, secrets et sauvegardes.

## Contrôle avant déploiement

- tous les tests doivent réussir ;
- la couverture doit être évaluée ;
- l’artefact modèle doit être fixé à une version connue ;
- les migrations SQL doivent être testées ;
- le modèle doit être vérifié sur des cas représentatifs ;
- `/health` doit répondre ;
- `/predict` doit être testé sur l’environnement final.
