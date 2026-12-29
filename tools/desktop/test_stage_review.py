import unittest

from prova_macos import ISLAND_ROUTES, RESMAL
from stage_review import report

DIGEST = "a" * 64
LOG = (f"SHA256 {DIGEST}\n--- school (15.8 wall s) ---\n"
       + "".join(f"  ok  {row}\n" for row in ISLAND_ROUTES["school"])
       + "SCHOOL DONE: 6 of 6 checks\n\nschool OK\n")


class StageReview(unittest.TestCase):
    def test_only_covered_routes_leave_the_queue(self):
        message = report(DIGEST, [LOG])
        self.assertIn("Detour  |  Missing routes = south  |", message)
        self.assertIn("9  Game feel", message)
        self.assertIn("Free exploration", message)
        self.assertIn("genomspelning", message)

    def test_denies_other_builds_partial_failures_and_duplicates(self):
        for logs in [[LOG.replace(DIGEST, "b" * 64)], [LOG, LOG], [LOG + LOG],
                     [LOG.replace("school OK", "school FAIL")], [LOG.split("6 of")[0]],
                     [LOG.replace("6 of 6", "5 of 5")], [LOG.replace("school rail", "placeholder")],
                     [LOG.replace("school OK", "ERROR: missing resource\nschool OK")]]:
            with self.assertRaises(ValueError):
                report(DIGEST, logs)

    def test_complete_ordered_journey_still_requires_group_review(self):
        full = (f"SHA256 {DIGEST}\n--- genomspelning (925.1 wall s) ---\n"
                + "".join(f"[{n:4} s] {label}\n" for n, label in enumerate(
                    (*RESMAL[:-1], RESMAL[-1] + " Sighs 0, hearts 4.")))
                + "PLAYTHROUGH COMPLETE\n\ngenomspelning OK\n")
        self.assertIn("Missing routes = leth  |  Group journey", report(DIGEST, [full]))
        with self.assertRaises(ValueError):
            report(DIGEST, [full.replace(RESMAL[3], "skipped")])
