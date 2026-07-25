# Données — projet BrainScanAI

Le dataset est fourni par la mission OpenClassrooms (mail de Clara, « fichier Zip ») :

- radiographies cérébrales au format **PNG** + métadonnées anonymisées ;
- documentation technique sur le format des images ;
- labels partiels **normal / cancéreux** annotés par les partenaires hospitaliers.

## Mise en place

1. Télécharger le zip depuis la page de la mission (Option B) sur OpenClassrooms.
2. Le décompresser ici :

```
data/
├── raw/          # contenu du zip tel quel (images + métadonnées + labels)
└── processed/    # features extraites, splits, labels faibles (générés par les notebooks)
```

> Ce dossier est **exclu du versioning git** (données médicales, volumineuses).
> Seul ce README est suivi.
