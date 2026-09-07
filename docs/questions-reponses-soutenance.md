# Questions / réponses pour la soutenance — Projet 10 (BrainScanAI)

> Réponses construites uniquement à partir de ce que les deux notebooks, les fichiers
> de `data/processed/` et le support ont réellement produit. Quand une question porte
> sur quelque chose que le projet n'a **pas** fait, c'est dit tel quel, avec ce qu'on
> peut en dire malgré tout et ce qu'on ferait.
>
> Chiffres de référence : 1 506 fichiers → 1 322 images uniques ; 67 images fortes
> d'entraînement (35 cancer / 32 normal), 29 de test gelées (15 / 14), 1 226 sans
> étiquette. Une image de test déplace un score de 3,4 points.

---

## 1. Contexte et objectifs

**Quelle problématique métier ou scientifique adresse votre projet ?**
Mission BrainScanAI chez CurelyticsIA (e-santé) : explorer l'automatisation de la
détection de tumeurs cérébrales sur IRM. Le problème concret est que la grande
majorité des images collectées n'a aucune étiquette (1 226 sur 1 322 exploitables,
soit 93 %) et qu'un tout petit sous-ensemble (96) a été annoté normal / cancer par des
radiologues. La question posée par Clara : peut-on étiqueter la masse sans radiologue,
et cela vaut-il le coup de passer à 4 millions d'images pour 5 000 € ?

**Quel est l'objectif principal (KPIs) du projet ?**
Trois niveaux :
- *technique* — ARI des clusters contre les labels forts (obtenu : 0,528) ; recall et
  F1 sur la classe cancer, sur un test gelé (obtenu : recall 0,867, F1 0,906 → 0,929) ;
- *décisionnel* — le semi-supervisé apporte-t-il un gain mesurable par rapport au
  supervisé seul ? (réponse : non démontrable) ;
- *business* — coût par image du passage à l'échelle : 5 000 € / 4 M = 0,125 centime
  par image, à comparer à ~11 centimes pour une lecture humaine à 4 s/image.

**Pourquoi le semi-supervisé est-il adapté à ce cas plutôt qu'un pur supervisé ou non-supervisé ?**
Le pur supervisé n'a que 67 images pour apprendre : impossible de ré-entraîner un CNN
(23,5 M de paramètres, soit 351 000 par image), et même une tête linéaire surapprend
(F1 culmine à 0,933 vers la 20ᵉ époque puis retombe à 0,897). Le pur non-supervisé
produit des groupes mais ne sait pas lesquels sont « cancer » et se trompe une fois sur
sept (86,6 % d'accord). Le semi-supervisé combine les deux : la masse dégrossit, le peu
de vérité corrige. C'est aussi le protocole imposé par la mission. Le projet montre
toutefois que sur ces données le bénéfice est une régularisation, pas de l'information
nouvelle.

---

## 2. Données et annotation

**Quelles sources d'images avez-vous utilisées ? (format, volume, diversité)**
Le zip de la mission : 1 506 fichiers JPEG 512×512 (la notice annonçait 1 500 PNG),
36 Mo au total, tous stockés en RGB mais 1 496 sont du gris recopié sur trois canaux.
Trois dossiers : `avec_labels/cancer` (50), `avec_labels/normal` (50), `sans_label`
(1 406). Aucune métadonnée, aucun identifiant de patient. La diversité est le vrai
sujet : filigranes et incrustations de console sur 10 images montrent un jeu agrégé
depuis plusieurs sources, et les deux classes ne viennent pas du même protocole
d'acquisition (`normal` : coupes axiales cadrées sur le cerveau ; `cancer` : T1 injecté,
trois plans, champ large jusqu'au cou).

**Comment avez-vous défini les classes et la granularité des labels ?**
Deux classes imposées par la mission : normal / cancer, lues dans le nom du dossier.
« Normal » signifie « sans tumeur identifiée », pas « cerveau sain » (plusieurs images
normal portent des zones claires). Pas de localisation, pas de type de tumeur : le
clustering est calé sur k = 2 pour retrouver cette même granularité.

**Quelle proportion des données est labellisée vs non-labellisée ?**
Après déduplication : 96 images fortes (7,3 %) contre 1 226 sans étiquette (92,7 %).
Rapport 12,8 pour 1 sur le jeu complet, 18 pour 1 entre le jeu faible et les 67 fortes
d'entraînement.

**Comment avez-vous réalisé le labelling (panel d'experts, guidelines, outils) ?**
Les labels forts ont été fournis avec le jeu (radiologues des partenaires hospitaliers,
d'après la mission) ; je ne les ai pas produits. Les labels faibles, eux, sont
produits par le pipeline : K-Means k = 2 sur 18 composantes PCA des vecteurs ResNet50,
alignement des numéros de groupe sur les classes via les 67 images fortes (un groupe à
93 % de cancers, l'autre à 19 %), puis une marge par image (écart relatif des distances
aux deux centres) pour repérer les étiquettes fragiles. Le fichier `labels_faibles.parquet`
ne contient aucune colonne de diagnostic, par règle stricte.

**Avez-vous évalué la qualité/inter-annotateur des labels ? Comment ?**
Inter-annotateur : impossible, un seul label par image et aucune trace des annotateurs.
Qualité des labels forts : contrôlée indirectement par la chasse aux doublons — 31
images fortes recopiées à l'identique dans `sans_label` (23 normal, 8 cancer) plus 16 par
copie visuelle ou retournement, ce qui révèle un jeu déjà augmenté par symétrie et
traité différemment selon la classe. Qualité des labels faibles : mesurée sur les 67
images témoins — 86,6 % d'accord, ARI 0,528 [0,29 ; 0,77], recall 80 % (7 cancers sur
35 étiquetés « normal »), F1 0,862. Et cette mesure est flatteuse : ce sont les mêmes 67
images qui ont servi à nommer le groupe « cancer ».

---

## 3. Prétraitement et augmentation

**Quels prétraitements appliqués aux images (redimension, normalisation, filtrage) ?**
Quatre étapes : conversion en niveaux de gris puis recopie sur 3 canaux (les 10 images
colorées passent au même régime que les autres) ; redimensionnement direct 512 → 224
sans recadrage centré (un crop rognerait le bas du cadre, là où se lit le cou qui
déborde) ; `ToTensor` ; normalisation aux statistiques ImageNet (imposée par les poids
gelés). Aucun filtrage d'images : les 16 images à contraste dans le premier centile sont
toutes lisibles et conservées. Le lot normalisé n'est pas centré (moyenne −1,09, 19,5 %
des valeurs sous −2) : c'est l'écart IRM / photographies, assumé et non corrigé.

**Quelles augmentations avez-vous testées et pourquoi ?**
Aucune, délibérément. Le CNN est un extracteur gelé : chaque image doit donner un vecteur
et un seul. Et le nettoyage a montré que le jeu avait déjà été augmenté par retournement
horizontal avant livraison (65 paires identiques au miroir près contre 30 en direct).

**Avez-vous observé un impact des augmentations sur la généralisation ? Lequel ?**
Non mesuré. Le seul enseignement lié aux augmentations vient de la déduplication : une
image et son miroir sont deux fichiers pour le MD5 mais la même image pour un réseau de
convolution. Sans le second passage de nettoyage, 11 images fortes auraient été revues
retournées à l'entraînement — une fuite invisible qui aurait gonflé les scores.

---

## 4. Extraction de caractéristiques / embeddings

**Quel modèle pré-entraîné (backbone) avez-vous utilisé pour extraire des features ?**
ResNet50, poids `IMAGENET1K_V2` de torchvision, entièrement gelé (`requires_grad=False`,
`eval()`, `no_grad`), couche de classification remplacée par l'identité : sortie du
global average pooling, 2 048 dimensions. Vérifié : 0 paramètre entraînable, et écart
strictement nul entre une image passée seule et la même en lot (BatchNorm bien en mode
inférence).

**Pourquoi ce modèle précis ? Avez-vous testé d'autres backbones ?**
Deux variantes extraites et comparées : `resnet50_layer3` (1 024 dims, couche
intermédiaire) et DenseNet201 (1 920 dims, cité par la notice). Comparaison par sonde
k-NN (5 voisins, cosinus) en validation croisée 5 plis × 10 répétitions sur les 67 images
d'entraînement, jamais sur le test :

| variante | F1 classe | protocole à classe fixée |
|---|---|---|
| resnet50_avgpool | 0,883 ± 0,018 | **0,648** |
| resnet50_layer3 | 0,913 ± 0,010 | 0,681 |
| densenet201 | 0,908 ± 0,018 | 0,691 |

Les F1 sont indiscernables (0,03 d'écart = 2 images sur 67). Le ResNet50 avgpool est
retenu parce que c'est la sortie demandée par le cahier des charges et surtout la moins
contaminée par le cadrage. DenseNet201 a ensuite servi de contre-épreuve au notebook 2.

**Quelle dimension d'embedding retenue et comment l'avez-vous validée ?**
2 048 en sortie de réseau, réduites à 18 par PCA. Validation : K-Means donne exactement
le même ARI (0,528) sur 2 048 et sur 18 dimensions, et les deux partitions s'accordent à
0,997 ; même avec 2 composantes l'accord reste à 0,972. Les dimensions retirées ne
portaient rien pour ce découpage.

**Avez-vous appliqué une réduction de dimension (PCA, UMAP, t-SNE) ? Pour quel usage ?**
- PCA pour le clustering : 18 composantes (59,9 % de variance), nombre fixé par
  **analyse parallèle** (colonnes mélangées → plancher de bruit, coupe au premier
  décrochage) au lieu d'un seuil arbitraire — 90 % de variance aurait exigé 161
  composantes.
- t-SNE pour la visualisation seulement, sur les 18 composantes, à trois perplexités
  (5, 30, 50). Il a montré que la structure dominante est une poignée d'îlots et non
  deux classes, tout en rappelant qu'on n'y lit ni distances ni tailles.
- En amont, le choix de l'**espace** a été mesuré : vecteurs mis à même longueur
  (sonde k-NN 0,883) contre standardisation (0,636, sous le classifieur constant à
  0,686) — 44,8 % de coordonnées nulles font exploser les colonnes standardisées
  (|z| jusqu'à 36).

---

## 5. Analyse non-supervisée

**Quelles méthodes de clustering avez-vous testées ?**
Cinq découpages sur le même espace (18 composantes) :

| méthode | ARI | IC 95 % | silhouette | stabilité |
|---|---|---|---|---|
| K-Means k = 2 | 0,528 | [0,29 ; 0,77] | 0,184 | **0,989** |
| Ward k = 2 | **0,620** | [0,40 ; 0,83] | 0,179 | 0,871 |
| liaison moyenne cosinus | 0,484 | [0,26 ; 0,72] | 0,178 | 0,905 |
| DBSCAN (eps 0,30, min 10) | 0,211 | [0,09 ; 0,38] | 0,118 | 0,666 |
| hasard (repère) | −0,013 | | 0,000 | 0,000 |

DBSCAN a été exploré sur une grille 4 × 5 : la courbe des k-distances n'a pas de coude,
donc `eps` n'a pas de valeur naturelle ; on n'obtient que « tout en bruit » ou « un seul
groupe », meilleur cas 5 groupes avec 27 % d'images écartées.

**Comment avez-vous choisi le nombre de clusters ?**
k = 2 est un choix de question, pas de données : on cherche la structure normal / cancer,
on cale k sur le nombre de classes connues (consigne). Le t-SNE et DBSCAN montrent que
les données réclament plutôt une poignée de familles ; on demande donc à l'algorithme de
trancher en deux une réalité qui ne l'est pas, et on le dit.

**Quels insights avez-vous tirés de l'exploration non-supervisée ?**
1. La division en deux est une propriété des données : trois méthodes très différentes
   s'accordent à 0,86–0,90.
2. Mais **cette division suit le protocole d'acquisition, pas la pathologie**. Mesuré
   sur 1 293 images : lien du cadrage (`debord_bas`) avec les groupes 0,752, plus fort
   que son lien avec le diagnostic (0,741) ; la symétrie, muette sur le diagnostic
   (0,538), sépare les groupes à 0,696, et à **0,736 une fois le diagnostic fixé**.
   Les images typiques du groupe « normal » sont des coupes axiales dont 5 sur 6
   montrent une masse claire ; celles du groupe « cancer » des vues de profil.
3. Les 86,6 % d'accord sont donc un raccourci : dans ce jeu, le protocole prédit le
   diagnostic.

**Avez-vous détecté des outliers ou des groupes inattendus ? Comment les avez-vous traités ?**
- 184 fichiers redondants (12 %) : retirés, en gardant l'original étiqueté.
- 10 images colorées : filigranes sur les bords, jamais sur le cerveau → conservées,
  passage en gris.
- 16 images à très faible contraste : lisibles → conservées.
- 27 % d'images « bruit » pour DBSCAN : signe qu'il n'y a pas de frontière de densité,
  pas des outliers réels → méthode écartée.
- Îlots du t-SNE sans aucune image étiquetée : on ne sait pas ce qu'ils contiennent,
  c'est la situation de départ du projet.
- Étiquettes fragiles : 10 % des images ont une marge sous 0,071 (médiane 0,171) ; la
  marge est conservée pour pouvoir les écarter ou les router vers un radiologue.

---

## 6. Approches semi-supervisées

**Quelle(s) méthode(s) semi-supervisée(s) avez-vous implémentées ?**
Un **pseudo-labeling par clustering suivi d'un pré-entraînement puis d'un ajustement**
(le protocole de la mission) : les 1 226 images reçoivent l'étiquette de leur groupe
K-Means ; une tête linéaire (2 048 → 2, 4 098 paramètres) sur les features gelées est
entraînée 30 époques sur ces étiquettes faibles, puis **le même modèle** poursuit 60
époques sur les 67 étiquettes fortes. Pas de label propagation, pas de consistency
regularization, pas de mean teacher.

**Pourquoi avoir choisi ces approches et pas d'autres ?**
Parce que c'est le protocole imposé, et parce qu'avec des features gelées et 67 images,
les méthodes de consistance (qui exigent des augmentations et un réseau entraînable)
n'ont pas de prise. Le périmètre a été volontairement gelé pour préserver le budget-temps
(40 h). Les alternatives sont listées en perspectives.

**Comment avez-vous intégré les données non-labellisées dans l'entraînement ?**
Uniquement via leurs étiquettes faibles, dans une phase séparée qui précède la phase
forte. Les deux jeux ne sont jamais mélangés dans un même lot ni un même fichier.
Assertions rejouées au notebook 2 : aucune empreinte MD5 commune entre faible, fort et
test.

**Quels hyperparamètres critiques pour la méthode semi-supervisée avez-vous contrôlés ?**
- Identiques pour tous les protocoles : Adam, lr 1e-3, weight decay 1e-2, lot 32.
- Époques **fixées avant de voir le moindre résultat** : 30 (faible) puis 60 (fort), la
  phase forte du semi-supervisé durant exactement autant que la référence.
- 10 graines d'initialisation.
- En amont : qualité des étiquettes faibles (86,6 %, recall 80 %) et déséquilibre
  (59 % de cancer contre 52 % chez le radiologue), tous deux mesurés et transmis.

**Avez-vous combiné plusieurs approches (hybride) ? Avec quel bénéfice ?**
Non côté méthode. La seule « combinaison » est le croisement de deux extracteurs
(ResNet50 et DenseNet201), qui a révélé un artefact : le modèle « faible seul » tombe de
F1 0,889 à 0,765 et de recall 0,800 à 0,620 quand on change de réseau, parce que les
étiquettes faibles ont été fabriquées dans l'espace du ResNet50.

---

## 7. Modélisation supervisée et comparaison

**Quels modèles supervisés de référence avez-vous utilisés pour comparaison ?**
Trois repères : la référence supervisée (même tête, 60 époques, 67 images fortes seules),
le modèle « toujours cancer » (recall 1,000, F1 0,682, accuracy 0,517) et le hasard
(≈ 0,51 partout). Plus un troisième protocole non demandé, « faible seul », pour séparer
l'apport de la masse de l'effet « entraîné deux fois ».

**Sur quels jeux de données/partitions avez-vous évalué ?**
Test stratifié de 30 % du jeu fort (29 images : 15 cancer / 14 normal), gelé dans
`jeu_test.csv` avant tout clustering et jamais rouvert ; rechargé depuis le fichier à
chaque exécution. Validation croisée 5 plis × 10 répétitions sur les 67 images
d'entraînement pour tous les choix intermédiaires (extracteur, espace). Absence de
recouvrement vérifiée sur chemin, MD5 et distance visuelle (miroirs compris).

**Quelle amélioration (chiffres) apporte la méthode semi-supervisée par rapport au supervisé seul ?**

| protocole (ResNet50) | recall cancer | F1 cancer | accuracy |
|---|---|---|---|
| supervisé (fort seul) | 0,867 | 0,906 ± 0,015 | 0,907 |
| faible seul | 0,800 | 0,889 | 0,897 |
| semi-supervisé (faible → fort) | 0,867 | 0,929 | 0,931 |

Écart : +0,022 de F1, +0,024 d'accuracy, **0,000 de recall** (2 cancers manqués sur 15
dans les deux cas). Les deux modèles ne divergent que sur **1 image sur 29**. Avec
DenseNet201 : +0,017 de F1, même recall. Le seul apport réel est la stabilité : le
supervisé surapprend (0,933 puis 0,897), le semi-supervisé reste plat.

**Avez-vous mené des tests statistiques pour vérifier la significativité des gains ?**
Oui, adaptés à 29 images : bootstrap de l'écart de F1 par rééchantillonnage des images de
test (5 000 tirages) → écart moyen +0,033, IC 95 % **[0,000 ; +0,115]**, qui touche
zéro. Bootstrap aussi pour l'IC de l'ARI (1 000 tirages). Dix graines montrent que la
dispersion d'initialisation est nulle pour une tête linéaire : l'incertitude vient du
test, pas du modèle. Pas de McNemar : avec une seule image discordante il n'aurait rien
à dire.

---

## 8. Évaluation et métriques

**Quelles métriques métier et techniques suivez-vous ?**
Recall sur la classe cancer (prioritaire), F1 cancer (synthèse), accuracy (lisible car
test équilibré 15 / 14), matrices de confusion par protocole, courbes de perte et de F1
par époque. Côté clustering : ARI avec IC, silhouette (à espace égal seulement),
stabilité par sous-échantillonnage à 80 %, et le lien (AUC symétrique) entre groupes et
variables de contrôle.

**Pourquoi ces métriques sont-elles pertinentes pour le cas d'usage ?**
Le faux négatif (tumeur ratée) est l'erreur la plus coûteuse : une fausse alerte est
levée par un examen supplémentaire, une tumeur manquée ne l'est par rien. D'où le recall.
Mais le recall seul se truque (« toujours cancer » = 1,000), d'où le F1 à côté.
L'accuracy seule ne suffit pas parce que le jeu faible est à 59 % de cancer et qu'en
production la prévalence est inconnue.

**Avez-vous évalué la robustesse aux variations (bruit, éclairage, rotation) ?**
Pas de test de perturbation contrôlée. Ce qui a été mesuré va dans le même sens et est
plus inquiétant : les descripteurs encodent le cadrage pour lui-même (0,648 à 0,691 de
score de cadrage à diagnostic fixé, pour 0,5 au hasard), et les groupes suivent le
contraste (0,631) et l'orientation de coupe (0,736). Le modèle est donc *sensible* aux
conditions d'acquisition — c'est même ce qu'il a appris. Le tirage du test a par ailleurs
concentré l'écart de contraste entre classes (20 points contre 13 à l'entraînement) : le
test flatte un modèle qui lirait le réglage de l'appareil.

**Comment mesurez-vous la confiance des prédictions et le calibrage ?**
Pour le classifieur final : non fait, décision par `argmax`, pas de courbe de calibration.
Pour l'étiquetage faible : une **marge** par image (écart relatif des distances aux deux
centres, 0 = indécis) est calculée et sauvegardée ; c'est elle qui servirait à router les
cas incertains vers un radiologue. Une calibration (température, courbe de fiabilité)
demanderait un jeu de validation que 96 images ne permettent pas de dégager.

---

## 9. Interprétabilité et diagnostic

**Comment identifiez-vous les features ou régions d'image importantes pour la décision ?**
Pas de Grad-CAM ni de saliency (le réseau est gelé et la tête est linéaire sur un vecteur
moyenné : la carte spatiale est perdue). L'approche choisie est un **diagnostic par
variables de contrôle**, préparées dès l'exploration : contraste (`intensite_std`),
cadrage (`debord_bas`), orientation de coupe (`symetrie`), croisées avec les groupes sur
1 293 images et non 67, plus l'inspection visuelle des images les plus typiques et les
plus indécises de chaque groupe. C'est ce croisement, et non une métrique, qui a révélé
que le modèle sépare des protocoles. Grad-CAM sur le ResNet serait la suite naturelle.

**Avez-vous analysé les erreurs types (faux positifs/négatifs) ? Exemples ?**
- Étiquetage faible : les erreurs vont dans le mauvais sens — 7 FN pour 2 FP sur 67 ;
  extrapolé, de l'ordre d'une centaine de cancers étiquetés « normal » parmi les 1 226.
- Classifieur : 2 FN sur 15 cancers, identiques en supervisé et semi-supervisé ;
  « faible seul » en manque 3, et 5 à 6 avec DenseNet (recall 0,620).
- Images indécises (marge faible) : pas les cas médicalement difficiles mais celles qui
  tombent entre deux familles d'acquisition.

**Existe-t-il des biais (classe, origine, acquisition) et comment les corrigez-vous ?**
Oui, et c'est le résultat central : biais d'acquisition confondu avec la classe
(sources différentes par classe), déséquilibre 59 % induit par le clustering, doublons
répartis inégalement (23 normal / 8 cancer), test plus contrasté que l'entraînement.
Correction algorithmique : aucune, volontairement — ce biais se corrige en amont, en
constituant un jeu où la façon d'acquérir ne dépend pas du diagnostic, et en validant
sur des images d'une autre provenance. L'avertissement voyage dans
`labels_faibles_meta.json`.

---

## 10. Déploiement et reproductibilité

**Avez-vous préparé des notebooks/scripts reproductibles ? Environnements ?**
- Environnement `uv` : `pyproject.toml` + `uv.lock` (Python ≥ 3.10 < 3.13, torch,
  torchvision, scikit-learn…). Pas de Docker.
- `SEED = 42` posé sur `random`, `numpy` et `torch` ; chemins relatifs uniquement.
- Caches avec contrôle de validité (inventaire parquet, vignettes, `.npy` de features,
  banc de mesure conditionné à la machine) ; `features_meta.json` porte architecture,
  nom et URL exacte des poids, couche, preprocessing, versions, MD5 de chaque `.npy`.
- Test gelé dans un CSV qui fait foi ; assertions qui interrompent le notebook en cas
  de fuite ou d'index inattendu ; contrôle d'alignement index ↔ matrice sur pièces.
- Deux scripts : `exporter_figures.py` et `construire_support.py` (support régénérable).

**Comment packageriez-vous le modèle pour production (API, batch, edge) ?**
En **batch** : c'est de l'inférence pure et le besoin est d'étiqueter des millions
d'images, pas de répondre en temps réel. Tout ce qu'il faut transporter tient dans deux
fichiers : les poids ResNet50 gelés + le preprocessing (meta JSON), et deux centres de 18
coordonnées + la matrice PCA (ou la tête de 4 098 paramètres). Étiqueter une image =
extraire, normaliser, projeter, distance aux deux centres. Une API n'a pas été construite.

**Quelles contraintes infra (GPU, latence, mémoire) avez-vous prises en compte ?**
Mesuré sur i7-1165G7, 4 cœurs, sans GPU : 104,7 ms/image (extraction réelle), soit
**116 h** pour 4 M ; banc de taille de lot : le lot n'est pas un levier (< 20 % d'écart).
Hypothèse GPU explicitement étiquetée : 500 img/s → 2,2 h ≈ 1 € à 0,40 €/h. Mémoire :
4 M × 2 048 float32 = **31 Gio** (15 en float16) → clustering incrémental
(MiniBatchKMeans) ou réduction préalable ; tout ce qui compare les paires (hiérarchique,
t-SNE, déduplication visuelle) est exclu : 8 × 10¹² distances, 29 To.

**Avez-vous un plan de monitoring / recalage en production ?**
Esquissé dans les recommandations, pas implémenté : contrôle qualité humain par
échantillonnage dimensionné sur les 0,045 s de radiologue par image que le budget achète ;
routage des cas sous un seuil de marge vers un radiologue ; suivi des trois variables de
contrôle comme détecteurs de dérive d'acquisition (nouvelle machine, nouveau cadrage) ;
recall mesuré sur un jeu externe avant toute mise en route.

---

## 11. Aspects pratiques et organisationnels

**Combien de temps et quelles ressources ont été nécessaires pour l'annotation et l'entraînement ?**
Annotation : aucune faite par moi, les labels étaient fournis ; l'alternative humaine a
été chiffrée (4 M images à 4 s et 100 €/h = 444 000 €, 2,8 années-homme, 89 fois le
budget). Calcul : extraction des trois variantes ≈ 6 min CPU (138 s + 112 s + 190 s) ;
K-Means sur 1 293 images 0,03 s ; entraînement d'une tête linéaire une fraction de
seconde, d'où les 10 graines ; exécution complète du notebook 1 ≈ 7 min. Enveloppe
projet : 40 h, cours compris.

**Quels outils ou plateformes ont facilité votre travail ?**
Python, uv, Jupyter, PyTorch / torchvision (modèles pré-entraînés), scikit-learn
(PCA, t-SNE, K-Means, DBSCAN, agglomératif, métriques), pandas / pyarrow (parquet),
Pillow, matplotlib / seaborn, python-pptx pour le support. Aucun outil de labelling.

**Avez-vous documenté les choix et pipelines pour un futur collègue ?**
Oui : `README.md`, `docs/comprehension-mission.md` (contexte, Definition of done),
`docs/organisation-du-travail.md`, `docs/plan-de-taches.md` (chaque tâche cochée avec
son résultat chiffré), notebooks rédigés avec une cellule d'observations après chaque
résultat, tableau des fichiers transmis entre notebooks, fichiers meta JSON dont
l'avertissement sur le protocole.

---

## 12. Risques, limites et éthique

**Quelles limites majeures identifiées pour votre solution ?**
1. Le clustering sépare le protocole d'acquisition, pas la pathologie ; le test partage
   ce biais, donc les 0,90 sont probablement très optimistes.
2. 67 images d'entraînement et 29 de test : aucun écart inférieur à ~10 points n'est
   concluant ; l'IC de l'ARI va de 0,29 à 0,77.
3. Aucune vérité sur les 1 226 images faibles.
4. Étiquettes faibles fausses une fois sur sept, dans le sens le plus coûteux (recall 80 %).
5. Circularité : étiquettes fabriquées et réapprises dans le même espace ResNet50.
6. Pas d'identifiant patient : fuite résiduelle possible entre coupes voisines d'un même
   examen (plus proche paire train / faible à 1,3 niveau de gris pour un seuil de copie à 1,0).

**Quels risques liés à la qualité des labels, au coverage des données ou à l'éthique ?**
Labels : 4 millions d'étiquettes fausses si le modèle trie des machines d'imagerie ; FN
majoritaires. Couverture : une source par classe, des îlots entiers sans aucun label.
Éthique : une tumeur manquée par un étiquetage automatique non contrôlé est un préjudice
patient ; un modèle qui affiche 0,93 sur ce jeu et s'effondre dans un autre hôpital est
pire qu'aucun modèle, parce qu'il inspire confiance.

**Comment gérez-vous les données sensibles (anonymisation, consentement) ?**
Le jeu est livré anonymisé : noms de fichiers UUID, aucune métadonnée patient, aucun
identifiant. Les seules traces de provenance sont des filigranes de site et des
incrustations de console, pas des données personnelles. Le dossier `data/` est exclu du
dépôt git. Le consentement relève des partenaires hospitaliers en amont ; je n'ai pas
d'information dessus et je l'indiquerais comme prérequis avant tout passage à l'échelle.

---

## 13. Améliorations et perspectives

**Que feriez-vous en priorité si vous aviez plus de données ou de temps ?**
Annoter quelques centaines d'images supplémentaires **en couvrant plusieurs protocoles
d'acquisition**, avec identifiant patient, et constituer un jeu de validation externe
(autre hôpital). C'est la recommandation finale : financer de l'annotation avant du
calcul. Sans cela aucune comparaison de méthodes ne peut être tranchée.

**Quelles extensions techniques envisagez-vous ?**
- Active learning : la marge est déjà calculée ; faire annoter en priorité les images
  les moins sûres.
- Self-supervised (SimCLR, DINO) sur les 1 226 images pour un extracteur adapté aux IRM,
  qui casserait aussi la circularité ResNet50.
- Fine-tuning partiel du backbone une fois quelques centaines de labels disponibles.
- Grad-CAM pour vérifier que la décision regarde la lésion et non le cou ou le cadre.
- Label propagation sur le graphe k-NN comme alternative au K-Means.

**Comment scaleriez-vous la solution à une production industrielle ?**
Inférence GPU par lots (≈ 2 h pour 4 M), vecteurs en float16, projection PCA puis
MiniBatchKMeans ou simple affectation aux centres connus, seuil de marge pour routage
humain, échantillonnage QC financé sur le budget, monitoring des variables
d'acquisition, et un jeu de validation externe gelé comme condition d'entrée.

---

## 14. Questions de synthèse et décisions

**Si vous ne pouvez garder qu'un seul élément de votre pipeline, lequel et pourquoi ?**
Les garde-fous d'évaluation : déduplication (MD5 + visuelle + miroirs) et test gelé dès
le départ, protégés par des assertions. Sans eux, 47 images fortes auraient fuité vers le
jeu faible et tous les chiffres auraient été flatteurs et faux. C'est ce qui a permis de
conclure « pas de gain démontrable » au lieu de « +10 points » — le seul résultat de ce
projet qui a de la valeur pour une décision.

**Quelle hypothèse, si fausse, remettrait le projet en question ?**
Que les descripteurs d'un réseau entraîné sur des photographies encodent la pathologie
et non les conditions d'acquisition. Le projet montre qu'elle est au moins partiellement
fausse sur ce jeu : le cadrage y est presque aussi lisible que le diagnostic. Corollaire :
l'hypothèse que les 1 226 images non étiquetées ressemblent aux 67 étiquetées n'est
vérifiable par personne.

**Quel moteur de valeur (KPI) montrerez-vous au dirigeant pour justifier la suite du projet ?**
Le coût évité conditionné au recall : la lecture humaine des 4 M d'images vaut 444 k€,
le calcul ~1 €. Mais aujourd'hui le KPI qui compte — cancers manqués sur le test, 2 sur
15 — n'a pas bougé d'une unité grâce à la masse d'images. La suite se justifie par un
investissement borné (quelques centaines d'annotations multi-protocoles) qui rend le
recall enfin mesurable, pas par le lancement des 4 M.

---

## 15. Questions pièges possibles

**Les gains proviennent-ils vraiment de la méthode semi-supervisée ou d'un meilleur tuning/augmentation ?**
Ni l'un ni l'autre : il n'y a pas de gain démontrable. Mêmes hyperparamètres partout,
aucune augmentation, époques fixées a priori, seule la donnée change. Le +0,022 de F1
est une image sur 29, IC [0,000 ; +0,115]. Et j'assume le point fragile : si on avait
arrêté le supervisé à la 20ᵉ époque (F1 0,933), il l'emportait — on ne l'a pas fait parce
que choisir l'arrêt en regardant le test revient à tricher. Ce qu'apporte la masse est une
régularisation, pas de l'information.

**Comment réagiriez-vous si la performance chutait en production ?**
D'abord vérifier la dérive d'acquisition avec les variables de contrôle (contraste,
cadrage, symétrie) : c'est le scénario attendu, un nouvel hôpital où le protocole ne
coïncide plus avec le diagnostic. Basculer les cas sous le seuil de marge vers la lecture
humaine, augmenter l'échantillonnage QC, geler l'étiquetage automatique sur le flux
concerné, puis ré-annoter un échantillon de la nouvelle source et ré-ajuster la tête (une
fraction de seconde) après avoir revalidé sur un test externe.

**Avez-vous testé la sensibilité aux hyperparamètres essentiels ?**
Oui pour tout ce qui structure le pipeline : espace des features (3 options, 0,883 contre
0,636), nombre de composantes (2 / 18 / 2 048, ARI stable), graines K-Means (5, identiques
au millième) et `n_init` = 20, grille DBSCAN 4 × 5, seuil de quasi-doublon (1 / 2 / 5 / 10),
seuil de symétrie (0,20 à 0,40), perplexité t-SNE (5 / 30 / 50), taille de lot au banc,
trois extracteurs, stabilité à 80 % des images, 10 graines d'entraînement. Volontairement
**non** exploré : lr, weight decay et nombre d'époques de la tête, fixés avant résultats
pour ne pas consommer le test — avec 29 images, toute recherche d'hyperparamètres sur le
test serait du surapprentissage déguisé.
