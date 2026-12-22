"""Étude de l'influence du taux de compression sur les performances."""

import csv
import os
from dataclasses import replace

from turboreacteur import calculer

DOSSIER_RESULTATS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "resultats")
TAUX_PAR_DEFAUT = list(range(2, 41))


def etudier_taux(moteur, altitude, mach, taux=TAUX_PAR_DEFAUT):
    """Renvoie la liste [(taux de compression, Resultat)], sans les cas impossibles."""
    points = []
    for valeur in taux:
        try:
            points.append((valeur, calculer(replace(moteur, taux_compression=valeur), altitude, mach)))
        except ValueError:
            continue
    return points


def meilleur_taux(points, critere):
    """Taux qui donne la plus grande valeur du critère (fonction d'un Resultat)."""
    return max(points, key=lambda point: critere(point[1]))[0]


def enregistrer_csv(points, chemin):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, "w", newline="", encoding="utf-8-sig") as fichier:
        ecrivain = csv.writer(fichier, delimiter=";")
        ecrivain.writerow(["taux_compression", "poussee_kN", "conso_g_s_kN",
                           "rendement_thermique", "rendement_propulsif", "rendement_global"])
        for taux, r in points:
            valeurs = [r.poussee / 1000, r.conso_specifique * 1e6, r.rendement_thermique,
                       r.rendement_propulsif, r.rendement_global]
            ecrivain.writerow([taux] + [f"{v:.4f}".replace(".", ",") for v in valeurs])


def tracer(courbes, chemin):
    """Trace poussée et consommation. courbes = {légende: points}.

    Renvoie False si matplotlib n'est pas installé : le reste du programme fonctionne sans.
    """
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return False

    figure, (gauche, droite) = plt.subplots(1, 2, figsize=(10, 4))
    for (legende, points), couleur in zip(courbes.items(), ("#1f5fa8", "#d9822b", "#3a8f5c")):
        taux = [t for t, _ in points]
        gauche.plot(taux, [r.poussee / 1000 for _, r in points], color=couleur, label=legende)
        droite.plot(taux, [r.conso_specifique * 1e6 for _, r in points], color=couleur, label=legende)
    gauche.set_title("Poussée (kN)")
    droite.set_title("Consommation spécifique (g/s par kN)")
    for axe in (gauche, droite):
        axe.set_xlabel("Taux de compression")
        axe.grid(alpha=0.3)
        axe.spines[["top", "right"]].set_visible(False)
    droite.legend(title="Entrée turbine", frameon=False, loc="upper right")
    figure.tight_layout()
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    figure.savefig(chemin, dpi=200)
    plt.close(figure)
    return True
