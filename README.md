# Simulateur de turboréacteur

Programme Python qui calcule les performances d'un turboréacteur simple flux : poussée, consommation et rendements.

![Poussée et consommation selon le taux de compression](resultats/etude_taux.png)

## Contexte

Projet réalisé pour le TP « Utiliser GitHub pour gérer et suivre un projet informatique » de Culture Numérique 3 (EPF, 2e année, 2026-2027). Le sujet a été choisi pour son lien avec les moteurs d'avion.

## Objectifs

- Calculer le cycle d'un turboréacteur à partir de quelques données d'entrée.
- Comprendre l'effet du taux de compression et de la température d'entrée turbine.
- Suivre le développement avec Git et GitHub, étape par étape.

## Fonctionnalités

1. **Performances du moteur** à une altitude et un Mach donnés : température et pression à chaque section, poussée, consommation, rendements.
2. **Étude du taux de compression** de 2 à 40, pour trois températures d'entrée turbine. Les résultats sont enregistrés en CSV et en graphique dans `resultats/`.
3. **Contrôle des saisies** : une valeur absurde est refusée avec un message clair.

## Technologies

- Python 3.9 ou plus récent
- matplotlib, uniquement pour le graphique (le reste fonctionne sans)
- unittest, inclus dans Python, pour les tests
- Git et GitHub

## Installation et exécution

```bash
git clone <adresse-du-dépôt>
cd simulateur-turboreacteur
pip install matplotlib
python src/main.py
```

Appuyer sur Entrée garde la valeur proposée entre crochets.

Lancer les tests :

```bash
python -m unittest discover -s tests
```

## Organisation

| Fichier | Rôle |
|---|---|
| `src/atmosphere.py` | Température et pression de l'air selon l'altitude |
| `src/turboreacteur.py` | Calcul du cycle du moteur |
| `src/etude.py` | Étude du taux de compression, CSV et graphique |
| `src/main.py` | Menu dans la console |
| `tests/` | 13 tests automatiques |
| `resultats/` | Fichiers produits par l'étude |

## Limites du modèle

- Le débit d'air est fixé par l'utilisateur. Sur un vrai moteur, il baisse avec l'altitude.
- La tuyère est supposée adaptée : les gaz sortent à la pression extérieure.
- Les chaleurs massiques sont constantes, une valeur pour l'air et une pour les gaz brûlés.
- Le moteur par défaut est fictif, ce n'est pas un modèle existant.

## Auteur

Adam Zoubir, EPF.
