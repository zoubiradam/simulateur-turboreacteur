import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from atmosphere import atmosphere, vitesse_du_son


class TestAtmosphere(unittest.TestCase):
    def test_niveau_de_la_mer(self):
        t, p = atmosphere(0)
        self.assertAlmostEqual(t, 288.15)
        self.assertAlmostEqual(p, 101325)
        self.assertAlmostEqual(vitesse_du_son(t), 340.3, delta=0.1)

    def test_tropopause(self):
        # Valeurs de la table ISA à 11 km : 216,65 K et 22 632 Pa
        t, p = atmosphere(11000)
        self.assertAlmostEqual(t, 216.65)
        self.assertAlmostEqual(p, 22632, delta=20)

    def test_stratosphere(self):
        # Table ISA à 15 km : 216,65 K et environ 12 045 Pa
        t, p = atmosphere(15000)
        self.assertAlmostEqual(t, 216.65)
        self.assertAlmostEqual(p, 12045, delta=30)

    def test_altitude_invalide(self):
        for z in (-1, 25000):
            with self.assertRaises(ValueError):
                atmosphere(z)


if __name__ == "__main__":
    unittest.main()
