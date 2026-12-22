import csv
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from etude import enregistrer_csv, etudier_taux, meilleur_taux
from turboreacteur import Moteur


class TestEtude(unittest.TestCase):
    def setUp(self):
        self.points = etudier_taux(Moteur(), 10000, 0.8)

    def test_optimum_different_pour_poussee_et_consommation(self):
        poussee_max = meilleur_taux(self.points, lambda r: r.poussee)
        conso_min = meilleur_taux(self.points, lambda r: -r.conso_specifique)
        self.assertLess(poussee_max, conso_min)

    def test_cas_impossibles_ignores(self):
        points = etudier_taux(Moteur(t_entree_turbine=800), 0, 0, [2, 60])
        self.assertEqual([t for t, _ in points], [2])

    def test_csv(self):
        with tempfile.TemporaryDirectory() as dossier:
            chemin = os.path.join(dossier, "etude.csv")
            enregistrer_csv(self.points, chemin)
            with open(chemin, encoding="utf-8-sig") as fichier:
                lignes = list(csv.reader(fichier, delimiter=";"))
        self.assertEqual(len(lignes), len(self.points) + 1)


if __name__ == "__main__":
    unittest.main()
