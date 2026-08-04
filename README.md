# Projet 10 — Labellisez et appliquez des approches semi-supervisées en traitement d'images

Mission fictive (Option B) : **BrainScanAI** chez **CurelyticsIA** (e-santé).
Détection de tumeurs cérébrales sur IRM : la majorité des radios n'est pas
labellisée, un petit sous-ensemble est annoté normal/cancéreux par des radiologues.

> Projet OpenClassrooms — consignes dans les 3 PDF à la racine.
> Compréhension détaillée : [`docs/comprehension-mission.md`](docs/comprehension-mission.md)
> · Plan de travail : [`docs/organisation-du-travail.md`](docs/organisation-du-travail.md)
> · Suivi des tâches : [`docs/plan-de-taches.md`](docs/plan-de-taches.md)

## La mission en bref

1. **Explorer** les radiographies (résolution, canaux, qualité, labels partiels).
2. **Extraire des features** avec un modèle pré-entraîné (ResNet, couches gelées).
3. **Clustering** (K-Means, DBSCAN + PCA/t-SNE, k=2) → labellisation « faible »
   des images non annotées, contrôlée par **score ARI** contre les labels forts.
4. **Semi-supervisé** : CNN entraîné sur labels faibles puis forts, comparé au
   supervisé seul — métriques choisies pour le contexte médical (**recall/F1**,
   le faux négatif étant l'erreur la plus grave).
5. **Recommander** : gain du semi-supervisé + faisabilité du passage à l'échelle
   (**4 M d'images à labelliser pour 5 000 €**).

## Démarrage

```bash
uv sync                      # environnement (torch, torchvision, scikit-learn…)
# Déposer le dataset de la mission dans data/raw/ (voir data/README.md)
uv run jupyter lab           # puis notebooks/1_... et notebooks/2_...
```

## Livrables (dépôt : zip `Titre_du_projet_Camara_Lamine`)

| # | Fichier | Contenu |
|---|---|---|
| 1 | `Camara_Lamine_1_Notebook_072026.ipynb` | features, preprocessing, analyse non supervisée, clustering |
| 2 | `Camara_Lamine_2_Notebook_072026.ipynb` | approche semi-supervisée |
| 3 | `Camara_Lamine_3_Support_072026.pdf` | présentation, 15 slides max |

Soutenance : 15 min de présentation (±5), 10 min de discussion (l'évaluateur joue
Clara, la responsable Data Science), 5 min de débrief.
