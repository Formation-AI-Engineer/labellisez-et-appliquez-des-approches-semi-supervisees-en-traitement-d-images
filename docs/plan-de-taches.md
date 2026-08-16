# Plan de tâches — Projet 10 (BrainScanAI)

> Suivi d'avancement. On coche `[x]` au fur et à mesure.
> Sources : [`comprehension-mission.md`](comprehension-mission.md) (contexte, étapes, DoD)
> et [`organisation-du-travail.md`](organisation-du-travail.md) (ordre de travail, garde-fous).
>
> Légende : ⚠️ = point de vigilance méthodologique (fuite de données / consigne stricte).

## Étape 0 — Environnement et données

- [x] `uv sync` — environnement Python (torch, torchvision, scikit-learn…)
- [x] Récupérer le dataset de la mission et le déposer dans `data/raw/`
- [x] Vérifier la structure réelle : `avec_labels/{cancer,normal}` (50 + 50) et
      `sans_label` (1406) — soit 1506 `.jpg`, et non les 1500 annoncés par la notice
- [x] Vérifier le GPU disponible (`torch.cuda.is_available()`) et noter le matériel
      (sert au chiffrage du passage à l'échelle, étape 4)
- [x] Décider et écrire la politique de reproductibilité : `SEED = 42` partout
      (splits, K-Means, init CNN, dataloaders)

## Étape 1 — Import et exploration (notebook 1, §1)

- [x] Construire l'index des images : chemin, dossier d'origine, label fort si connu
      → `DataFrame` sauvegardé dans `data/processed/`
- [x] Statistiques de format : résolution réelle (la notice annonce 512×512, à vérifier),
      nombre de canaux (RGB vs niveaux de gris), mode et profondeur, poids des fichiers
      → **1506 images en 512×512, toutes stockées en RGB mais 1496 avec R = V = B**
- [x] Élucider les **10 images non monochromes** (§1.2.2) : la couleur vient de
      filigranes et de bandeaux de texte incrustés sur les bords, **jamais sur le
      cerveau** → aucune fuite par annotation, le passage en niveaux de gris est sans
      risque ; en revanche le dataset est visiblement **agrégé depuis plusieurs sources**
      (marquages de console : numéros de coupe, paramètres de fenêtrage)
- [x] Distribution des intensités (histogrammes) : contraste, images trop sombres /
      saturées, éventuels artefacts
- [x] Passer au crible les **images potentiellement problématiques** (§1.3) : contraste
      dans le 1er centile, image quasi noire, image jamais éclairée → **16 images**
      ressortent, toutes par le seul critère de contraste et **toutes lisibles**
      (fenêtrage sombre, pas de fichier corrompu) → **conservées**, aucun filtre appliqué
- [x] Planche d'images d'exemple : quelques `normal` vs quelques `cancer`, plus un
      échantillon de `sans_label` — observations écrites
- [x] ⚠️ **Doublons exacts (MD5)** : 90 groupes de fichiers identiques, dont **31 images
      labellisées présentes aussi dans `sans_label` sous un autre UUID** → 1410 images
      uniques. Règle de déduplication documentée : retirer les copies du jeu non
      labellisé, garder l'original labellisé — sinon fuite entre jeu faible et jeu
      fort/test
- [x] ⚠️ **Doublons visuels (le MD5 ne suffit pas)** : comparaison des vignettes 32×32
      **et de leurs miroirs** → 81 groupes / 88 images supplémentaires, dont
      **16 images fortes encore clonées dans `sans_label` (11 par retournement
      horizontal)**. Le dataset a visiblement déjà été augmenté par symétrie ; un CNN
      étant invariant par symétrie, la fuite aurait été totale et invisible
- [x] Vérifier l'équilibre des classes du jeu fort → **46 normal / 50 cancer** après
      déduplication complète : quasi équilibré, à mentionner dans la justification
      des métriques
- [x] ⚠️ **Constat majeur (§1.7)** : les deux classes ne diffèrent pas d'abord par la
      tumeur mais par le **protocole d'acquisition** — `normal` = axial, T2/FLAIR,
      cadré sur le cerveau ; `cancer` = T1 injecté, trois plans, champ large jusqu'au
      cou. Deux sources agrégées : un modèle peut classer le protocole au lieu de la
      pathologie
- [x] Mesurer les **trois variables de contrôle** à croiser avec les clusters en §5,
      toutes enregistrées dans `inventaire_dedup.parquet` :
      - `intensite_std` (contraste, §1.3) — **AUC 0,80**, le biais principal
      - `debord_bas` (champ de vue : cou sortant par le bas du cadre, §1.7.1) —
        **AUC 0,69**, et corrélation −0,10 avec le contraste, donc axe indépendant
      - `symetrie` (sagittal, §1.7.1) — **AUC 0,53**, mais c'est une *annulation*
        (cancer a plus de sagittales ET plus de coronales) : aveugle au coronal,
        à ne jamais lire seule
- [x] Échantillon réduit : non nécessaire pour l'exploration (passe complète en
      quelques secondes sur 39 Mo, résultat mis en cache en parquet) ; l'échantillonnage
      sert aux planches visuelles. À réévaluer pour l'extraction de features (§3)
- [x] Rédiger la synthèse d'exploration (cellule markdown de conclusion §1)

## Étape 2 — Constitution des jeux fort / faible / test (notebook 1, §2)

- [x] Partir de `data/processed/inventaire_dedup.parquet` (produit par le notebook 1,
      §1.6) : **1322 images exploitables = 96 fortes (46 normal / 50 cancer) + 1226
      non labellisées**. Déduplication déjà appliquée (MD5, puis doublons visuels et
      copies retournées) ; ne jamais repartir du dossier brut
- [x] ⚠️ **Geler le jeu de test AVANT tout clustering et tout entraînement** :
      prélever un test stratifié dans le jeu fort (ex. 30 % → 15 cancer + 14 normal),
      sauvegarder la liste des fichiers dans `data/processed/`. Reste ~67 images
      fortes pour l'entraînement : intervalles de confiance larges, à annoncer
- [x] Définir le jeu **fort d'entraînement** (le reste des images labellisées)
- [x] Définir le jeu **non labellisé** (`sans_label` dédupliqué, purgé des images
      identiques à des images fortes)
- [x] ⚠️ Écrire un contrôle automatique d'absence de recouvrement entre les trois
      jeux (par chemin **et** par hash) — assertion qui échoue si fuite
- [x] Documenter les effectifs finaux de chaque jeu dans un tableau

## Étape 3 — Preprocessing et extraction de features (notebook 1, §3)

- [x] Pipeline de preprocessing : redimensionnement 224×224, conversion RGB si
      niveaux de gris, `ToTensor`, normalisation aux statistiques ImageNet
- [x] Charger un **ResNet pré-entraîné** (ResNet50) avec **toutes les couches gelées**
      (`requires_grad = False`, `model.eval()`, `torch.no_grad()`)
- [x] Extraire les embeddings (sortie avant la couche de classification, 2048-d)
      pour **toutes** les images, en batchs
- [x] Tester au moins une variante d'extraction (autre couche, ou autre backbone type
      DenseNet/VGG) et comparer — la consigne demande plusieurs algorithmes testés
- [x] Sauvegarder les features (`.npy` ou `.parquet`) + l'index associé dans
      `data/processed/`, avec les métadonnées du modèle (nom, couche, preprocessing)
      pour la reproductibilité (DoD §1)
- [x] Noter le temps d'extraction par image / par batch → **entrée directe du
      chiffrage du passage à l'échelle**

## Étape 4 — Analyse non supervisée et labellisation faible (notebook 1, §4-5)

- [x] ~~Standardiser les features (`StandardScaler`, fit sur le train uniquement)~~
      → remplacé par **mise des vecteurs à même longueur** (`normalize`), après mesure.
      La sonde k-NN sur les 67 images étiquetées, en distance euclidienne — la seule que
      K-Means sache lire — donne **F1 0,883 à même longueur, 0,841 bruts, et 0,636
      standardisés**, soit *sous* le classifieur constant (0,686). Cause : 44,8 % des
      coordonnées valent zéro, donc les détecteurs rarement actifs ont un écart-type
      minuscule et la standardisation fait exploser leurs rares réveils (|z| jusqu'à 36,
      et 327 si le scaler est ajusté sur les 67 seules). En distance cosinus les trois
      espaces sont à égalité : l'information n'est pas détruite, elle est mal pondérée
- [x] **PCA** : courbe de variance expliquée, choix du nombre de composantes,
      projection 2D. Nombre de composantes fixé par **analyse parallèle** (colonnes
      mélangées → plancher de bruit, on coupe au premier décrochage) : **18 composantes,
      60 % de la variance**, contre 161 qu'aurait exigées le seuil habituel de 90 %.
      Le plan 2D ne montre que 21,5 % de la variation — deux masses visibles, `cancer`
      plutôt à gauche et `normal` plutôt à droite, mais recouvrement au centre
- [x] **t-SNE** : projection 2D, colorée par label fort là où il existe
      (titres, axes, légendes lisibles — critère du référentiel). Trois perplexités
      (5, 30, 50) pour distinguer ce qui résiste au réglage de ce qui n'est qu'un effet
      du réglage. ⚠️ **La structure dominante n'est pas « deux classes » mais une poignée
      d'îlots** — un k=2 devra les regrouper, sans garantie qu'il le fasse suivant le
      diagnostic. Certains îlots ne contiennent aucune image étiquetée
- [x] **K-Means** avec `k=2`, sur les features (et/ou après PCA) — comparer les deux.
      **La PCA ne change rien** : ARI 0,528 identique à 2048 et à 18 dimensions, les deux
      partitions s'accordent à 0,997 (0,972 même avec 2 composantes). L'espace standardisé
      produit une partition différente (accord 0,366) et nettement moins bonne (ARI 0,295) —
      second verdict indépendant contre la standardisation. Découpage stable sur 5 graines.
      ⚠️ La **silhouette monte mécaniquement quand la dimension baisse** (0,110 → 0,184 →
      0,470 pour des groupes quasi identiques) : à ne comparer qu'à dimension égale.
      ARI 0,528, IC 95 % [0,29 ; 0,77] — large, car mesuré sur 67 images. Groupes
      déséquilibrés 537 / 756
- [x] **DBSCAN** : recherche de `eps`/`min_samples` (grille 4 × 5 sur les 18 composantes),
      gestion des points de bruit. ⚠️ **Échec net et instructif** : la courbe des distances
      à la n-ième voisine **n'a pas de coude**, donc `eps` n'a aucune valeur naturelle.
      La grille ne produit que deux régimes — tout en bruit (jusqu'à 100 % écartées) ou un
      seul groupe. Meilleur cas : ARI **0,211** avec 5 groupes et 27 % des images écartées,
      contre 0,528 pour K-Means qui classe tout le monde. Les îlots du t-SNE étaient
      trompeurs : ils ne sont pas séparés par du vide dans l'espace réel.
      ⚠️ La silhouette de DBSCAN n'est calculée que sur les images gardées — elle flatte
      d'autant plus qu'il en écarte
- [x] Calculer l'**ARI** de chaque clustering contre les labels forts, plus une
      métrique interne (silhouette) — tableau comparatif. Cinq lignes, toutes sur les
      18 composantes pour que les silhouettes soient comparables : K-Means (ARI 0,528,
      stabilité 0,989), **Ward (0,620 mais stabilité 0,871)**, liaison moyenne cosinus
      (0,484 / 0,905), DBSCAN (0,211 / 0,666) et un **découpage au hasard** comme point
      zéro (−0,013 / 0,000). Ajout d'une colonne **stabilité** (ARI entre la partition
      complète et celle refaite sur 80 % des images, 10 tirages). Les trois méthodes à
      k=2 s'accordent entre elles à 0,86–0,90 : **la division en deux est une propriété
      des données, pas d'un algorithme**. ⚠️ L'ARI de DBSCAN vaut 0,211 en comptant le
      bruit comme un groupe, 0,461 si on ne le juge que sur les 43 images qu'il accepte
- [x] Choisir la méthode de clustering retenue et **justifier** le choix par écrit :
      **K-Means sur les 18 composantes**, bien que Ward ait le meilleur ARI. Quatre
      critères : l'ARI ne départage pas (intervalles chevauchants), la silhouette non
      plus (0,178–0,184), la **stabilité** oui (0,989 contre 0,871) — décisif car les
      étiquettes doivent être reproductibles — et surtout K-Means laisse **deux centres**
      qui permettent d'étiqueter une image nouvelle sans tout refaire. Le hiérarchique
      n'a pas de `predict` : à 4 M d'images sa matrice de distances pèserait 29 To
- [x] Aligner les numéros de clusters sur les classes (via les labels forts) et
      attribuer les **labels faibles** aux images non labellisées. Alignement sans
      ambiguïté (un groupe à **93 % de cancers**, l'autre à 19 %). Sur les 67 images de
      contrôle : **86,6 % d'accord**, mais ⚠️ **rappel de 80 % seulement** — 7 cancers
      sur 35 étiquetés « normal », soit l'erreur la plus coûteuse. Extrapolé : de l'ordre
      d'une centaine de cancers mal étiquetés parmi les 1226. Répartition obtenue
      **726 cancer / 500 normal (59 %)** contre 52 % chez les images du radiologue —
      ce déséquilibre passera au notebook 2. Une **marge** est calculée par image
      (écart des distances aux deux centres) pour pouvoir écarter les étiquettes fragiles
- [x] ⚠️ Sauvegarder les labels faibles dans un fichier **distinct** des labels forts :
      `labels_faibles.parquet` (1293 lignes — chemin, md5, jeu, groupe, label_faible,
      marge ; **aucune colonne de diagnostic**) et `labels_faibles_meta.json` (méthode,
      espace, composantes, graine, groupe « cancer », **coordonnées des deux centres**,
      et l'avertissement sur le protocole qui voyage avec les données). Quatre assertions
      garantissent : pas de diagnostic dans le fichier, pas d'image de test, le bon
      compte, aucune empreinte en double
- [x] Interpréter : que sépare réellement le clustering ? Croiser les clusters obtenus
      avec les trois variables de contrôle mesurées au notebook 1. **RÉPONSE : le
      regroupement sépare les coupes horizontales des vues de profil, pas les cerveaux
      malades des cerveaux sains.** Mesuré sur les 1293 images (et non 67) :
      `debord_bas` **0,752** avec les groupes — plus que son lien avec le diagnostic
      (0,741) ; `symetrie` **0,696** alors qu'elle est muette sur le diagnostic (0,538),
      et **0,736 à diagnostic fixé**, le chiffre le plus élevé du tableau ;
      `intensite_std` seulement 0,631. L'inspection visuelle confirme : les images les
      plus typiques du groupe « normal » sont des coupes horizontales dont cinq sur six
      présentent une **masse claire bien visible**, celles du groupe « cancer » sont des
      vues de profil cadrées large. ⚠️ Les 86,6 % d'accord s'expliquent par ce
      confondant — à annoncer clairement dans la recommandation finale
- [x] Rédiger les conclusions du notebook 1 (qualité de la structure, limites,
      fichiers transmis au notebook 2) : synthèse des trois décisions prises sur mesure,
      verdict sur ce que le regroupement sépare, cinq limites explicites (aucune vérité
      sur les 1226, IC larges sur 67 images, rappel 80 %, déséquilibre 59 %,
      généralisation douteuse), tableau des 7 fichiers transmis, et la question posée au
      notebook 2 : **1293 étiquettes dont une sur sept est fausse valent-elles mieux que
      67 étiquettes sûres ?**

## Étape 5 — Approche semi-supervisée (notebook 2)

> ⛔ **Périmètre gelé : ces 11 items, et rien de plus.** Le protocole est imposé
> par la consigne (faible → puis fort → comparer au supervisé seul) : il n'y a
> aucun choix méthodologique à instruire ici, contrairement au notebook 1. Toute
> idée d'approfondissement qui surgit en route se note en fin de fichier au lieu
> de s'exécuter. C'est l'étape que la consigne évalue en priorité — le projet
> s'appelle « **appliquez** des approches semi-supervisées » — et c'est celle où
> il reste le plus de budget-temps à préserver.

- [x] Recharger les jeux préparés + revérifier les effectifs, l'équilibre et
      l'absence de recouvrement (assertions rejouées)
- [x] Définir le **modèle CNN** et la boucle d'entraînement/évaluation réutilisables
      (mêmes hyperparamètres pour les deux protocoles : seule la donnée change)
- [x] Choisir et **justifier les métriques** : recall prioritaire (le faux négatif —
      tumeur ratée — est l'erreur la plus grave), F1 en synthèse, matrice de confusion ;
      expliquer pourquoi l'accuracy seule ne suffit pas
- [x] **Baseline supervisée** : entraînement sur le jeu fort seul → évaluation sur le
      test gelé
- [x] **Semi-supervisé étape A** : entraînement sur le jeu faiblement labellisé
      → évaluation intermédiaire sur le test gelé
- [x] **Semi-supervisé étape B** : poursuite de l'entraînement du **même** modèle sur
      le jeu fortement labellisé → évaluation finale
- [x] ⚠️ Vérifier que le test gelé n'a été vu par **aucun** des deux protocoles
- [x] **Une seule** variante côté modèle : second extracteur (DenseNet201),
      dont les vecteurs étaient déjà sur disque — le gel partiel aurait imposé un
      entraînement de bout en bout sans apporter davantage. ⚠️ **Cette variante a
      invalidé un résultat** : le modèle entraîné sur les seules étiquettes faibles
      passe de 0,889 à **0,765** de F1 et son rappel de 0,800 à **0,620** quand on
      change de réseau. Les étiquettes du regroupement avaient été fabriquées dans
      l'espace du ResNet50 — les réapprendre avec lui était en partie circulaire
- [x] Comparaison chiffrée : tableau recall / F1 / accuracy par protocole, matrices
      de confusion côte à côte, courbes d'apprentissage
- [x] Lecture métier : le semi-supervisé apporte-t-il un gain ? Sous quelles
      conditions (qualité des labels faibles, volume, équilibre) ?
- [x] Rédiger les conclusions et recommandations du notebook 2


> **Résultat de l'étape** : le semi-supervisé n'apporte **pas de gain démontrable**
> — F1 0,906 → 0,929, soit **une seule image de test sur 29**, intervalle de
> confiance [0,000 ; +0,115] qui touche zéro, et **rappel inchangé** (2 cancers
> manqués sur 15 dans les deux cas). Verdict confirmé sur les deux extracteurs
> (+0,022 et +0,017). Le seul apport réel est une **régularisation** : le supervisé
> surapprend ses 67 images (F1 culmine à 0,933 puis retombe à 0,897), le
> semi-supervisé reste stable.
## Étape 6 — Chiffrage du passage à l'échelle

> L'essentiel est **déjà chiffré dans le notebook 1, §3.6** — sur un banc de mesure
> réel, pas sur des estimations. Pas de document séparé à créer : la consigne veut
> ces recommandations **dans le support de présentation**, ce qui reste à faire se
> fera donc directement en slides (étape 7).

- [x] Mesurer le débit réel du pipeline d'inférence et extrapoler à **4 M d'images**
      → **104,7 ms/image mesurées** sur ce processeur (i7-1165G7, sans carte
      graphique), soit **116 h** pour 4 M ; **2,2 h** sous hypothèse GPU à 500 img/s,
      hypothèse explicitement étiquetée comme telle et non mesurée
- [x] Chiffrer le coût du calcul et le stockage → **~1 € de location GPU, 0,02 % du
      budget** ; vecteurs = **31 Gio en float32** → ne tient pas en mémoire, le
      clustering devra être incrémental (MiniBatchKMeans) ou précédé d'une réduction
- [x] Comparer au budget : **5 000 € / 4 M = 0,125 centime par image**
- [x] ⚠️ Chiffrer l'**alternative humaine**, qui est le vrai verdict : à 4 s/image et
      100 €/h, **444 000 € et 2,8 années-homme — 89 fois l'enveloppe** ; 22 fois même
      à 1 s/image. Les 5 000 € achètent **0,045 s de radiologue par image** : la
      question n'est pas le matériel, c'est de savoir si on peut se passer presque
      entièrement de lecture humaine
- [x] Part du budget pour le **contrôle qualité humain par échantillonnage** —
      traité en slide 12, dimensionné sur les 0,045 s/image disponibles
- [x] Cas ambigus : seuil sur la **marge** déjà calculée par image (étape 4) →
      revue radiologue — slide 12
- [x] Conclure : faisable ou non, et **sous quelles conditions** — slides 11 et 12.
      **Réponse : ne pas lancer maintenant**, non pour une raison budgétaire (le calcul
      coûte ~1 €, soit 0,02 % de l'enveloppe) mais parce qu'on ignore ce que le modèle
      reconnaît. La relecture humaine, elle, coûterait 444 000 €, soit 89 fois le budget

## Étape 7 — Support de présentation (livrable 3)

- [x] Trame des slides : **15 diapositives** (limite atteinte, pas dépassée), cadrage
      validé — le résultat négatif est posé comme thèse dès la slide 3, pas gardé
      pour la fin. **Template repris du projet 9** (marine / ambre, Calibri, barre
      latérale, footer paginé), avec notes d'orateur minutées sur chaque slide
- [x] Figures dans `assets/` : 7 extraites des notebooks + 3 créées pour le support
      (choix de l'espace, résultats des protocoles, artefact DenseNet). Palette
      accordée au template et validée pour le daltonisme — le marine du template
      (#0F2F52) étant trop sombre pour une série, #1F5C99 le remplace
- [x] Rédiger les slides — script reproductible `scripts/construire_support.py`,
      à relancer après toute évolution des chiffres
- [ ] ⚠️ **Relecture visuelle à faire par moi** : aucun rendu PowerPoint n'est
      installé sur cette machine, seule la géométrie a pu être vérifiée par calcul.
      Ouvrir le fichier et contrôler les débordements de texte, en particulier les
      cartes grises des slides 8, 9, 11 et 12
- [ ] ⚠️ **Export PDF à faire depuis PowerPoint ou Google Slides** — aucun
      convertisseur disponible ici. Livrable actuel :
      `livrables/Camara_Lamine_3_Support_072026.pptx` (la consigne accepte .pdf ou .ppt)

## Étape 8 — Soutenance

- [ ] Script minuté 15 min (refusé si < 10 ou > 20)
- [ ] Anticiper les objections de « Clara » : pourquoi k=2 ? pourquoi ce backbone ?
      ARI faible, et alors ? comment garantis-tu l'absence de fuite ? pourquoi le
      recall ? le semi-supervisé vaut-il le coup ?
- [ ] ⚠️ **Préparer la défense de la non-standardisation.** La consigne donne
      « avoir un tableau de features standardisé » en **prérequis** de son étape 3,
      et l'évaluateur joue Clara avec sa propre consigne en main. Trois chiffres à
      avoir sous la main : F1 **0,883** à même longueur contre **0,636** standardisé,
      soit *sous* le classifieur constant (0,686) ; cause = 44,8 % de coordonnées
      nulles ; second verdict indépendant côté K-Means (ARI 0,528 contre 0,295)
- [ ] Fiche d'autoévaluation complétée avant la session mentor
- [ ] Répétition à blanc

## Garde-fous à revérifier en continu

- [ ] Jeux « faiblement » et « fortement » labellisés jamais mélangés
- [ ] Test set gelé au début, jamais vu par aucun modèle évalué
- [ ] Déduplication appliquée : MD5 (31 images fortes clonées) **et** doublons visuels
      avec miroirs (16 de plus, dont 11 par retournement) — travailler depuis
      `inventaire_dedup.parquet`, jamais depuis `data/raw/`
- [ ] Plusieurs algorithmes testés (clustering ; variantes côté features et CNN)
- [ ] Métriques justifiées par l'erreur la plus grave (FN → recall/F1)
- [ ] Definition of done écrite et suivie (`comprehension-mission.md` §5)
- [ ] Graphiques lisibles (titres, axes, légendes) — critère explicite du référentiel
- [ ] Notebooks exécutables de bout en bout, sans chemin absolu

## Checklist de dépôt

- [ ] `livrables/Camara_Lamine_1_Notebook_072026.ipynb` — features + preprocessing +
      non-supervisé + clustering
- [ ] `livrables/Camara_Lamine_2_Notebook_072026.ipynb` — approche semi-supervisée
- [ ] `livrables/Camara_Lamine_3_Support_072026.pptx` ou `.pdf` — **15 slides**, la limite exacte
- [ ] Zip `Titre_du_projet_Camara_Lamine` déposé sur la plateforme

## Idées d'approfondissement — à NE PAS exécuter

> Enveloppe du projet : **40 h, cours compris**. Le notebook 1 a couvert trois des
> quatre étapes de la consigne avec 39 tâches et 112 cellules ; le semi-supervisé,
> qui donne son titre au projet, n'est pas commencé. Toute idée qui surgit d'ici la
> fin se **note ici** et ne s'exécute pas. Elles se disent très bien à l'oral en
> soutenance, sous la forme « voilà ce que je ferais avec plus de temps » — ce qui
> vaut souvent mieux, en discussion, qu'une section de notebook de plus.

- (à remplir en cours de route)
