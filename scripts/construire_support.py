"""Construit le support de soutenance (13 slides + titre) à partir des résultats
des deux notebooks. Relancer après toute modification des chiffres ou des figures.

    uv run python scripts/construire_support.py
"""

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Emu, Inches, Pt

RACINE = Path(__file__).resolve().parent.parent
ASSETS = RACINE / "assets"
SORTIE = RACINE / "livrables" / "Camara_Lamine_3_Support_072026.pptx"

ENCRE = RGBColor(0x0B, 0x0B, 0x0B)
SECONDAIRE = RGBColor(0x52, 0x51, 0x4E)
MUET = RGBColor(0x89, 0x87, 0x81)
BLEU = RGBColor(0x2A, 0x78, 0xD6)
ORANGE = RGBColor(0xEB, 0x68, 0x34)
ROUGE = RGBColor(0xD0, 0x3B, 0x3B)
SURFACE = RGBColor(0xFC, 0xFC, 0xFB)
POLICE = "Segoe UI"

L, H = Inches(13.333), Inches(7.5)
MARGE = Inches(0.62)
LARGEUR_UTILE = L - 2 * MARGE


def presentation() -> Presentation:
    prs = Presentation()
    prs.slide_width, prs.slide_height = L, H
    return prs


def nouvelle(prs):
    diapo = prs.slides.add_slide(prs.slide_layouts[6])
    fond = diapo.background.fill
    fond.solid()
    fond.fore_color.rgb = SURFACE
    return diapo


def bloc(diapo, x, y, largeur, hauteur, texte, taille, couleur, gras=False,
         interligne=1.15, alignement=PP_ALIGN.LEFT, italique=False):
    zone = diapo.shapes.add_textbox(x, y, largeur, hauteur)
    cadre = zone.text_frame
    cadre.word_wrap = True
    cadre.margin_left = cadre.margin_right = cadre.margin_top = cadre.margin_bottom = 0
    for i, ligne in enumerate(texte.split("\n")):
        para = cadre.paragraphs[0] if i == 0 else cadre.add_paragraph()
        para.alignment = alignement
        para.line_spacing = interligne
        seq = para.add_run()
        seq.text = ligne
        seq.font.size = Pt(taille)
        seq.font.bold = gras
        seq.font.italic = italique
        seq.font.color.rgb = couleur
        seq.font.name = POLICE
    return zone


def entete(diapo, numero, titre, accroche):
    """Bandeau commun : numéro, titre, et la phrase à retenir."""
    bloc(diapo, MARGE, Inches(0.34), Inches(1.0), Inches(0.3),
         f"{numero:02d}", 12, MUET, gras=True)
    bloc(diapo, MARGE, Inches(0.72), LARGEUR_UTILE, Inches(0.8),
         titre, 30, ENCRE, gras=True, interligne=1.0)
    y = Inches(1.52)
    if accroche:
        bloc(diapo, MARGE, y, LARGEUR_UTILE, Inches(0.55),
             accroche, 15, SECONDAIRE, interligne=1.2)
        y = Inches(2.10)
    filet = diapo.shapes.add_shape(1, MARGE, Inches(1.42), Inches(1.15), Emu(28575))
    filet.fill.solid()
    filet.fill.fore_color.rgb = BLEU
    filet.line.fill.background()
    filet.shadow.inherit = False
    return y


def image_centree(diapo, nom, haut, hauteur_max):
    """Insère une figure en la centrant, sans jamais déborder en largeur."""
    from PIL import Image

    chemin = ASSETS / nom
    largeur_px, hauteur_px = Image.open(chemin).size
    ratio = largeur_px / hauteur_px
    hauteur = hauteur_max
    largeur = Emu(int(hauteur * ratio))
    if largeur > LARGEUR_UTILE:
        largeur = LARGEUR_UTILE
        hauteur = Emu(int(largeur / ratio))
    diapo.shapes.add_picture(str(chemin), Emu(int((L - largeur) / 2)), haut,
                             width=largeur, height=hauteur)


def puces(diapo, haut, items, taille=17, interligne=1.5):
    y = haut
    for texte, couleur, gras in items:
        bloc(diapo, MARGE + Inches(0.16), y, LARGEUR_UTILE - Inches(0.16), Inches(0.5),
             texte, taille, couleur, gras=gras, interligne=interligne)
        y += Inches(0.34 + 0.30 * (texte.count("\n") + 1))
    return y


def tuiles(diapo, haut, valeurs):
    """Rangée de chiffres-clés : la comparaison porte sur des ordres de grandeur."""
    n = len(valeurs)
    largeur = Emu(int((LARGEUR_UTILE - Inches(0.3) * (n - 1)) / n))
    for i, (chiffre, libelle, couleur) in enumerate(valeurs):
        x = MARGE + Emu(int(i * (largeur + Inches(0.3))))
        bloc(diapo, x, haut, largeur, Inches(0.9), chiffre, 40, couleur,
             gras=True, alignement=PP_ALIGN.CENTER, interligne=1.0)
        bloc(diapo, x, haut + Inches(0.78), largeur, Inches(0.9), libelle, 13,
             SECONDAIRE, alignement=PP_ALIGN.CENTER, interligne=1.25)


def construire() -> Presentation:
    prs = presentation()

    # ---- Titre ----
    d = nouvelle(prs)
    bloc(d, MARGE, Inches(2.35), LARGEUR_UTILE, Inches(0.4),
         "PROJET BRAINSCANAI — CURELYTICSIA", 14, BLEU, gras=True)
    bloc(d, MARGE, Inches(2.90), LARGEUR_UTILE, Inches(1.6),
         "Labelliser 4 millions d'IRM\nsans radiologue : est-ce possible ?",
         42, ENCRE, gras=True, interligne=1.08)
    bloc(d, MARGE, Inches(4.60), LARGEUR_UTILE, Inches(1.0),
         "Exploration, extraction de features, regroupement automatique\n"
         "et apprentissage semi-supervisé sur 1 322 radiographies cérébrales",
         17, SECONDAIRE, interligne=1.35)
    bloc(d, MARGE, Inches(6.35), LARGEUR_UTILE, Inches(0.4),
         "Lamine Camara  ·  Data Scientist junior, Computer Vision  ·  juillet 2026",
         13, MUET)

    # ---- 1. Contexte ----
    d = nouvelle(prs)
    y = entete(d, 1, "La question posée, et la réponse courte",
               "CurelyticsIA veut automatiser la détection de tumeurs cérébrales. "
               "Le budget d'étiquetage est de 5 000 € pour 4 millions d'images.")
    puces(d, y + Inches(0.25), [
        ("Ce qu'on m'a demandé", MUET, True),
        ("Extraire des features avec un réseau pré-entraîné, regrouper les images sans "
         "étiquette pour leur en attribuer une, puis entraîner un modèle sur ces "
         "étiquettes « faibles » avant de le corriger sur les rares étiquettes sûres.",
         ENCRE, False),
        ("Ce que j'ai trouvé", MUET, True),
        ("Le protocole fonctionne techniquement, mais il n'apporte aucun gain mesurable — "
         "et surtout, le regroupement ne sépare pas les cerveaux malades des cerveaux "
         "sains. Il sépare deux façons de photographier les patients.", ROUGE, True),
        ("C'est cette découverte, et non un score, qui doit guider la décision "
         "d'investissement.", SECONDAIRE, False),
    ], taille=16)

    # ---- 2. Les données ----
    d = nouvelle(prs)
    y = entete(d, 2, "1 506 fichiers, 1 322 images réellement exploitables",
               "Rien n'était utilisable tel quel : la première tâche a été de reconstituer "
               "un jeu de données propre.")
    tuiles(d, y + Inches(0.30), [
        ("1 506", "fichiers livrés\n512 × 512 pixels", ENCRE),
        ("96", "images diagnostiquées\npar un radiologue", BLEU),
        ("1 226", "images sans aucune\nétiquette", BLEU),
        ("29", "images de test gelées\navant tout calcul", ORANGE),
    ])
    puces(d, y + Inches(2.35), [
        ("La notice annonçait 1 500 images en niveaux de gris. Il y en avait 1 506, "
         "toutes stockées en couleur, dont 10 portant des filigranes et des bandeaux "
         "de texte incrustés — signe que le jeu a été agrégé depuis plusieurs sources.",
         ENCRE, False),
    ], taille=15)

    # ---- 3. Le piège ----
    d = nouvelle(prs)
    y = entete(d, 3, "⚠  Les deux classes ne diffèrent pas d'abord par la tumeur",
               "Elles diffèrent par le protocole d'acquisition. C'est le constat le plus "
               "important du projet.")
    image_centree(d, "apercu_normal_vs_cancer.png", y + Inches(0.12), Inches(3.25))
    bloc(d, MARGE, Inches(6.28), LARGEUR_UTILE, Inches(0.9),
         "« normal » : coupes horizontales, cadrées sur le cerveau.     "
         "« cancer » : trois plans de coupe, champ large descendant jusqu'au cou.\n"
         "Un modèle peut donc apprendre à reconnaître la machine plutôt que la maladie — "
         "et afficher d'excellents scores en le faisant.",
         14, SECONDAIRE, interligne=1.35)

    # ---- 4. Déduplication ----
    d = nouvelle(prs)
    y = entete(d, 4, "47 images fuyaient d'un jeu à l'autre",
               "Sans les retirer, le modèle aurait été évalué sur des images vues à "
               "l'entraînement — et aucun score n'aurait eu de sens.")
    tuiles(d, y + Inches(0.30), [
        ("31", "images étiquetées recopiées\ndans le dossier « sans label »", ORANGE),
        ("16", "de plus, dont 11 par simple\nretournement horizontal", ROUGE),
        ("184", "images retirées au total\naprès déduplication complète", ENCRE),
    ])
    puces(d, y + Inches(2.35), [
        ("L'empreinte MD5 ne suffisait pas : le jeu avait déjà été augmenté par symétrie. "
         "Une image et son miroir sont deux fichiers différents, mais un réseau de "
         "convolution y voit la même chose. La fuite aurait été totale et invisible.",
         ENCRE, False),
        ("Détection par comparaison de vignettes 32 × 32 et de leurs miroirs, puis "
         "assertions automatiques vérifiant qu'aucune empreinte n'apparaît dans deux jeux.",
         SECONDAIRE, False),
    ], taille=15)

    # ---- 5. Méthode ----
    d = nouvelle(prs)
    y = entete(d, 5, "La chaîne de traitement, en cinq étapes",
               "Aucun réseau n'est réentraîné : le CNN sert d'extracteur de features, "
               "conformément à la consigne.")
    etapes = [
        ("1  Préparation", "redimensionnement 224 × 224, normalisation ImageNet"),
        ("2  Extraction", "ResNet50 pré-entraîné, toutes couches gelées → 2 048 mesures par image"),
        ("3  Réduction", "PCA à 18 composantes, nombre fixé par analyse parallèle (60 % de variance)"),
        ("4  Regroupement", "K-Means à 2 groupes, retenu sur sa stabilité (0,989) et ses deux centres"),
        ("5  Étiquetage faible", "1 226 étiquettes attribuées, avec une marge de confiance par image"),
    ]
    yy = y + Inches(0.34)
    for titre_etape, detail in etapes:
        bloc(d, MARGE + Inches(0.16), yy, Inches(3.0), Inches(0.4), titre_etape, 17, BLEU, gras=True)
        bloc(d, MARGE + Inches(3.3), yy, LARGEUR_UTILE - Inches(3.3), Inches(0.5), detail, 16, ENCRE)
        yy += Inches(0.78)
    bloc(d, MARGE, Inches(6.55), LARGEUR_UTILE, Inches(0.6),
         "Cinq méthodes de regroupement ont été comparées (K-Means, DBSCAN, Ward, liaison "
         "moyenne cosinus, et un découpage au hasard comme point zéro).", 14, SECONDAIRE)

    # ---- 6. Choix de l'espace ----
    d = nouvelle(prs)
    y = entete(d, 6, "Un prérequis de la consigne, mesuré puis écarté", "")
    image_centree(d, "choix_espace.png", y - Inches(0.15), Inches(3.5))
    bloc(d, MARGE, Inches(5.55), LARGEUR_UTILE, Inches(1.4),
         "La consigne demandait de standardiser les features. Mesurée sur les 67 images "
         "étiquetées, la standardisation fait tomber la qualité du voisinage sous celle "
         "d'un modèle qui répondrait « cancer » sans regarder.\n"
         "La cause : 44,8 % des coordonnées valent exactement zéro. Les détecteurs presque "
         "toujours éteints ont un écart-type minuscule, et diviser par ce presque-rien fait "
         "exploser leurs rares réveils. J'ai donc retenu la mise à même longueur — décision "
         "prise sur mesure, pas par habitude.", 14, SECONDAIRE, interligne=1.3)

    # ---- 7. Ce que le regroupement sépare ----
    d = nouvelle(prs)
    y = entete(d, 7, "Le regroupement sépare le cadrage, pas la pathologie",
               "Mesuré sur les 1 293 images, en croisant les groupes obtenus avec trois "
               "variables décrivant le protocole d'acquisition.")
    image_centree(d, "clusters_vs_controle.png", y + Inches(0.12), Inches(2.55))
    puces(d, Inches(5.35), [
        ("Le lien du cadrage avec les groupes (0,752) dépasse son lien avec le diagnostic "
         "(0,741). L'orientation de la coupe atteint 0,696 alors qu'elle est muette sur le "
         "diagnostic (0,538) — et monte à 0,736 à diagnostic fixé.", ENCRE, False),
        ("Les 86,6 % d'accord avec le radiologue s'expliquent donc en grande partie par "
         "cette coïncidence entre source et diagnostic, pas par une détection de tumeurs.",
         ROUGE, True),
    ], taille=14, interligne=1.3)

    # ---- 8. Protocole semi-supervisé ----
    d = nouvelle(prs)
    y = entete(d, 8, "Le protocole de comparaison, conçu pour être équitable",
               "Trois modèles, des réglages strictement identiques : seules les images "
               "d'entraînement changent.")
    protocoles = [
        ("Référence supervisée", "67 images sûres du radiologue, rien d'autre", BLEU),
        ("Faible seul", "1 226 étiquettes du regroupement, aucune image experte", ORANGE),
        ("Semi-supervisé", "les 1 226 étiquettes faibles, puis le même modèle poursuit "
         "sur les 67 images sûres", ENCRE),
    ]
    yy = y + Inches(0.34)
    for nom, detail, couleur in protocoles:
        bloc(d, MARGE + Inches(0.16), yy, Inches(3.6), Inches(0.4), nom, 18, couleur, gras=True)
        bloc(d, MARGE + Inches(3.9), yy + Inches(0.03), LARGEUR_UTILE - Inches(3.9),
             Inches(0.6), detail, 16, ENCRE, interligne=1.25)
        yy += Inches(0.92)
    bloc(d, MARGE, Inches(5.60), LARGEUR_UTILE, Inches(1.3),
         "La phase finale sur les 67 images dure le même nombre d'époques dans les deux "
         "protocoles comparés : le seul écart est ce que le modèle a vu avant.\n"
         "Tout est rejoué sur 10 tirages aléatoires, et évalué sur les 29 images gelées "
         "dès le premier jour — jamais vues par aucun modèle, vérification automatique "
         "sur les empreintes de fichiers.", 14, SECONDAIRE, interligne=1.3)

    # ---- 9. Résultats ----
    d = nouvelle(prs)
    y = entete(d, 9, "Aucun gain démontrable sur ce qui compte", "")
    image_centree(d, "resultats_protocoles.png", y - Inches(0.15), Inches(3.6))
    bloc(d, MARGE, Inches(5.65), LARGEUR_UTILE, Inches(1.3),
         "Le F1 progresse de 0,906 à 0,929, mais les deux modèles ne se contredisent que "
         "sur une seule image de test, et l'intervalle de confiance de cet écart touche zéro.\n"
         "Le rappel, lui, ne bouge pas du tout : 2 cancers manqués sur 15 dans tous les cas. "
         "En contexte médical, c'est l'erreur la plus coûteuse — et la masse de 1 226 images "
         "ne l'a pas réduite d'une unité.", 14, SECONDAIRE, interligne=1.3)

    # ---- 10. L'artefact ----
    d = nouvelle(prs)
    y = entete(d, 10, "Le second réseau démasque un artefact", "")
    image_centree(d, "artefact_densenet.png", y - Inches(0.15), Inches(3.4))
    bloc(d, MARGE, Inches(5.45), LARGEUR_UTILE, Inches(1.6),
         "Un modèle entraîné sur les seules étiquettes du regroupement atteignait 0,889 — "
         "presque le score obtenu avec les étiquettes du radiologue. Conclusion tentante : "
         "on pourrait se passer d'expert.\n"
         "Elle ne survit pas au changement de réseau. Ces étiquettes avaient été fabriquées "
         "en regroupant les images dans l'espace du ResNet50 ; les réapprendre avec ce même "
         "réseau revenait à redécouvrir un découpage qu'on avait soi-même tracé. Le "
         "DenseNet201, indépendant, montre ce qu'elles valent réellement.",
         14, SECONDAIRE, interligne=1.3)

    # ---- 11. Passage à l'échelle ----
    d = nouvelle(prs)
    y = entete(d, 11, "Le calcul ne coûte rien. C'est la relecture humaine qui est hors budget.",
               "Débit mesuré sur un banc réel, puis extrapolé à 4 millions d'images.")
    tuiles(d, y + Inches(0.30), [
        ("≈ 1 €", "de location GPU pour\nétiqueter les 4 M d'images", BLEU),
        ("0,02 %", "du budget de 5 000 €\nconsommé par le calcul", BLEU),
        ("444 000 €", "coût d'une relecture humaine\ndes mêmes 4 M d'images", ROUGE),
        ("0,045 s", "de radiologue par image,\nvoilà ce que le budget achète", ORANGE),
    ])
    puces(d, y + Inches(2.40), [
        ("La question n'est donc pas « quel matériel choisir » — elle est de savoir si l'on "
         "peut se passer presque entièrement de lecture humaine. Techniquement oui. "
         "Méthodologiquement, pas encore.", ENCRE, False),
        ("À prévoir aussi : 31 Gio de vecteurs pour 4 M d'images, qui ne tiennent pas en "
         "mémoire — le regroupement devra être incrémental.", SECONDAIRE, False),
    ], taille=14, interligne=1.3)

    # ---- 12. Recommandation ----
    d = nouvelle(prs)
    y = entete(d, 12, "Ma recommandation : ne pas lancer les 4 millions maintenant",
               "Non pour une raison budgétaire, mais parce qu'on ignore ce que le modèle "
               "reconnaît réellement.")
    conditions = [
        "Valider sur des images d'une autre provenance — préalable absolu, sans quoi aucun "
        "score n'est interprétable.",
        "Équilibrer les protocoles d'acquisition entre les classes, ou à défaut mesurer "
        "explicitement ce sur quoi le modèle s'appuie pour décider.",
        "Réserver une part du budget à un contrôle humain par échantillonnage, dimensionné "
        "sur les 0,045 seconde par image disponibles.",
        "Router les cas incertains vers un radiologue, en s'appuyant sur la marge déjà "
        "calculée pour chaque image.",
        "Ne jamais présenter le rappel seul : répondre « cancer » partout donne un rappel "
        "parfait pour un F1 de 0,682.",
    ]
    yy = y + Inches(0.30)
    for i, condition in enumerate(conditions, 1):
        bloc(d, MARGE + Inches(0.16), yy, Inches(0.45), Inches(0.4), f"{i}", 19, BLEU, gras=True)
        bloc(d, MARGE + Inches(0.75), yy, LARGEUR_UTILE - Inches(0.9), Inches(0.7),
             condition, 15, ENCRE, interligne=1.3)
        yy += Inches(0.80)
    bloc(d, MARGE, Inches(6.55), LARGEUR_UTILE, Inches(0.6),
         "Investir 5 000 € pour étiqueter 4 millions d'images avec un modèle qui trie "
         "peut-être des machines d'imagerie produirait 4 millions d'étiquettes fausses.",
         15, ROUGE, gras=True)

    # ---- 13. La suite ----
    d = nouvelle(prs)
    y = entete(d, 13, "Ce que je ferais avec la suite du budget",
               "Le facteur limitant n'est pas l'algorithme. Il est dans les données.")
    puces(d, y + Inches(0.30), [
        ("D'abord : faire annoter quelques centaines d'images de plus", BLEU, True),
        ("Ce travail repose sur 67 images d'entraînement et 29 images de test. C'est ce qui "
         "explique qu'aucun écart mesuré ici ne soit concluant — une seule image de test "
         "déplace un score de trois points et demi. Aucune comparaison de méthodes ne pourra "
         "être tranchée tant que ce chiffre ne monte pas.", ENCRE, False),
        ("Surtout : en couvrant plusieurs protocoles d'acquisition", BLEU, True),
        ("C'est la seule façon de casser la coïncidence entre la source de l'image et le "
         "diagnostic, et donc de savoir enfin si le modèle détecte des tumeurs.", ENCRE, False),
        ("Ensuite seulement, reprendre le semi-supervisé", BLEU, True),
        ("Il conserve un intérêt réel mais modeste : il empêche le modèle de surapprendre un "
         "échantillon minuscule. C'est un bénéfice de régularisation, pas de connaissance.",
         ENCRE, False),
    ], taille=14, interligne=1.3)

    return prs


if __name__ == "__main__":
    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    presentation_finale = construire()
    presentation_finale.save(SORTIE)
    print(f"{len(presentation_finale.slides.__iter__.__self__._sldIdLst)} diapositives → {SORTIE}")
