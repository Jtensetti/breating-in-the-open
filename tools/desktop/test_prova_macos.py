"""Ett gammalt bygge utan handelsresan får inte råka bli godkänt."""
import unittest

from prova_macos import godkant


class Provlogg(unittest.TestCase):
    logg = "  ok  såld vara borta även efter ny omstart\nRESEPROV KLART: 27 av 27 krav\n"

    def test_slutvillkor_och_alla_krav(self):
        self.assertTrue(godkant("leth", self.logg))
        self.assertFalse(godkant("leth", self.logg.splitlines()[1]))
        self.assertFalse(godkant("leth", self.logg.replace("27 av 27", "26 av 27")))
        self.assertFalse(godkant("leth", self.logg.replace("27 av 27", "26 av 26")))

    def test_fel_i_motorn_eller_dubbelt_resultat(self):
        for extra in ("ERROR: fel", "SCRIPT ERROR: fel", "  FEL  meny", self.logg):
            self.assertFalse(godkant("leth", self.logg + extra))

    def test_verktyg_kraver_aven_brand(self):
        ljud = "  ok  en glöd mindre efter kastet\n"
        brand = "  ok  gräsbrand ger uppvind på samma plats (0.0 till 7.6)\n"
        klart = "LEKPROV KLART: 7 av 7 krav\n"
        self.assertTrue(godkant("lek", ljud + brand + klart))
        self.assertFalse(godkant("lek", ljud + klart))
        self.assertFalse(godkant("lek", brand + "LEKPROV KLART: 6 av 6 krav\n"))

    def test_annat_prov(self):
        self.assertFalse(godkant("sal", self.logg))
        self.assertFalse(godkant("klient", self.logg))


if __name__ == "__main__":
    unittest.main()
