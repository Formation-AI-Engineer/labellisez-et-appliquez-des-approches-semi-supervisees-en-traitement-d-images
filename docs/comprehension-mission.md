# Compréhension de la mission — Projet 10

> Projet OpenClassrooms : **« Labellisez et appliquez des approches semi-supervisées
> en traitement d'images »** (40 h) — Option B, mission fictive.
> Sources : les 3 PDF de consigne à la racine du projet.

## 1. Le contexte

Je suis **Data Scientist junior en Computer Vision** chez **CurelyticsIA**, startup
e-santé qui développe des solutions IA d'aide à l'analyse d'images médicales (IRM).

Nouveau projet R&D : **BrainScanAI** — explorer l'automatisation de la **détection de
tumeurs du cerveau**. Un ensemble conséquent de radios a été collecté :

- la **majorité des images n'a aucun étiquetage** ;
- un **sous-ensemble limité** a été annoté par des radiologues experts
  (**normal / cancéreux**).

La commanditaire est **Clara Martin, responsable Data Science** (c'est le rôle que
jouera l'évaluateur à la soutenance). Son mail fixe le cadre :

- Données : radiographies **PNG + métadonnées anonymisées**, documentation technique
  du format, liste restreinte de labels (normal/cancéreux).
- **Budget labellisation par IA : 300 € pour ce dataset.**
- Question business finale : **passage à l'échelle — 4 millions d'images à labelliser
  pour 5 000 €. Faisable ? Sous quelles conditions ?**

## 2. La mission en 4 étapes

### Étape 1 — Import et exploration du jeu de radiographies

- Charger le dataset, explorer visuellement : résolution, canaux de couleur,
  structure des fichiers, qualité et cohérence.
- Travailler sur un **échantillon réduit** pour les premières itérations.
- Résultat attendu : vue d'ensemble du dataset, images d'exemple, observations notées.

### Étape 2 — Preprocessing et extraction de features

- Préparer les images : **redimensionnement, normalisation** (adaptés au modèle).
- Extraire des **embeddings visuels** avec un modèle pré-entraîné
  (**ResNet ou équivalent**), **couches convolutionnelles gelées** (pas de
  réentraînement : le CNN sert d'extracteur de features).
- Éventuellement comparer plusieurs couches d'extraction.
- Résultat attendu : un vecteur de features par image, sauvegardé dans un tableau
  exploitable (numpy/parquet).

### Étape 3 — Analyse non supervisée (clustering → labellisation « faible »)

- **Standardiser** les features.
- Réduction de dimension : **PCA / t-SNE** (pour la visualisation).
- Clustering : **K-Means, DBSCAN** (tester plusieurs méthodes), avec **k = 2**
  (même nombre de groupes que le jeu labellisé : normal / cancéreux).
- But : attribuer un label **« faible »** (non supervisé) aux images non labellisées.
- Contrôle : **score ARI** (Adjusted Rand Index) entre les clusters et les labels
  « forts » disponibles — sans s'attendre à un résultat parfait.
- Résultat attendu : graphes 2D des clusters, commentés.

> ⚠️ **Règle absolue de la consigne** : garder le jeu « faiblement » labellisé
> **strictement séparé** du jeu « fortement » labellisé. Ne jamais les mélanger.

### Étape 4 — Apprentissage semi-supervisé

Protocole imposé par la consigne :

1. Entraîner un **CNN** sur le jeu **faiblement labellisé** (labels issus du
   clustering) et évaluer.
2. **Poursuivre l'entraînement du même modèle** sur le jeu **fortement labellisé**.
3. Comparer :
   - **supervisé seul** : modèle entraîné uniquement sur le jeu fortement labellisé ;
   - **semi-supervisé** : modèle entraîné sur les deux (faible puis fort).

Précautions d'évaluation (explicites dans la consigne) :

- split train/test **équilibré** ;
- le jeu de test ne doit contenir **que des données jamais vues** par le modèle
  évalué ;
- visualisations lisibles des performances.

## 3. Les contraintes transverses

| Contrainte | Conséquence pratique |
|---|---|
| Travailler en Python | uv + notebooks, comme les projets précédents |
| **Tester plusieurs algorithmes** | ≥ 2 méthodes de clustering ; comparer des variantes côté CNN/features |
| **Métriques choisies selon l'erreur la plus grave** | Contexte médical : l'erreur la plus coûteuse est le **faux négatif** (tumeur ratée) → **recall** prioritaire, **F1** en synthèse ; l'accuracy seule ne suffit pas (classes possiblement déséquilibrées) |
| **« Definition of done »** | À écrire noir sur blanc avant de modéliser (voir §5) |
| Point d'étape avant la fin de semaine | Simulé par le point mentor |

## 4. Les livrables et la soutenance

| # | Livrable | Contenu |
|---|---|---|
| 1 | **Notebook 1** | extraction des features, preprocessing adapté au(x) modèle(s), analyse non supervisée, entraînement des modèles de clustering |
| 2 | **Notebook 2** | approche semi-supervisée |
| 3 | **Support de présentation** (.pdf ou .ppt, **15 slides max**) | choix méthodo, résultats, recommandations + **réponse à la question du passage à l'échelle (4 M d'images / 5 000 €)** |

Nommage : `Camara_Lamine_<n°>_<nom>_072026` dans un zip
`Titre_du_projet_Camara_Lamine` (démarrage du projet : juillet 2026).

Soutenance (30 min) :

- **Présentation 15 min** (±5 ; refusée si < 10 ou > 20) sur le support ;
- **Discussion 10 min** — l'évaluateur joue **Clara** et challenge décisions,
  méthodes et approches ;
- **Débrief 5 min** hors rôle.

Objectifs pédagogiques évalués : *identifier/créer un modèle adapté aux contraintes
et besoins métier* ; *préparer et transformer les données pour le modèle*.

## 5. Definition of done (proposition à valider avec le mentor)

Le projet est « atteint » si :

1. Chaque image du dataset dispose d'un vecteur de features documenté
   (modèle, couche, preprocessing reproductibles).
2. Au moins **2 méthodes de clustering** comparées, choix justifié, **ARI calculé**
   contre les labels forts, clusters visualisés en 2D et interprétés.
3. Le protocole semi-supervisé de la consigne est exécuté **sans fuite de données**
   (test set isolé dès le départ, jamais utilisé à l'entraînement) et la comparaison
   supervisé vs semi-supervisé est chiffrée avec les métriques retenues
   (**recall / F1 par classe** + matrice de confusion).
4. Une recommandation argumentée est produite : l'approche semi-supervisée
   apporte-t-elle un gain, et le passage à l'échelle (4 M / 5 000 €) est-il
   faisable, sous quelles conditions ?
5. Les 3 livrables sont conformes (nommage, 15 slides max, notebooks exécutables
   de bout en bout).

## 6. Concepts clés à maîtriser pour la discussion

- **Transfer learning / extraction de features** : un CNN pré-entraîné (ImageNet)
  utilisé comme encodeur gelé — même logique que Fashion-CLIP au Projet 9, en
  version classification médicale.
- **Labels forts vs faibles** : forts = annotés par radiologues (fiables) ;
  faibles = déduits du clustering (bruités). Tout l'intérêt du semi-supervisé est
  d'exploiter la masse non labellisée malgré ce bruit.
- **ARI (Adjusted Rand Index)** : mesure d'accord entre deux partitions (clusters
  vs labels), corrigée du hasard — 0 ≈ accord aléatoire, 1 = accord parfait ;
  insensible à la permutation des numéros de clusters.
- **Pourquoi k=2** : on cherche la structure normal/cancéreux, pas une taxonomie
  fine ; le nombre de clusters est calé sur le nombre de classes connues.
- **Coût d'erreur asymétrique** : rater une tumeur (FN) ≫ fausse alerte (FP) —
  guide le choix des métriques et, en aval, du seuil de décision.
- **Pièges d'évaluation** : fuite de données (mélanger faible et fort, ou test vu
  à l'entraînement), déséquilibre de classes, comparaison à protocoles inégaux.

## 7. La question du passage à l'échelle (à instruire pour le support)

Budget actuel : 300 € pour ce dataset → cible : **5 000 € pour 4 M d'images**,
soit **0,125 centime par image**. Angle d'analyse à chiffrer en fin de projet :

- le pipeline de labellisation faible est de **l'inférence pure**
  (features + clustering/classifieur) : à estimer en heures GPU pour 4 M d'images ;
- conditions de faisabilité à discuter : traitement par batch, instances
  spot/préemptibles, qualité du modèle validée au préalable, **contrôle qualité
  humain par échantillonnage** (une fraction du budget), gestion des cas ambigus
  (seuil de confiance → revue radiologue), monitoring de dérive.
