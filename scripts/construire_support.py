"""Génère le support de soutenance du Projet 10 (livrables/Camara_Lamine_3_Support_072026.pptx).

Reprend le template visuel des soutenances P7/P8/P9 : marine #0F2F52, ambre #F59E0B,
Calibri, barre latérale ambre, kicker de section, carte grise de chiffres à droite,
footer marine paginé, slides titre et conclusion sur fond marine.

Le contenu vient des deux notebooks. Les figures sont produites par
`scripts/exporter_figures.py`, à relancer avant celui-ci si un chiffre change.

    uv run python scripts/construire_support.py
"""

from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

RACINE = Path(__file__).resolve().parent.parent
ASSETS = RACINE / "assets"
SORTIE = RACINE / "livrables" / "Camara_Lamine_3_Support_072026.pptx"

NAVY = RGBColor(0x0F, 0x2F, 0x52)
AMBER = RGBColor(0xF5, 0x9E, 0x0B)
INK = RGBColor(0x1F, 0x29, 0x37)
GREY = RGBColor(0xF3, 0xF4, 0xF6)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
ROUGE = RGBColor(0xB9, 0x1C, 0x1C)
FONT = "Calibri"

FOOTER = "Projet 10 — BrainScanAI  •  Lamine CAMARA"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
PAGES = []


def rect(slide, x, y, w, h, color, rounded=False):
    shp = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE,
        Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = color
    shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def text(slide, x, y, w, h, paras, align=PP_ALIGN.LEFT, space_after=4):
    """paras : liste de paragraphes ; chaque paragraphe = liste de runs
    (texte, taille, gras, couleur)."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, runs in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space_after)
        for (t, size, bold, color) in runs:
            r = p.add_run()
            r.text = t
            r.font.name = FONT
            r.font.size = Pt(size)
            r.font.bold = bold
            r.font.color.rgb = color
    return tb


def bullets(slide, x, y, w, h, items, size=15, space_after=8):
    paras = [[("▸  ", size, True, AMBER), (t, size, False, INK)] for t in items]
    return text(slide, x, y, w, h, paras, space_after=space_after)


def stat_rows(slide, x, y, pairs, num_w=2.0, lab_w=3.0, step=0.85):
    for i, (num, lab) in enumerate(pairs):
        text(slide, x, y + i * step, num_w, 0.55, [[(num, 26, True, AMBER)]])
        text(slide, x + num_w - 0.1, y + i * step + 0.10, lab_w, 0.60,
             [[(lab, 12.5, False, INK)]])


def notes(slide, txt):
    slide.notes_slide.notes_text_frame.text = txt


def content_slide(kicker, title, note=""):
    s = prs.slides.add_slide(BLANK)
    rect(s, 0, 0, 0.30, 7.5, AMBER)
    text(s, 0.70, 0.55, 12.0, 0.30, [[(kicker, 11, True, AMBER)]])
    text(s, 0.70, 0.90, 12.0, 0.70, [[(title, 32, True, NAVY)]])
    rect(s, 0.70, 1.70, 1.20, 0.04, AMBER)
    rect(s, 0, 7.15, 13.333, 0.35, NAVY)
    text(s, 0.40, 7.17, 9.0, 0.30, [[(FOOTER, 10, False, WHITE)]])
    if note:
        notes(s, note)
    PAGES.append(s)
    return s


def figure(slide, nom, x, y, largeur_max, hauteur_max):
    """Place une figure en respectant son rapport et le cadre alloué."""
    px, py = Image.open(ASSETS / nom).size
    ratio = px / py
    w, h = largeur_max, largeur_max / ratio
    if h > hauteur_max:
        h, w = hauteur_max, hauteur_max * ratio
    slide.shapes.add_picture(str(ASSETS / nom), Inches(x + (largeur_max - w) / 2),
                             Inches(y), width=Inches(w), height=Inches(h))


def carte(slide, titre, items, x=7.40, y=2.10, w=5.20, h=4.80, size=13, space_after=7):
    rect(slide, x, y, w, h, GREY)
    text(slide, x + 0.30, y + 0.15, w - 0.6, 0.50, [[(titre, 16, True, NAVY)]])
    bullets(slide, x + 0.30, y + 0.70, w - 0.7, h - 0.9, items, size=size,
            space_after=space_after)


# ============================================================ 1. TITRE
s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, 13.333, 7.5, NAVY)
rect(s, 0, 6.70, 13.333, 0.15, AMBER)
text(s, 0.80, 1.20, 11.5, 0.40,
     [[("PROJET 10  •  FORMATION AI ENGINEER  •  APPROCHES SEMI-SUPERVISÉES", 14, True, AMBER)]])
text(s, 0.80, 1.90, 11.7, 2.20,
     [[("Labelliser 4 millions d'IRM", 52, True, WHITE)],
      [("sans radiologue : est-ce possible ?", 52, True, WHITE)]])
text(s, 0.80, 4.40, 11.9, 0.60,
     [[("BrainScanAI — regroupement automatique et apprentissage semi-supervisé",
        22, False, WHITE)]])
text(s, 0.80, 5.05, 11.5, 0.40,
     [[("1 322 IRM  •  96 étiquettes expertes  •  budget 5 000 € pour 4 M d'images",
        16, False, AMBER)]])
text(s, 0.80, 6.00, 11.0, 1.00,
     [[("Lamine CAMARA", 14, False, WHITE)], [("Soutenance — 2026", 14, False, WHITE)]])
notes(s, "30 s — Data Scientist junior chez CurelyticsIA. L'objet : dire à Clara si "
         "les 4 millions d'images peuvent être étiquetées pour 5 000 €.")
PAGES.append(s)

# ============================================================ 2. DÉROULÉ
s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, 0.30, 7.5, AMBER)
text(s, 0.70, 0.55, 12.0, 0.70, [[("Déroulé de la présentation", 32, True, NAVY)]])
rect(s, 0.70, 1.70, 1.20, 0.04, AMBER)
agenda = [
    ("01", "Les données, et le piège qu'elles cachaient"),
    ("02", "La chaîne de traitement et les choix mesurés"),
    ("03", "Ce que le regroupement sépare réellement"),
    ("04", "Résultats : supervisé contre semi-supervisé"),
    ("05", "Passage à l'échelle et recommandation"),
]
for i, (num, lab) in enumerate(agenda):
    y = 2.30 + i * 0.85
    text(s, 0.90, y, 0.80, 0.50, [[(num, 24, True, AMBER)]])
    text(s, 2.00, y + 0.05, 10.5, 0.50, [[(lab, 20, False, INK)]])
rect(s, 0, 7.15, 13.333, 0.35, NAVY)
text(s, 0.40, 7.17, 9.0, 0.30, [[(FOOTER, 10, False, WHITE)]])
notes(s, "20 s — 15 minutes. La conclusion est annoncée dès la slide suivante, "
         "le reste la démontre.")
PAGES.append(s)

# ============================================================ 3. LA RÉPONSE COURTE
s = content_slide("01  •  CONTEXTE", "La question posée, et la réponse courte",
                  "1 min 30 — J'annonce le verdict tout de suite. Le reste de la "
                  "présentation le démontre. C'est un résultat négatif, et c'est "
                  "précisément ce qui a de la valeur ici.")
text(s, 0.90, 2.15, 6.0, 0.40, [[("Ce qu'on m'a demandé", 16, True, NAVY)]])
text(s, 0.90, 2.65, 6.0, 1.6,
     [[("Extraire des features avec un réseau pré-entraîné, regrouper les images sans "
        "étiquette pour leur en attribuer une, puis entraîner un modèle sur ces "
        "étiquettes « faibles » avant de le corriger sur les rares étiquettes sûres.",
        14.5, False, INK)]])
text(s, 0.90, 4.45, 6.0, 0.40, [[("Ce que j'ai trouvé", 16, True, NAVY)]])
text(s, 0.90, 4.95, 6.0, 1.8,
     [[("Le protocole fonctionne, mais n'apporte aucun gain mesurable. Surtout, le "
        "regroupement ne sépare pas les cerveaux malades des cerveaux sains : il sépare "
        "deux façons de photographier les patients.", 14.5, True, ROUGE)]])
carte(s, "En trois chiffres", [], h=4.80)
stat_rows(s, 7.80, 2.85, [
    ("0", "gain sur le recall : 2 cancers manqués sur 15, avec ou sans la masse d'images"),
    ("0,752", "lien du cadrage avec les groupes — plus fort que celui du diagnostic (0,741)"),
    ("444 k€", "coût d'une relecture humaine des 4 M d'images, soit 89 fois le budget"),
], num_w=1.9, lab_w=2.9, step=1.25)

# ============================================================ 4. LES DONNÉES
s = content_slide("01  •  CONTEXTE", "1 506 fichiers, 1 322 images exploitables",
                  "1 min — La notice annonçait 1 500 images en niveaux de gris. Rien "
                  "n'était exact. La première tâche a été de reconstituer un jeu propre.")
stat_rows(s, 0.90, 2.20, [
    ("1 506", "fichiers livrés, en 512 × 512 pixels"),
    ("96", "images diagnostiquées par un radiologue"),
    ("1 226", "images sans aucune étiquette"),
    ("29", "images de test gelées avant tout calcul"),
], num_w=1.7, lab_w=4.3, step=1.10)
carte(s, "Ce que la notice ne disait pas", [
    "1 506 fichiers et non 1 500.",
    "Toutes stockées en couleur, alors que 1 496 sont en niveaux de gris.",
    "10 images portent de la couleur ajoutée, dont 2 un bandeau de texte incrusté ; "
    "les autres se limitent à de fines bordures colorées.",
    "Ces marquages sont des repères de console : le jeu a été agrégé depuis "
    "plusieurs sources.",
    "16 images à très faible contraste, toutes lisibles — conservées, aucun filtre.",
], size=13.5)

# ============================================================ 5. LE PIÈGE
s = content_slide("01  •  CONTEXTE",
                  "⚠  Les deux classes diffèrent d'abord par le protocole",
                  "1 min 30 — LE point de la présentation. Regardez les images : ce qui "
                  "saute aux yeux n'est pas la tumeur, c'est le cadrage et le plan de "
                  "coupe. Un modèle peut apprendre la machine au lieu de la maladie.")
figure(s, "apercu_normal_vs_cancer.png", 0.70, 2.05, 11.9, 3.55)
text(s, 0.90, 5.80, 11.5, 1.1,
     [[("« normal » : coupes horizontales, cadrées sur le cerveau.        "
        "« cancer » : trois plans de coupe, champ large descendant jusqu'au cou.",
        14, False, INK)],
      [("Les deux classes viennent de sources différentes. Un modèle peut afficher "
        "d'excellents scores en reconnaissant la source.", 14, True, NAVY)]])

# ============================================================ 6. DÉDUPLICATION
s = content_slide("01  •  CONTEXTE", "47 images fuyaient d'un jeu à l'autre",
                  "1 min — Sans ce nettoyage, le modèle aurait été évalué sur des images "
                  "vues à l'entraînement. Le point à retenir : le MD5 ne suffisait pas.")
stat_rows(s, 0.90, 2.25, [
    ("31", "images étiquetées recopiées dans le dossier « sans label »"),
    ("16", "de plus, dont 11 par simple retournement horizontal"),
    ("184", "images retirées au total : 65 doublons internes, 31 fuites exactes, 88 quasi-doublons"),
], num_w=1.5, lab_w=4.5, step=1.15)
text(s, 0.90, 5.85, 6.2, 1.0,
     [[("Une image et son miroir sont deux fichiers différents, mais un réseau de "
        "convolution y voit la même chose.", 14, True, NAVY)]])
carte(s, "Comment elles ont été trouvées", [
    "Empreinte MD5 pour les copies exactes.",
    "Comparaison de vignettes 32 × 32 et de leurs miroirs pour le reste.",
    "Le jeu avait déjà été augmenté par symétrie : la fuite aurait été totale "
    "et invisible.",
    "Assertions automatiques : aucune empreinte ne peut apparaître dans deux jeux.",
], size=13.5)

# ============================================================ 7. LA CHAÎNE
s = content_slide("02  •  MÉTHODE", "La chaîne de traitement, en cinq étapes",
                  "1 min — Aucun réseau n'est réentraîné : le CNN sert d'extracteur, "
                  "couches gelées, comme le demande la mission.")
etapes = [
    ("1  Préparation", "redimensionnement 224 × 224, normalisation ImageNet"),
    ("2  Extraction", "ResNet50 pré-entraîné, toutes couches gelées → 2 048 mesures par image"),
    ("3  Réduction", "PCA à 18 composantes, nombre fixé par analyse parallèle (60 % de variance)"),
    ("4  Regroupement", "K-Means à 2 groupes, retenu sur sa stabilité au rejeu (0,989)"),
    ("5  Étiquetage faible", "1 226 étiquettes attribuées, avec une marge de confiance par image"),
]
for i, (titre_etape, detail) in enumerate(etapes):
    y = 2.25 + i * 0.82
    text(s, 0.90, y, 3.0, 0.40, [[(titre_etape, 17, True, AMBER)]])
    text(s, 3.95, y + 0.04, 8.6, 0.50, [[(detail, 15, False, INK)]])
text(s, 0.90, 6.50, 11.5, 0.50,
     [[("Cinq méthodes comparées : K-Means, DBSCAN, Ward, liaison moyenne cosinus, et "
        "un découpage au hasard comme point zéro. Ward obtient un meilleur ARI "
        "(0,620 contre 0,528) mais ne tient pas au rejeu (0,871) : c'est la stabilité "
        "qui a tranché.", 13.5, False, INK)]])

# ============================================================ 8. CHOIX DE L'ESPACE
s = content_slide("02  •  MÉTHODE", "Un prérequis de la consigne, mesuré puis écarté",
                  "1 min — Question probable : « pourquoi n'avez-vous pas standardisé ? ». "
                  "Réponse : je l'ai fait, mesuré, et c'était le pire choix. 44,8 % des "
                  "coordonnées valent zéro.")
figure(s, "choix_espace.png", 0.70, 2.05, 7.6, 3.6)
text(s, 0.90, 5.85, 7.2, 1.1,
     [[("Cause : 44,8 % des coordonnées valent zéro. Les détecteurs presque toujours "
        "éteints ont un écart-type minuscule, et diviser par ce presque-rien fait "
        "exploser leurs rares réveils.", 13.5, False, INK)]])
carte(s, "Décider sur mesure", [
    "La consigne donnait la standardisation en prérequis.",
    "Mesurée, elle tombe sous le classifieur qui répond « cancer » sans regarder.",
    "Retenu : la mise des vecteurs à même longueur.",
    "Second verdict indépendant côté K-Means : ARI 0,528 contre 0,295.",
], x=8.55, y=2.10, w=4.05, h=3.9, size=13)

# ============================================================ 9. CE QUE ÇA SÉPARE
s = content_slide("03  •  LE CONSTAT",
                  "Le regroupement sépare le cadrage, pas la pathologie",
                  "1 min 30 — Le lien avec les groupes est mesuré sur les 1 293 "
                  "images, celui avec le diagnostic sur les 67 étiquetées : c'est tout "
                  "ce dont on dispose. La mesure est une AUC symétrisée — 0,5 signifie "
                  "aucun lien, 1 un lien parfait.")
figure(s, "clusters_vs_controle.png", 0.70, 2.45, 7.6, 3.3)
text(s, 0.90, 4.85, 7.2, 1.4,
     [[("Le lien du cadrage avec les groupes (0,752) dépasse son lien avec le diagnostic "
        "(0,741). L'orientation de la coupe atteint 0,696 alors qu'elle est muette sur "
        "le diagnostic (0,538).", 13.5, False, INK)],
      [("Mesure : AUC symétrisée, 0,5 = aucun lien. Côté groupes sur les 1 293 images, "
        "côté diagnostic sur les 67 étiquetées.", 12, False, ROUGE)]])
carte(s, "Conséquence directe", [
    "Les 86,6 % d'accuracy face au radiologue s'expliquent en grande partie par la "
    "coïncidence entre source et diagnostic.",
    "Pas par une détection de tumeurs.",
    "Et cette accuracy masque l'erreur qui compte : le recall des étiquettes du "
    "regroupement n'est que de 80 %, soit 7 cancers sur 35 classés « normal ».",
    "Sur des images d'un autre hôpital, où le protocole ne coïnciderait plus avec le "
    "diagnostic, les scores s'effondreraient sans prévenir.",
], x=8.55, y=2.10, w=4.05, h=4.4, size=13)

# ============================================================ 10. LE PROTOCOLE
s = content_slide("04  •  RÉSULTATS", "Un protocole conçu pour être équitable",
                  "1 min — Insister : mêmes réglages partout, seule la donnée change. "
                  "Sinon la comparaison ne vaut rien.")
protocoles = [
    ("Référence supervisée", "67 images sûres du radiologue, rien d'autre"),
    ("Faible seul", "1 226 étiquettes du regroupement, aucune image experte"),
    ("Semi-supervisé", "les 1 226 étiquettes faibles, puis le même modèle poursuit "
     "sur les 67 images sûres"),
]
for i, (nom, detail) in enumerate(protocoles):
    y = 2.25 + i * 1.00
    text(s, 0.90, y, 3.4, 0.40, [[(nom, 18, True, AMBER)]])
    text(s, 0.90, y + 0.42, 5.9, 0.55, [[(detail, 14, False, INK)]])
text(s, 0.90, 5.55, 6.2, 1.3,
     [[("La phase finale sur les 67 images dure le même nombre d'époques dans les deux "
        "protocoles comparés : le seul écart est ce que le modèle a vu avant.",
        14, True, NAVY)]])
carte(s, "Garanties d'évaluation", [
    "29 images gelées dès le premier jour, jamais vues par aucun modèle.",
    "Absence de recouvrement vérifiée sur les empreintes de fichiers, pas sur les noms.",
    "Tout rejoué sur 10 tirages aléatoires.",
    "Nombre d'époques fixé avant de voir le moindre résultat — sinon on choisit "
    "l'arrêt en regardant la note.",
], size=13)

# ============================================================ 11. RÉSULTATS
s = content_slide("04  •  RÉSULTATS", "Aucun gain démontrable sur ce qui compte",
                  "1 min 30 — Le F1 monte, mais d'une seule image. Le recall ne bouge "
                  "pas. En médical, c'est le recall qui décide.")
figure(s, "resultats_protocoles.png", 0.70, 2.00, 7.7, 3.75)
text(s, 0.90, 5.95, 7.3, 1.1,
     [[("Le F1 passe de 0,906 à 0,929, mais les deux modèles ne se contredisent que sur "
        "une seule image de test, et l'intervalle de confiance touche zéro.",
        13.5, False, INK)]])
carte(s, "Ce qu'il faut retenir", [
    "Recall identique : 2 cancers manqués sur 15, partout.",
    "En contexte médical, le faux négatif est l'erreur la plus coûteuse.",
    "La masse de 1 226 images ne l'a pas réduite d'une unité.",
    "Apport réel mais modeste : le supervisé surapprend ses 67 images "
    "(0,933 puis retour à 0,897), le semi-supervisé reste stable.",
], x=8.65, y=2.10, w=3.95, h=4.6, size=12.5)

# ============================================================ 12. L'ARTEFACT
s = content_slide("04  •  RÉSULTATS", "Le second réseau démasque un artefact",
                  "1 min 30 — Le moment le plus utile du projet. Sans cette variante, "
                  "je vous présentais « on peut se passer de radiologue » comme une "
                  "conclusion. C'était un artefact de méthode.")
figure(s, "artefact_densenet.png", 0.70, 2.05, 7.7, 3.5)
text(s, 0.90, 5.75, 7.3, 1.2,
     [[("Un modèle entraîné sur les seules étiquettes du regroupement atteignait 0,889 — "
        "presque le score obtenu avec les étiquettes du radiologue.", 13.5, False, INK)]])
carte(s, "Pourquoi c'était trompeur", [
    "Les étiquettes ont été fabriquées en regroupant les images dans l'espace "
    "du ResNet50.",
    "Les réapprendre avec ce même réseau revenait à redécouvrir un découpage "
    "qu'on avait soi-même tracé.",
    "Le DenseNet201, indépendant, montre ce qu'elles valent réellement : le recall "
    "tombe à 0,620.",
    "Plus d'un cancer sur trois passe à travers.",
    "Le verdict principal tient, lui : +0,017 de F1 contre +0,022, même recall "
    "de 0,867.",
], x=8.65, y=2.10, w=3.95, h=4.7, size=12.5)

# ============================================================ 13. PASSAGE À L'ÉCHELLE
s = content_slide("05  •  DÉCISION",
                  "Le calcul ne coûte rien, la relecture humaine si",
                  "1 min 30 — Débit mesuré sur un banc réel, pas estimé. La question "
                  "n'est pas le matériel : c'est de savoir si on peut se passer de "
                  "lecture humaine.")
stat_rows(s, 0.90, 2.25, [
    ("≈ 1 €", "de location GPU pour étiqueter les 4 M d'images"),
    ("0,02 %", "du budget de 5 000 € consommé par le calcul"),
    ("444 000 €", "coût d'une relecture humaine des mêmes images"),
    ("0,045 s", "de radiologue par image : voilà ce que le budget achète"),
], num_w=2.1, lab_w=4.0, step=1.10)
carte(s, "Contraintes techniques à l'échelle", [
    "31 Gio de vecteurs pour 4 M d'images : ne tient pas en mémoire.",
    "Le regroupement devra être incrémental (MiniBatchKMeans) ou précédé d'une "
    "réduction de dimension.",
    "Mesuré sur un processeur portable sans carte graphique ; le débit GPU est une "
    "hypothèse explicitement étiquetée comme telle.",
], size=13)

# ============================================================ 14. RECOMMANDATION
s = content_slide("05  •  DÉCISION", "Ma recommandation : ne pas lancer maintenant",
                  "1 min 30 — Le refus n'est pas budgétaire. C'est qu'on ignore ce que "
                  "le modèle reconnaît. Les cinq conditions sont la feuille de route.")
conditions = [
    "Valider sur des images d'une autre provenance — préalable absolu, sans quoi aucun "
    "score n'est interprétable.",
    "Équilibrer les protocoles d'acquisition entre les classes, ou mesurer explicitement "
    "ce sur quoi le modèle s'appuie.",
    "Réserver une part du budget à un contrôle humain par échantillonnage, dimensionné "
    "sur les 0,045 seconde par image.",
    "Router les cas incertains vers un radiologue, via la marge déjà calculée pour "
    "chaque image.",
    "Ne jamais présenter le recall seul : répondre « cancer » partout donne un recall "
    "parfait pour un F1 de 0,682.",
]
for i, condition in enumerate(conditions):
    y = 2.20 + i * 0.78
    text(s, 0.90, y, 0.5, 0.40, [[(str(i + 1), 20, True, AMBER)]])
    text(s, 1.50, y + 0.04, 11.0, 0.65, [[(condition, 14.5, False, INK)]])
rect(s, 0.90, 6.18, 11.6, 0.72, GREY)
text(s, 1.10, 6.32, 11.2, 0.50,
     [[("Investir 5 000 € pour étiqueter 4 M d'images avec un modèle qui trie peut-être "
        "des machines d'imagerie produirait 4 millions d'étiquettes fausses.",
        14, True, ROUGE)]])

# ============================================================ 15. CONCLUSION
s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, 13.333, 7.5, NAVY)
rect(s, 0, 3.55, 13.333, 0.10, AMBER)
text(s, 0.80, 1.85, 11.8, 1.6, [[("Annotez d'abord.", 66, True, WHITE)]])
text(s, 0.80, 3.85, 11.5, 0.60,
     [[("Quelques centaines d'images  •  plusieurs protocoles d'acquisition",
        26, False, AMBER)]])
text(s, 0.80, 4.60, 11.5, 1.10,
     [[("67 images d'entraînement et 29 de test : c'est ce qui rend tout écart non "
        "concluant. Une seule image de test déplace un score de trois points et demi.",
        18, False, WHITE)]])
text(s, 0.80, 5.90, 11.0, 0.50, [[("Merci — questions & discussion", 20, False, AMBER)]])
text(s, 0.80, 6.60, 11.0, 0.40,
     [[("Lamine CAMARA  •  Projet 10 — Formation AI Engineer  •  2026", 14, False, WHITE)]])
notes(s, "30 s — La demande est simple et bornée : financer de l'annotation avant de "
         "financer du calcul. Le facteur limitant est dans les données, pas dans "
         "l'algorithme.")
PAGES.append(s)

# ============================================================ pagination
total = len(PAGES)
for i, s in enumerate(PAGES, start=1):
    if i in (1, total):          # titre et conclusion : pas de numéro
        continue
    text(s, 12.13, 7.17, 1.0, 0.30, [[(f"{i} / {total}", 10, False, WHITE)]])

if __name__ == "__main__":
    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(SORTIE))
    print(f"Support écrit : {SORTIE} ({total} slides)")
