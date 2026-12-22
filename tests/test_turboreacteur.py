import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from turboreacteur import Moteur, calculer


def moteur_ideal(**options):
    """Moteur sans pertes, avec de l'air partout et une masse de carburant négligeable."""
    return Moteur(
        rendement_compresseur=1, rendement_turbine=1, rendement_combustion=1,
        rendement_mecanique=1, rendement_tuyere=1, pression_entree=1, pression_chambre=1,
        cp_gaz=1005, gamma_gaz=1.4, pci=1e13, **options,
    )


class TestTurboreacteur(unittest.TestCase):
    def test_rendement_du_cycle_ideal(self):
        # Sans pertes, on doit retrouver la formule du cycle de Brayton :
        # rendement = 1 - T0/T3
        for taux in (5, 12, 30):
            r = calculer(moteur_ideal(taux_compression=taux), 10000, 0.8)
            attendu = 1 - r.temperatures["0"] / r.temperatures["3"]
            self.assertAlmostEqual(r.rendement_thermique, attendu, places=3)

    def test_equilibre_turbine_compresseur(self):
        m = Moteur()
        r = calculer(m, 10000, 0.8)
        t = r.temperatures
        compresseur = m.cp_air * (t["3"] - t["2"])
        turbine = m.rendement_mecanique * (1 + r.dosage) * m.cp_gaz * (t["4"] - t["5"])
        self.assertAlmostEqual(compresseur, turbine, places=3)

    def test_poussee_proportionnelle_au_debit(self):
        a = calculer(Moteur(debit_air=10), 0, 0)
        b = calculer(Moteur(debit_air=20), 0, 0)
        self.assertAlmostEqual(b.poussee, 2 * a.poussee)

    def test_les_pertes_reduisent_le_rendement(self):
        reel = calculer(Moteur(), 10000, 0.8)
        ideal = calculer(moteur_ideal(), 10000, 0.8)
        self.assertLess(reel.rendement_thermique, ideal.rendement_thermique)

    def test_au_sol_a_l_arret(self):
        r = calculer(Moteur(), 0, 0)
        self.assertEqual(r.rendement_propulsif, 0)
        self.assertGreater(r.poussee, 0)

    def test_valeurs_impossibles(self):
        cas = [
            (Moteur(), 0, 3),
            (Moteur(taux_compression=1), 0, 0),
            (Moteur(debit_air=0), 0, 0),
            (Moteur(t_entree_turbine=500), 0, 0),
        ]
        for moteur, altitude, mach in cas:
            with self.assertRaises(ValueError):
                calculer(moteur, altitude, mach)


if __name__ == "__main__":
    unittest.main()
