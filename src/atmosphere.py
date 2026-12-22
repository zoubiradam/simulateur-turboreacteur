"""Modèle d'atmosphère standard internationale (ISA), de 0 à 20 000 m."""

import math

G = 9.80665        # accélération de la pesanteur (m/s²)
R_AIR = 287.05     # constante massique de l'air (J/kg/K)
GAMMA_AIR = 1.4    # rapport des chaleurs massiques de l'air

T_SOL = 288.15     # température au niveau de la mer (K)
P_SOL = 101325.0   # pression au niveau de la mer (Pa)
GRADIENT = 0.0065  # baisse de température par mètre (K/m)
Z_TROPOPAUSE = 11000.0
Z_MAX = 20000.0


def atmosphere(altitude):
    """Renvoie (température en K, pression en Pa) à l'altitude donnée en mètres."""
    if not 0 <= altitude <= Z_MAX:
        raise ValueError("L'altitude doit être comprise entre 0 et 20 000 m.")

    # Troposphère : la température baisse de 6,5 K par kilomètre
    z = min(altitude, Z_TROPOPAUSE)
    temperature = T_SOL - GRADIENT * z
    pression = P_SOL * (temperature / T_SOL) ** (G / (R_AIR * GRADIENT))

    # Au-dessus de 11 km : température constante, pression exponentielle
    if altitude > Z_TROPOPAUSE:
        pression *= math.exp(-G * (altitude - Z_TROPOPAUSE) / (R_AIR * temperature))

    return temperature, pression


def vitesse_du_son(temperature):
    """Vitesse du son dans l'air (m/s) à la température donnée (K)."""
    return math.sqrt(GAMMA_AIR * R_AIR * temperature)
