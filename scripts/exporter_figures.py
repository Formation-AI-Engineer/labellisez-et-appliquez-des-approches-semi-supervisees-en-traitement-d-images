"""Produit toutes les figures du support dans `assets/`.

Deux sources : les figures déjà tracées dans les notebooks, extraites telles quelles,
et trois graphiques créés pour le support à partir des chiffres qu'ils ont produits.

    uv run python scripts/exporter_figures.py
"""

import base64
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter

RACINE = Path(__file__).resolve().parent.parent
ASSETS = RACINE / "assets"

# Palette accordée au template des soutenances précédentes (marine / ambre).
# Le marine du template (#0F2F52) est trop sombre pour une série — il échoue la bande
# de clarté et lit comme du gris ; #1F5C99 le remplace et passe tous les contrôles.
# Ambre est sous 3:1 de contraste : la règle de relief impose les étiquettes chiffrées
# portées par chaque barre.
BLEU, ORANGE = "#1f5c99", "#f59e0b"
ENCRE, SECONDAIRE, MUET = "#1f2937", "#4b5563", "#9ca3af"
GRILLE, SURFACE = "#e5e7eb", "#ffffff"

# (cellule, sortie) -> nom de fichier. Les indices suivent les notebooks exécutés.
EXTRAITS = {
    "notebooks/1_exploration_features_clustering.ipynb": {
        (34, 0): "apercu_normal_vs_cancer.png",
        (37, 1): "variables_controle.png",
        (86, 0): "tsne_perplexites.png",
        (105, 3): "clusters_vs_controle.png",
        (106, 0): "planche_groupes_typiques.png",
    },
    "notebooks/2_approche_semi_supervisee.ipynb": {
        (14, 0): "matrices_confusion.png",
        (14, 1): "courbes_apprentissage.png",
    },
}

# Calibri (police du template) n'est pas installée ; Liberation Sans est la plus
# proche disponible et s'accorde mieux que la DejaVu par défaut.
plt.rcParams.update({
    "font.family": "Liberation Sans",
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "font.size": 12,
    "text.color": ENCRE, "axes.labelcolor": SECONDAIRE, "xtick.color": MUET,
    "ytick.color": SECONDAIRE, "axes.edgecolor": GRILLE, "savefig.facecolor": SURFACE,
})

decimal = lambda v, _=None: f"{v:.1f}".replace(".", ",")
nombre = lambda v: f"{v:.3f}".replace(".", ",")


def extraire_des_notebooks() -> None:
    for chemin, mapping in EXTRAITS.items():
        cellules = json.loads((RACINE / chemin).read_text())["cells"]
        for (i, j), nom in mapping.items():
            image = cellules[i]["outputs"][j]["data"]["image/png"]
            (ASSETS / nom).write_bytes(base64.b64decode(image))
            print(f"  extrait  {nom}")


def cadre(figsize, titre, sous_titre, haut=0.66):
    fig, ax = plt.subplots(figsize=figsize)
    fig.subplots_adjust(top=haut, left=0.26, right=0.96, bottom=0.20)
    fig.text(0.02, 0.96, titre, color=ENCRE, fontsize=15, weight="bold", va="top")
    fig.text(0.02, 0.875, sous_titre, color=SECONDAIRE, fontsize=10.5, va="top")
    for bord in ("top", "right", "left"):
        ax.spines[bord].set_visible(False)
    ax.tick_params(length=0)
    ax.xaxis.grid(True, color=GRILLE, lw=1)
    ax.yaxis.grid(False)
    ax.set_axisbelow(True)
    ax.xaxis.set_major_formatter(FuncFormatter(decimal))
    return fig, ax


def graphe_apparie(nom, titre, sous_titre, libelles, recall, f1, hauteur) -> None:
    """Recall et F1 côte à côte : deux séries, légende hors de la zone tracée
    puisque les valeurs occupent la droite des barres."""
    fig, ax = cadre((9.5, hauteur), titre, sous_titre)
    y = np.arange(len(libelles))[::-1]
    epaisseur = 0.32
    ax.barh(y + epaisseur / 2 + 0.012, recall, height=epaisseur, color=BLEU,
            label="Recall cancer", zorder=3)
    ax.barh(y - epaisseur / 2 - 0.012, f1, height=epaisseur, color=ORANGE,
            label="F1 cancer", zorder=3)
    for yi, r, f in zip(y, recall, f1):
        ax.text(r + 0.014, yi + epaisseur / 2 + 0.012, nombre(r), va="center",
                color=ENCRE, fontsize=10.5)
        ax.text(f + 0.014, yi - epaisseur / 2 - 0.012, nombre(f), va="center",
                color=ENCRE, fontsize=10.5)
    ax.set(yticks=y, xlim=(0, 1.08), xlabel="score sur les 29 images de test gelées")
    ax.set_yticklabels(libelles, fontsize=11)
    ax.legend(frameon=False, fontsize=10.5, ncol=2, loc="lower left",
              bbox_to_anchor=(0.0, 1.02), labelcolor=SECONDAIRE, handlelength=1.4)
    fig.savefig(ASSETS / f"{nom}.png", dpi=200)
    plt.close(fig)
    print(f"  créé     {nom}.png")


def graphe_choix_espace() -> None:
    fig, ax = cadre(
        (9.5, 4.0),
        "La standardisation, réflexe le plus courant, est ici le pire choix",
        "La consigne la donnait en prérequis. Mesurée, elle tombe sous le classifieur "
        "qui répond toujours « cancer ».",
        haut=0.70,
    )
    espaces = ["Vecteurs à même\nlongueur  (retenu)", "Descripteurs\nbruts",
               "Colonnes\nstandardisées"]
    scores = [0.883, 0.841, 0.636]
    y = np.arange(len(espaces))[::-1]
    ax.barh(y, scores, height=0.5, color=BLEU, zorder=3)
    for yi, s in zip(y, scores):
        ax.text(s + 0.014, yi, nombre(s), va="center", color=ENCRE, fontsize=12, weight="bold")
    ax.axvline(0.686, color=MUET, ls="--", lw=1.5, zorder=4)
    ax.text(0.70, 2.52, "classifieur constant : 0,686", color=SECONDAIRE,
            fontsize=9.5, va="bottom")
    ax.set(yticks=y, xlim=(0, 1.08), ylim=(-0.55, 2.85),
           xlabel="F1 de la sonde des 5 plus proches voisines (distance euclidienne)")
    ax.set_yticklabels(espaces, fontsize=11)
    fig.savefig(ASSETS / "choix_espace.png", dpi=200)
    plt.close(fig)
    print("  créé     choix_espace.png")


if __name__ == "__main__":
    ASSETS.mkdir(exist_ok=True)
    extraire_des_notebooks()
    graphe_choix_espace()
    graphe_apparie(
        "resultats_protocoles",
        "Le recall ne bouge pas : 2 cancers manqués sur 15 partout",
        "Le gain de F1 vaut une seule image de test. Son intervalle de confiance "
        "[0,000 ; +0,115] touche zéro.",
        ["Supervisé\n67 images sûres", "Faible seul\n0 image experte",
         "Semi-supervisé\nfaible puis fort"],
        [0.867, 0.800, 0.867], [0.906, 0.889, 0.929], 4.4,
    )
    graphe_apparie(
        "artefact_densenet",
        "Changer de réseau fait s'effondrer le résultat le plus séduisant",
        "Modèle entraîné sur les seules étiquettes du regroupement. Plus d'un cancer "
        "sur trois passe à travers.",
        ["ResNet50\ncelui qui a produit\nles étiquettes", "DenseNet201\nréseau indépendant"],
        [0.800, 0.620], [0.889, 0.765], 4.0,
    )
