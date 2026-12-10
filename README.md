## Modèle

Le projet utilise un modèle ElasticNet optimisé avec une recherche par grille.

Il apprend à prédire la cible `SiteEnergyUse(kBtu)` sur les bâtiments non résidentiels.

Pendant l’entraînement, la cible est transformée avec :

```python
y_train = np.log1p(train_df["SiteEnergyUse(kBtu)"])
