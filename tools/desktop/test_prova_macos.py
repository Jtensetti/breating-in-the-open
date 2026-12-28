"""Ett gammalt bygge utan handelsresan får inte råka bli godkänt."""
import os
from pathlib import Path
import sys
import tempfile
import unittest

from prova_macos import godkant, hel_resa, langkorning, RESMAL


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

    def test_lang_resa_kraver_alla_pelare_och_slutet(self):
        rader = [f"[{i:4} s] {mal}" for i, mal in enumerate(RESMAL)]
        rader[-1] += " Suckar 0, hjärtan 4."
        logg = "\n".join([*rader, "GENOMSPELNING KLAR", ""])
        self.assertTrue(hel_resa(logg))
        for rad in rader:
            self.assertFalse(hel_resa(logg.replace(rad, "")))
        self.assertFalse(hel_resa(logg + logg))
        self.assertFalse(hel_resa(logg + "SCRIPT ERROR: fel"))
        self.assertFalse(hel_resa("GENOMSPELNING KLAR\n" + "\n".join(rader)))

    @unittest.skipUnless(os.name == "posix", "Mac-provet använder flock")
    def test_startfel_och_ateranvandning_av_laset(self):
        import fcntl
        with tempfile.TemporaryDirectory() as hem:
            rot = Path(hem)
            katalog = rot / "prov" / "genomspelning"
            katalog.mkdir(parents=True)
            cmd = [sys.executable, "-c", "import time; print('start', flush=True); time.sleep(0.35); print('slut')"]
            with (rot / "veyr-genomspelning.lock").open("a") as fil:
                fcntl.flock(fil, fcntl.LOCK_EX)
                with self.assertRaisesRegex(ValueError, "annan genomspelning"):
                    langkorning(cmd, katalog, os.environ, 0.1, 5)
            with self.assertRaisesRegex(ValueError, "ingen egen värld"):
                langkorning(cmd, katalog, os.environ, 0.1, 5)
            (katalog / "min.varld").touch()
            svar = langkorning(cmd, katalog, os.environ, 0.1, 5)
            self.assertEqual(svar.returncode, 0)
            self.assertEqual(svar.stdout.splitlines(), ["start", "slut"])

    def test_norr_kraver_landning(self):
        klart = "NORR KLART: 3 av 3 krav\n"
        andra = "  ok  glidflykt till (91.0, 355.0, 158.0)\n"
        self.assertTrue(godkant("norr", andra + klart))
        self.assertFalse(godkant("norr", klart))
        self.assertFalse(godkant("norr", andra + "NORR KLART: 2 av 3 krav\n"))

    def test_annat_prov(self):
        self.assertFalse(godkant("sal", self.logg))
        self.assertFalse(godkant("klient", self.logg))


if __name__ == "__main__":
    unittest.main()
