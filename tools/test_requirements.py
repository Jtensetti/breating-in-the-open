import unittest
import requirements as r

IDS = {"A-001": "x", "A-002": "y"}
GOOD = {**r.EMPTY, "status": "VERIFIED", "commit": "abc", "method": "m", "result": "ok", "evidence": ["docs/MASTER_REQUIREMENTS.md#OBJ-001"]}


class Record(unittest.TestCase):
    def faults(self, **row):
        return r.faults({"A-001": {**GOOD, **row}, "A-002": r.EMPTY}, IDS, lambda sha: sha == "abc")

    def test_evidence_and_commit_are_required(self):
        self.assertEqual(self.faults(), [])
        for bad in ({"commit": ""}, {"commit": "nope"}, {"method": ""}, {"result": ""}, {"evidence": []}, {"evidence": ["missing.txt"]},
                    {"evidence": ["../../etc/hosts"]}, {"evidence": ["docs/MASTER_REQUIREMENTS.md#no such line"]},
                    {"evidence": ["design/veyr-kit/README.md"]}, {"status": "DONE"}, {"status": "BLOCKED"}, {"dependencies": ["B-1"]}):
            self.assertEqual(len(self.faults(**bad)), 1, bad)

    def test_every_id_must_have_one_row(self):
        self.assertEqual(len(r.faults({"A-001": GOOD, "Z-001": GOOD}, IDS, lambda _: True)), 2)
        self.assertEqual(len(r.wanted()), 1256)

    def test_order_follows_dependencies_and_survives_a_cycle(self):
        rows = {"A": {**r.EMPTY, "dependencies": ["B"]}, "B": {**r.EMPTY, "dependencies": ["A"]}, "C": {**r.EMPTY, "dependencies": ["A"]}, "D": r.EMPTY}
        self.assertEqual([i for *_, i in r.order(rows)], ["A", "B", "D", "C"])


if __name__ == "__main__":
    unittest.main()
