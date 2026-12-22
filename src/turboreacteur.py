"""Calcul du cycle d'un turboréacteur simple flux.

Numérotation des sections :
    0 air extérieur | 2 entrée compresseur | 3 sortie compresseur
    4 entrée turbine | 5 sortie turbine | 8 sortie tuyère

Les températures (T) et pressions (p) des sections 2 à 5 sont des grandeurs
totales, c'est-à-dire celles du gaz ramené à l'arrêt.
"""

import math
from dataclasses import dataclass

from atmosphere import GAMMA_AIR, atmosphere, vitesse_du_son


@dataclass
class Moteur:
    """Caractéristiques du moteur (valeurs par défaut : petit réacteur fictif)."""

    taux_compression: float = 12.0     # p3 / p2
    t_entree_turbine: float = 1400.0   # T4 (K)
    debit_air: float = 20.0            # kg/s

    # Pertes de chaque composant
    rendement_compresseur: float = 0.87
    rendement_turbine: float = 0.90
    rendement_combustion: float = 0.99
    rendement_mecanique: float = 0.99
    rendement_tuyere: float = 0.98
    pression_entree: float = 0.98      # part de pression conservée dans l'entrée d'air
    pression_chambre: float = 0.96     # part de pression conservée dans la chambre

    # Propriétés des gaz
    cp_air: float = 1005.0             # J/kg/K
    cp_gaz: float = 1148.0             # J/kg/K, gaz brûlés
    gamma_gaz: float = 1.333
    pci: float = 43.0e6                # énergie du kérosène (J/kg)


@dataclass
class Resultat:
    """Performances calculées."""

    temperatures: dict      # section -> K
    pressions: dict         # section -> Pa
    vitesse_vol: float      # m/s
    vitesse_ejection: float  # m/s
    dosage: float           # kg de carburant par kg d'air
    poussee: float          # N
    debit_carburant: float  # kg/s
    conso_specifique: float  # kg/s/N
    rendement_thermique: float
    rendement_propulsif: float

    @property
    def rendement_global(self):
        return self.rendement_thermique * self.rendement_propulsif


def calculer(moteur, altitude, mach):
    """Calcule les performances du moteur à une altitude (m) et un Mach donnés."""
    if not 0 <= mach <= 2:
        raise ValueError("Le nombre de Mach doit être compris entre 0 et 2.")
    if moteur.taux_compression <= 1:
        raise ValueError("Le taux de compression doit être supérieur à 1.")
    if moteur.debit_air <= 0:
        raise ValueError("Le débit d'air doit être positif.")

    exp_air = (GAMMA_AIR - 1) / GAMMA_AIR
    exp_gaz = (moteur.gamma_gaz - 1) / moteur.gamma_gaz

    # 0 -> 2 : l'air est ralenti dans l'entrée d'air, il s'échauffe et se comprime
    t0, p0 = atmosphere(altitude)
    v0 = mach * vitesse_du_son(t0)
    rapport_arret = 1 + (GAMMA_AIR - 1) / 2 * mach**2
    t2 = t0 * rapport_arret
    p2 = p0 * rapport_arret ** (1 / exp_air) * moteur.pression_entree

    # 2 -> 3 : compresseur
    p3 = p2 * moteur.taux_compression
    t3 = t2 * (1 + (moteur.taux_compression**exp_air - 1) / moteur.rendement_compresseur)

    # 3 -> 4 : chambre de combustion (bilan d'énergie -> carburant nécessaire)
    t4 = moteur.t_entree_turbine
    p4 = p3 * moteur.pression_chambre
    chaleur = moteur.cp_gaz * t4 - moteur.cp_air * t3
    if chaleur <= 0:
        raise ValueError("Température d'entrée turbine trop basse pour ce taux de compression.")
    f = chaleur / (moteur.rendement_combustion * moteur.pci - moteur.cp_gaz * t4)

    # 4 -> 5 : la turbine fournit exactement le travail demandé par le compresseur
    travail = moteur.cp_air * (t3 - t2)
    t5 = t4 - travail / (moteur.rendement_mecanique * (1 + f) * moteur.cp_gaz)
    base = 1 - (1 - t5 / t4) / moteur.rendement_turbine
    p5 = p4 * base ** (1 / exp_gaz) if base > 0 else 0
    if p5 <= p0:
        raise ValueError("La turbine ne laisse pas assez de pression pour créer un jet.")

    # 5 -> 8 : tuyère adaptée, les gaz se détendent jusqu'à la pression extérieure
    t8 = t5 * (1 - moteur.rendement_tuyere * (1 - (p0 / p5) ** exp_gaz))
    v8 = math.sqrt(2 * moteur.cp_gaz * (t5 - t8))

    # Performances
    poussee = moteur.debit_air * ((1 + f) * v8 - v0)
    if poussee <= 0:
        raise ValueError("Le moteur ne produit pas de poussée dans ces conditions.")
    debit_carburant = f * moteur.debit_air
    puissance_jet = moteur.debit_air * ((1 + f) * v8**2 - v0**2) / 2

    return Resultat(
        temperatures={"0": t0, "2": t2, "3": t3, "4": t4, "5": t5, "8": t8},
        pressions={"0": p0, "2": p2, "3": p3, "4": p4, "5": p5, "8": p0},
        vitesse_vol=v0,
        vitesse_ejection=v8,
        dosage=f,
        poussee=poussee,
        debit_carburant=debit_carburant,
        conso_specifique=debit_carburant / poussee,
        rendement_thermique=puissance_jet / (debit_carburant * moteur.pci),
        rendement_propulsif=poussee * v0 / puissance_jet,
    )
