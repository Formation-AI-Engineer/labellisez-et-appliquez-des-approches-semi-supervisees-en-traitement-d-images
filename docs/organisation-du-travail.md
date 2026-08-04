# Organisation du travail — Projet 10 (semi-supervisé en traitement d'images)

## 1. Principe directeur (hérité du Projet 9) : le fond avant la forme

Les livrables finaux sont deux notebooks et un support, mais le raisonnement se
construit d'abord ici, dans `docs/` : choix méthodologiques, métriques, chiffres du
passage à l'échelle. Les notebooks implémentent, le support restitue — les documents
de travail servent ensuite de notes pour les 10 minutes de discussion.

## 2. Structure du dossier

```
Projet10/
├── *.pdf                        # consignes OpenClassrooms (3 PDF)
├── docs/
│   ├── comprehension-mission.md # ✅ fait — contexte, étapes, contraintes, DoD
│   ├── organisation-du-travail.md
│   ├── plan-de-taches.md        # suivi d'avancement, tâche par tâche (à cocher)
│   └── (à venir : choix-methodo.md, passage-a-echelle.md, préparation soutenance)
├── data/                        # dataset (non versionné) — voir data/README.md
├── notebooks/
│   ├── 1_exploration_features_clustering.ipynb   # livrable 1 (travail)
│   └── 2_approche_semi_supervisee.ipynb          # livrable 2 (travail)
├── assets/                      # figures pour le support
├── livrables/                   # copies finales nommées Camara_Lamine_n_..._072026
├── pyproject.toml               # environnement uv
└── README.md
```

## 3. Ordre de travail (dicté par les dépendances)

1. **Environnement + données** : `uv sync`, télécharger le zip de la mission,
   le déposer dans `data/` (voir `data/README.md`), premier tour d'exploration.
2. **Notebook 1 — exploration → features → clustering** :
   - exploration (résolution, canaux, structure, qualité) ;
   - preprocessing + extraction ResNet (couches gelées) ;
   - ⚠️ **isoler le jeu de test final dès cette étape** (avant tout clustering),
     pour que la comparaison de l'étape 4 soit propre ;
   - standardisation, PCA/t-SNE, K-Means + DBSCAN, choix justifié ;
   - ARI vs labels forts, labellisation faible du non-labellisé.
3. **Notebook 2 — semi-supervisé** :
   - splits équilibrés, test jamais vu ;
   - baseline supervisée (labels forts seuls) ;
   - protocole semi-supervisé (faible puis fort) ;
   - comparaison chiffrée (recall/F1, matrices de confusion), visualisations.
4. **Chiffrage passage à l'échelle** (docs) : coût d'inférence pour 4 M d'images,
   conditions de faisabilité pour tenir les 5 000 €.
5. **Support de présentation** (15 slides max) : trame → relecture → export.
6. **Préparation soutenance** : script minuté 15 min, questions/objections de
   « Clara », fiche d'autoévaluation.

## 4. Garde-fous méthodologiques (à vérifier en continu)

- [ ] Jeux « faiblement » et « fortement » labellisés jamais mélangés.
- [ ] Test set gelé au début, jamais vu par aucun modèle évalué.
- [ ] Plusieurs algorithmes testés (clustering ; variantes côté modèle).
- [ ] Métriques justifiées par l'erreur la plus grave (FN → recall/F1).
- [ ] Definition of done écrite et suivie (comprehension-mission.md §5).
- [ ] Graphiques lisibles (titres, axes, légendes) — critère explicite du référentiel.

## 5. Checklist de dépôt

- [ ] `Camara_Lamine_1_Notebook_072026.ipynb` — features + preprocessing +
      non-supervisé + clustering
- [ ] `Camara_Lamine_2_Notebook_072026.ipynb` — approche semi-supervisée
- [ ] `Camara_Lamine_3_Support_072026.pdf` (ou .pptx) — 15 slides max
- [ ] Zip `Titre_du_projet_Camara_Lamine` déposé sur la plateforme
- [ ] Fiche d'autoévaluation complétée avant la session mentor
