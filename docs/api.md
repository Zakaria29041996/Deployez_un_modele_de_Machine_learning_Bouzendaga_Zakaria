# API FastAPI

L’API est documentée automatiquement par Swagger/OpenAPI.

- Swagger : `http://127.0.0.1:8000/docs`
- OpenAPI JSON : `http://127.0.0.1:8000/openapi.json`

## Démarrage

```bash
uv run uvicorn app.main:app --reload
```

## `GET /health`

Vérifie que l’application démarre et que le modèle a été chargé.

Réponse :

```json
{
  "status": "ok",
  "model_loaded": true
}
```

## `POST /predict`

### Entrée

Le corps JSON doit contenir les 15 features validées par Pydantic :

- `Neighborhood`
- `NumberofBuildings`
- `LargestPropertyUseType`
- `SecondLargestPropertyUseType`
- `SecondLargestPropertyUseTypeGFA`
- `ThirdLargestPropertyUseType`
- `ThirdLargestPropertyUseTypeGFA`
- `nb_usages`
- `has_gas`
- `has_steam`
- `AgeBatiment`
- `SurfaceParEtage`
- `RatioParking`
- `RatioUsagePrincipal`
- `LogSurface`

### Exemple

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

### Sortie

```json
{
  "request_id": 1,
  "predicted_site_energy_kbtu": 9365606.57771415
}
```

## Validation

Pydantic retourne HTTP `422` si :

- un champ obligatoire manque ;
- une valeur numérique est négative ;
- `has_gas` ou `has_steam` dépasse `0` ou `1` ;
- une valeur NaN est envoyée ;
- un champ inconnu est ajouté ;
- une chaîne obligatoire est vide.

## Traçabilité

Chaque appel valide crée :

- une ligne dans `prediction_requests` contenant les inputs JSON ;
- une ligne dans `predictions` contenant la sortie et `request_id` ;
- une réponse API contenant `request_id`.
