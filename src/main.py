"""Menu du simulateur. À lancer avec : python src/main.py"""

import os

from etude import DOSSIER_RESULTATS, enregistrer_csv, etudier_taux, meilleur_taux, tracer
from turboreacteur import Moteur, calculer

NOMS_SECTIONS = {
    "0": "Air extérieur",
    "2": "Entrée compresseur",
    "3": "Sortie compresseur",
    "4": "Entrée turbine",
    "5": "Sortie turbine",
    "8": "Sortie tuyère",
}


def lire_nombre(question, defaut, mini, maxi):
    """Demande un nombre et recommence tant que la saisie n'est pas valide.

    Entrée vide = valeur par défaut. La virgule est acceptée comme séparateur décimal.
    """
    while True:
        texte = input(f"{question} [{defaut:g}] : ").strip().replace(",", ".")
        if texte == "":
            return defaut
        try:
            valeur = float(texte)
        except ValueError:
            print("  -> Merci d'entrer un nombre.")
            continue
        if mini <= valeur <= maxi:
            return valeur
        print(f"  -> La valeur doit être comprise entre {mini:g} et {maxi:g}.")


def saisir_vol():
    altitude = lire_nombre("Altitude (m)", 10000, 0, 20000)
    mach = lire_nombre("Nombre de Mach", 0.8, 0, 2)
    return altitude, mach


def afficher(resultat):
    print("\n  Section                  T (K)     p (kPa)")
    print("  " + "-" * 42)
    for section, nom in NOMS_SECTIONS.items():
        t = resultat.temperatures[section]
        p = resultat.pressions[section] / 1000
        print(f"  {section} {nom:<20} {t:8.1f}  {p:10.1f}")
    print()
    print(f"  Poussée                  {resultat.poussee / 1000:8.2f} kN")
    print(f"  Vitesse de vol           {resultat.vitesse_vol:8.1f} m/s")
    print(f"  Vitesse d'éjection       {resultat.vitesse_ejection:8.1f} m/s")
    print(f"  Débit de carburant       {resultat.debit_carburant:8.3f} kg/s")
    print(f"  Consommation spécifique  {resultat.conso_specifique * 1e6:8.1f} g/s par kN")
    print(f"  Rendement thermique      {resultat.rendement_thermique:8.1%}")
    print(f"  Rendement propulsif      {resultat.rendement_propulsif:8.1%}")
    print(f"  Rendement global         {resultat.rendement_global:8.1%}")


def calcul_simple():
    print("\n--- Performances du moteur (Entrée = valeur proposée) ---")
    altitude, mach = saisir_vol()
    moteur = Moteur(
        taux_compression=lire_nombre("Taux de compression", 12, 1.1, 60),
        t_entree_turbine=lire_nombre("Température entrée turbine (K)", 1400, 800, 2200),
        debit_air=lire_nombre("Débit d'air (kg/s)", 20, 0.1, 2000),
    )
    try:
        afficher(calculer(moteur, altitude, mach))
    except ValueError as erreur:
        print(f"\n  Calcul impossible : {erreur}")


def etude_taux():
    print("\n--- Influence du taux de compression (de 2 à 40) ---")
    altitude, mach = saisir_vol()
    courbes = {}
    for t4 in (1200, 1400, 1600):
        points = etudier_taux(Moteur(t_entree_turbine=t4), altitude, mach)
        if not points:
            continue
        courbes[f"{t4} K"] = points
        poussee = meilleur_taux(points, lambda r: r.poussee)
        conso = meilleur_taux(points, lambda r: -r.conso_specifique)
        if conso == points[-1][0]:
            texte_conso = f"la consommation baisse encore à {conso} (limite de l'étude)"
        else:
            texte_conso = f"consommation minimale à {conso}"
        print(f"  T4 = {t4} K : poussée maximale à {poussee}, {texte_conso}")
        enregistrer_csv(points, os.path.join(DOSSIER_RESULTATS, f"etude_{t4}K.csv"))
    print("  Tableaux enregistrés dans le dossier resultats/")
    if tracer(courbes, os.path.join(DOSSIER_RESULTATS, "etude_taux.png")):
        print("  Graphique enregistré : resultats/etude_taux.png")
    else:
        print("  Graphique non tracé : installer matplotlib (pip install matplotlib).")


def main():
    actions = {"1": calcul_simple, "2": etude_taux}
    while True:
        print("\n=== SIMULATEUR DE TURBORÉACTEUR ===")
        print("1. Calculer les performances du moteur")
        print("2. Étudier l'influence du taux de compression")
        print("0. Quitter")
        choix = input("Votre choix : ").strip()
        if choix == "0":
            print("Au revoir !")
            return
        if choix in actions:
            actions[choix]()
        else:
            print("Choix inconnu.")


if __name__ == "__main__":
    main()
