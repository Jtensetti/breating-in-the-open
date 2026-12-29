"""Check that each packaged journey actually reaches its required outcomes."""
import os
import re
from pathlib import Path
from types import SimpleNamespace
import sys
import tempfile
import unittest

from prova_macos import CASES, EXPEDITIONS, PROV, RESMAL, WOOL, godkant, hel_resa, langkorning, routes


class Provlogg(unittest.TestCase):
    logg = "  ok  sold item still absent after another restart\nJOURNEY DONE: 27 of 27 checks\n"

    def test_combined_run_and_individual_rechecks(self):
        def selected(**options):
            args = dict(all=False, expeditions=False, bara_genomspelning=False, route=None)
            return routes(SimpleNamespace(**{**args, **options}))

        self.assertEqual(selected(), list(PROV))
        self.assertEqual(selected(expeditions=True), list(EXPEDITIONS))
        self.assertEqual(selected(bara_genomspelning=True), ["genomspelning"])
        self.assertCountEqual(selected(all=True), [*CASES, "genomspelning"])
        for name in selected(all=True):
            self.assertEqual(selected(route=name), [name])

    def test_crew_requires_each_witness_and_arrival_without_a_job(self):
        lines = ["unpledged arrival at Old Kettle", "Iona Cole · casting_rim", "Iona Cole leaves the choice open",
                 "Bea Law · casting_haul", "Bea Law leaves the choice open", "Ren Shale · casting_strip",
                 "Ren Shale leaves the choice open", "Joss Vane · casting_sail", "Joss Vane leaves the choice open",
                 "arrived on foot at The Bellfoundry", "all four visits and the yard on foot"]
        report = "".join(f"  ok  {line}\n" for line in lines) + "CREW DONE: 11 of 11 checks\n"
        self.assertTrue(godkant("crew", report))
        for line in lines:
            self.assertFalse(godkant("crew", report.replace(line, "something else")))
        self.assertFalse(godkant("crew", report.replace("11", "12")))
        self.assertFalse(godkant("crew", "lost connection\n" + report))

    def test_wool_requires_a_fresh_read_and_a_real_return(self):
        def report(lines):
            return "".join(f"  ok  {line}\n" for line in lines) + "WOOL DONE: 7 of 7 checks\n"

        self.assertTrue(godkant("wool", report(WOOL)))
        self.assertFalse(godkant("wool", report(WOOL[:-1])))
        self.assertFalse(godkant("wool", report(WOOL[::-1])))
        self.assertFalse(godkant("wool", "lost connection\n" + report(WOOL)))

    def test_pace_needs_real_measurements_and_recovery(self):
        labels = ["unpledged arrival at Old Kettle", "walk steady speed",
                  "jog steady speed", "sprint steady speed",
                  "sprint exhausts a fresh traveller", "held sprint slows to a jog",
                  "rest restores stamina gradually", "fully recovered on the road"]
        report = ("[  10 s] PACE walk 5.00 km/h over 8.33 m in 6.00 game s\n"
                  "[  13 s] PACE jog 9.00 km/h over 15.00 m in 6.00 game s\n"
                  "[  15 s] PACE sprint 24.00 km/h over 16.67 m in 2.50 game s\n")
        log = report + "".join(f"  ok  {n}\n" for n in labels) + "PACE DONE: 8 of 8 checks\n"
        self.assertTrue(godkant("pace", log))
        for line in log.splitlines():
            self.assertFalse(godkant("pace", log.replace(line, "")))
        for original, wrong in [("8.33 m", "6.00 m"), ("9.00 km/h", "11.00 km/h"),
                                ("2.50 game s", "0.00 game s"), ("PACE jog", "PACE sprint")]:
            self.assertFalse(godkant("pace", log.replace(original, wrong)))

    def test_coastal_clock_excludes_reload_and_requires_every_leg(self):
        restart = ["same traveller and position after server restart",
                   "no pledge or objective imposed on return"]
        labels = ["unpledged arrival at Old Kettle", "arrived on foot at Greasewater",
                  "arrived on foot at Ladles", *restart, "arrived on foot at Greasewater return",
                  *restart, "continuous road and both crossings of the district boundary",
                  "resident client terrain stays local",
                  "server samples include active and populated cells",
                  "cold ground retires outside the active set"]
        travel = "COAST travel 5595.0 m in 1723.0 game s and 431.0 wall s over 86 legs\n"
        log = travel + "".join(f"  ok  {n}\n" for n in labels) + "COAST DONE: 12 of 12 checks\n"
        self.assertTrue(godkant("coast", log))
        for line in log.splitlines():
            self.assertFalse(godkant("coast", log.replace(line, "", 1)))
        for original, wrong in [("5595.0", "5300.0"), ("1723.0", "500.0"),
                                ("431.0", "0.0"), ("86 legs", "85 legs")]:
            self.assertFalse(godkant("coast", log.replace(original, wrong)))

    def test_island_routes_read_declared_pilot_fields(self):
        # Both routes receive a generic Node. A stale field can compare
        # unequal to zero on export with no script error in the journey log.
        folder = Path(__file__).resolve().parents[2] / "spel" / "prov"
        fields = set(re.findall(r"^var (\w+)", (folder / "auto.gd").read_text(), re.M))
        for route, pilot in [("islander.gd", "p"), ("hav.gd", "prov")]:
            with self.subTest(route=route):
                script = (folder / route).read_text()
                reads = set(re.findall(rf"\b{pilot}\.(\w+)\b(?!\s*\()", script))
                self.assertIn("falls", reads)
                self.assertFalse(reads - fields, f"Missing pilot fields {reads - fields}")

    def test_island_routes_require_every_step_in_order(self):
        for route, typ, checks in [
            ("school", "SCHOOL", [
                "no school clue on arrival", "read the school rail on foot",
                "the school and its clerk are still unknown", "the inscription survived away from the gate",
                "Mara remembers the receipt without giving an order",
                "a second traveller has no inherited evidence",
            ]),
            ("islander", "ISLANDER", [
                "all 180 islands have distinct names", "the worker offers an optional trade",
                "listening costs nothing", "the worker offers an optional trade",
                "one exchange at the displayed rate", "no pledge, job or bearing",
                "crossed the mill threshold", "reopened indoors with the traded goods",
                "left the same doorway on foot",
            ]),
            ("harbours", "HAV", [
                "gained altitude on the wing", "landed without taking damage",
                "standing on the bridge above the spring", "reached the eastern bank",
            ]),
        ]:
            with self.subTest(route=route):
                n = len(checks)
                rows = [f"  ok  {step}\n" for step in checks]
                summary = f"{typ} DONE: {n} of {n} checks\n"
                log = "".join(rows) + summary
                self.assertTrue(godkant(route, log))
                if route == "islander":
                    for total in (176, 178):
                        self.assertTrue(godkant(route, log.replace("180", str(total))))
                    self.assertFalse(godkant(route, log.replace("180", "179")))
                for row in rows:
                    self.assertFalse(godkant(route, log.replace(row, "", 1)))
                self.assertFalse(godkant(route, "".join(rows[::-1]) + summary))
                self.assertFalse(godkant(route, log.replace(rows[1], rows[0], 1)))
                self.assertFalse(godkant(route, log.replace(f"{n} of {n}", "15 of 15")))
                for extra in ("ERROR: test", "lost connection", "panicked", summary):
                    self.assertFalse(godkant(route, log + extra))

    def test_slutvillkor_och_alla_krav(self):
        self.assertTrue(godkant("leth", self.logg))
        self.assertFalse(godkant("leth", self.logg.splitlines()[1]))
        self.assertFalse(godkant("leth", self.logg.replace("27 of 27", "26 of 27")))
        self.assertFalse(godkant("leth", self.logg.replace("27 of 27", "26 of 26")))

    def test_fel_i_motorn_eller_dubbelt_resultat(self):
        for extra in ("ERROR: failed", "SCRIPT ERROR: failed", "  FAIL  menu", self.logg):
            self.assertFalse(godkant("leth", self.logg + extra))

    def test_origins_requires_practice_in_all_four_villages(self):
        self.assertEqual(PROV["origins"][0], ["origins", "practice"])
        checks = []
        for resident in ("Nella Voss", "Edda Quill", "Tallis Reed", "Toma Rill"):
            checks.extend([
                f"arrival near {resident}",
                "unpledged with no assigned errand",
                "a neighbour greets you without a prompt to accept",
                "advice without auto tracking",
                "local challenge needs a real solution",
                "arrival alone does not count",
            ])
            if resident == "Nella Voss":
                checks.append("supper cooked at the village fire")
            checks.extend([
                "water alone cannot solve the problem",
                "the right change reaches the journal",
                "resident settles the debt",
            ])
        checks.extend(["returning traveller keeps their identity",
                       "birthplace cannot move an existing character"])
        self.assertEqual(len(checks), 39)
        log = "".join(f"  ok  {label}\n" for label in checks) + "ORIGINS DONE: 39 of 39 checks\n"
        self.assertTrue(godkant("origins", log))
        for summary in ("26 of 26", "38 of 38", "38 of 39"):
            with self.subTest(summary=summary):
                self.assertFalse(godkant("origins", log.replace("39 of 39", summary)))
        for label in ("arrival alone does not count", "supper cooked at the village fire",
                      "the right change reaches the journal", "resident settles the debt",
                      "birthplace cannot move an existing character"):
            with self.subTest(label=label):
                row = f"  ok  {label}\n"
                self.assertFalse(godkant("origins", log.replace(row, "", 1)))
                self.assertFalse(godkant("origins", log.replace(row, row * 2, 1)))
                self.assertFalse(godkant("origins", log.replace(row, f"  ok  {label} skipped\n", 1)))

    def test_verktyg_kraver_aven_brand(self):
        ljud = "  ok  one less ember after throwing\n"
        brand = "  ok  grass fire creates an updraught at the same spot (0.0 to 7.6)\n"
        klart = "TOOLS DONE: 9 of 9 checks\n"
        pot = "  ok  the cooking fire lifts a wing before an ember is thrown\n"
        self.assertFalse(godkant("lek", ljud + brand + "  ok  a fire teaches lift before meeting Orla\n" + klart))
        ljud += pot
        self.assertFalse(godkant("lek", ljud + brand + klart))
        self.assertTrue(godkant("lek", ljud + brand + "  ok  a fire teaches lift before meeting Orla\n" + klart))
        self.assertFalse(godkant("lek", ljud + klart))
        self.assertFalse(godkant("lek", brand + "TOOLS DONE: 6 of 6 checks\n"))

    def test_fire_crossing_needs_a_quiet_grate_and_safe_landing(self):
        self.assertEqual(PROV["hearth"][0], ["norr", "hearth"])
        labels = ["glide to (107.0, 324.0, 235.0)", "embers within reach at Reedwake",
                  "steady lift beside the pot", "gained altitude on the wing", "landed without taking damage",
                  "crossed on fire alone while the grates were quiet"]
        log = "".join(f"  ok  {line}\n" for line in labels) + "HEARTH DONE: 6 of 6 checks\n"
        self.assertTrue(godkant("hearth", log))
        for line in labels:
            self.assertFalse(godkant("hearth", log.replace(line, "unrelated")))

    def test_lang_resa_kraver_alla_pelare_och_slutet(self):
        rader = [f"[{i:4} s] {mal}" for i, mal in enumerate(RESMAL)]
        rader[-1] += " Sighs 0, hearts 4."
        logg = "\n".join([*rader, "PLAYTHROUGH COMPLETE", ""])
        self.assertTrue(hel_resa(logg))
        for rad in rader:
            self.assertFalse(hel_resa(logg.replace(rad, "")))
        self.assertFalse(hel_resa(logg + logg))
        self.assertFalse(hel_resa(logg + "SCRIPT ERROR: failed"))
        self.assertFalse(hel_resa("PLAYTHROUGH COMPLETE\n" + "\n".join(rader)))

    @unittest.skipUnless(os.name == "posix", "The Mac test uses flock")
    def test_startfel_och_ateranvandning_av_laset(self):
        import fcntl
        with tempfile.TemporaryDirectory() as hem:
            rot = Path(hem)
            katalog = rot / "prov" / "genomspelning"
            katalog.mkdir(parents=True)
            cmd = [sys.executable, "-c", "import time; print('start', flush=True); time.sleep(0.35); print('finish')"]
            with (rot / "veyr-genomspelning.lock").open("a") as fil:
                fcntl.flock(fil, fcntl.LOCK_EX)
                with self.assertRaisesRegex(ValueError, "Another playthrough"):
                    langkorning(cmd, katalog, os.environ, 0.1, 5)
            with self.assertRaisesRegex(ValueError, "no world of its own"):
                langkorning(cmd, katalog, os.environ, 0.1, 5)
            (katalog / "min.varld").touch()
            svar = langkorning(cmd, katalog, os.environ, 0.1, 5)
            self.assertEqual(svar.returncode, 0)
            self.assertEqual(svar.stdout.splitlines(), ["start", "finish"])

    def test_norr_kraver_landning(self):
        klart = "NORTH DONE: 3 of 3 checks\n"
        andra = "  ok  glide to (91.0, 355.0, 158.0)\n"
        self.assertTrue(godkant("norr", andra + klart))
        self.assertFalse(godkant("norr", klart))
        self.assertFalse(godkant("norr", andra + "NORTH DONE: 2 of 3 checks\n"))

    def test_annat_prov(self):
        self.assertFalse(godkant("sal", self.logg))
        self.assertFalse(godkant("klient", self.logg))


if __name__ == "__main__":
    unittest.main()
