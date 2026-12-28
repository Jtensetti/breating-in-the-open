"""Small test ledgers for the Leth route. No user profiles are opened."""
from contextlib import closing, redirect_stdout
import hashlib
import io
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

import market_return
import offline_world as world
from market_audit import MARKET, read_market


class MarketAudit(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "quay #1.sqlite"
        self.write(f"""
            CREATE TABLE kar(id INTEGER PRIMARY KEY,namn,nyckel,data);
            CREATE TABLE kv(nyckel,data);
            CREATE TABLE op(id INTEGER PRIMARY KEY,orsak);
            CREATE TABLE bok(op,konto,sak,antal);
            CREATE TABLE saldo(konto,sak,antal);
            INSERT INTO kar VALUES
              (1,'Seller','local','{{"pos":[394,11,402],"mer":{{"fron":0,"klarat":0,"folk":0,"valt":false}},
              "journal":{{"aktiva":[3,6],"klara":[1],"minnen":["Vatten",{{"O":12}}]}}}}'),
              (2,'Buyer','local','{{"pos":[395,11,402],"mer":{{"fron":2,"klarat":1,"folk":3,"valt":true}},
              "journal":{{"aktiva":[],"klara":[],"minnen":["Handel"]}}}}');
            INSERT INTO kv VALUES ('samhalle','{{"klapp":false,"fyrar":[1,4]}}'), ('bud','{{}}');
            INSERT INTO op VALUES (5,'start'),(6,'list'),(-3,'reward'),(-8,'purchase');
            INSERT INTO bok VALUES
              (5,0,7,-5),(5,1,7,5),
              (6,1,7,-1),(6,{MARKET + 42},7,1),
              (-3,0,0,-13),(-3,2,0,13),(-3,0,3,-2),(-3,2,3,2),
              (-8,1,0,5),(-8,2,0,-5),(-8,2,7,1),(-8,{MARKET + 42},7,-1);
            INSERT INTO saldo SELECT konto,sak,SUM(antal) FROM bok GROUP BY konto,sak;
        """)

    def write(self, sql):
        with closing(sqlite3.connect(str(self.path))) as db:
            db.executescript(sql)

    def test_closed_copy_and_short_move(self):
        original = self.path.read_bytes()
        first = read_market(self.path)
        self.assertEqual(self.path.read_bytes(), original)
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])
        self.assertFalse(first.whole)
        seller, buyer = first.travellers
        self.assertEqual((seller.coins, seller.berries), (5, 4))
        self.assertEqual((buyer.coins, buyer.berries, buyer.seeds), (8, 1, 2))
        self.write("UPDATE kar SET data=replace(data,'394,','394.15,') WHERE id=1; "
                   "INSERT INTO op VALUES (88,'no movement');")
        first.check_return(read_market(self.path))

    def test_refuse_unclosed_database(self):
        sidecar = Path(str(self.path) + "-wal")
        sidecar.touch()
        with self.assertRaisesRegex(ValueError, "Close"):
            read_market(self.path)
        self.assertTrue(sidecar.exists())

    def test_malformed_market(self):
        for sql in [
            "DELETE FROM kar WHERE id=2",
            "UPDATE kar SET data=json_remove(data,'$.journal.minnen[0]') WHERE id=2",
            "UPDATE kar SET data=json_remove(data,'$.journal')",
            "UPDATE kar SET data=json_remove(data,'$.journal.minnen')",
            "UPDATE kar SET data=json_set(data,'$.journal.aktiva[0]',1) WHERE id=1",
            "UPDATE kar SET data=json_set(data,'$.mer.folk',4)",
            "UPDATE kv SET data=json_remove(data,'$.fyrar') WHERE nyckel='samhalle'",
            "UPDATE kar SET nyckel='second' WHERE id=2",
            "UPDATE kar SET data=replace(data,'394,','39,')",
            """UPDATE kar SET data=replace(data,'"klarat":1','"klarat":0')""",
            "UPDATE kv SET data='null' WHERE nyckel='bud'",
            """UPDATE kv SET data='{"unsold":1}' WHERE nyckel='bud'""",
            "UPDATE kv SET data=replace(data,'false','null')",
            "DELETE FROM kv WHERE nyckel='samhalle'",
            "DELETE FROM op WHERE id=5",
            "DELETE FROM saldo WHERE sak=3",
            "UPDATE saldo SET antal=antal+1 WHERE sak=7 AND konto=1",
            "UPDATE bok SET op=-8 WHERE op=6",
            # A different price with internally consistent final balances.
            "UPDATE bok SET antal=antal*2 WHERE op=-8 AND sak=0; "
            "UPDATE saldo SET antal=antal+5 WHERE konto=1 AND sak=0; "
            "UPDATE saldo SET antal=antal-5 WHERE konto=2 AND sak=0",
            # Add an unrelated transfer to the sale. Both sides still balance.
            "INSERT INTO bok VALUES (-8,0,3,-1),(-8,2,3,1); "
            "UPDATE saldo SET antal=antal/2*3 WHERE sak=3",
            # Withdraw from another escrow. Fund it to avoid an overdraft.
            f"UPDATE bok SET konto={MARKET + 43} WHERE op=-8 AND konto>{MARKET}; "
            "INSERT INTO op VALUES (8,'other deposit'); "
            f"INSERT INTO bok(rowid,op,konto,sak,antal) VALUES (-2,8,0,7,-1),(-1,8,{MARKET + 43},7,1); "
            "DELETE FROM saldo; INSERT INTO saldo SELECT konto,sak,SUM(antal) FROM bok GROUP BY konto,sak",
        ]:
            with self.subTest(sql=sql):
                original = self.path.read_bytes()
                self.write(sql)
                with self.assertRaises(ValueError):
                    read_market(self.path)
                self.path.write_bytes(original)

    def test_reopening_must_preserve_the_trade_and_both_travellers(self):
        first = read_market(self.path)
        for sql in [
            "UPDATE kar SET data=replace(data,'394,','394.25,')",
            "UPDATE kar SET namn='Other' WHERE id=1",
            "UPDATE kar SET data=json_remove(data,'$.journal.aktiva[0]') WHERE id=1",
            "UPDATE kar SET data=json_remove(data,'$.journal.klara[0]') WHERE id=1",
            "UPDATE kar SET data=json_set(data,'$.journal.minnen[1].O',13) WHERE id=1",
            "UPDATE kar SET data=json_set(data,'$.mer.folk',1) WHERE id=2",
            "UPDATE kar SET data=json_set(data,'$.mer.valt',json('true')) WHERE id=1",
            "UPDATE kv SET data=json_remove(data,'$.fyrar[0]') WHERE nyckel='samhalle'",
            "UPDATE kar SET nyckel='other'",
            """UPDATE kar SET data=replace(data,'"fron":2','"fron":3')""",
            "UPDATE kv SET data=replace(data,'false','true')",
            "UPDATE op SET orsak='other' WHERE id=6",
            # A valid extra reward unrelated to the two displayed items.
            "INSERT INTO op VALUES (8,'reward'); "
            "INSERT INTO bok VALUES (8,0,3,-1),(8,2,3,1); "
            "UPDATE saldo SET antal=antal/2*3 WHERE sak=3",
            # Extra transfers with no net change in any balance.
            "INSERT INTO op VALUES (8,'bonus'),(9,'undo'); "
            "INSERT INTO bok VALUES (8,0,3,-1),(8,2,3,1),(9,2,3,-1),(9,0,3,1)",
        ]:
            with self.subTest(sql=sql):
                original = self.path.read_bytes()
                self.write(sql)
                other = read_market(self.path)
                with self.assertRaises(ValueError):
                    first.check_return(other)
                self.path.write_bytes(original)


    def profile(self):
        root = self.path.parent
        source = root / "sale" / "Library" / "Veyr"
        source.mkdir(parents=True)
        identity = b"34" * 16
        (source / world.PLAYER).write_bytes(identity)
        with closing(sqlite3.connect(self.path)) as db:
            db.execute("UPDATE kar SET nyckel=?", (hashlib.sha256(identity).hexdigest(),))
            db.commit()
        (source / world.WORLD).write_bytes(self.path.read_bytes())
        return root

    def test_upgrade_alone_does_not_require_a_return_pilot_in_the_old_build(self):
        root = self.profile()
        with patch.object(market_return, "starta") as launch, redirect_stdout(io.StringIO()):
            market_return.recover(root / "sale", root, "candidate")
        self.assertEqual([call.args[:2] for call in launch.call_args_list],
                         [("candidate", root / "recovered")] * 2)
        self.assertFalse((root / "rollback").exists())

    def test_rollback_uses_a_fresh_copy_of_the_pre_patch_sale(self):
        root = self.profile()
        visits = []

        def launch(binary, home, args, expected):
            self.assertEqual(expected, ("MARKET RETURN DONE: 6 of 6 checks",))
            self.assertEqual(args[0], "market_return")
            visits.append((binary, home.name, args[1]))
            database, = home.rglob(world.WORLD)
            with closing(sqlite3.connect(database)) as db:
                if binary == "candidate":
                    # Simulate a schema change which the old program cannot read.
                    db.execute("PRAGMA user_version=42")
                else:
                    self.assertEqual(db.execute("PRAGMA user_version").fetchone(), (0,))

        with patch.object(market_return, "starta", launch), redirect_stdout(io.StringIO()):
            market_return.recover(root / "sale", root, "candidate", rollback="prior")
        self.assertEqual(visits, [
            ("candidate", "recovered", "name=Seller"), ("candidate", "recovered", "name=Buyer"),
            ("prior", "rollback", "name=Seller"), ("prior", "rollback", "name=Buyer"),
        ])
        self.assertEqual((root / "closed" / world.FILES[world.WORLD]).read_bytes(), self.path.read_bytes())
        for folder in ("sale", "rollback"):
            self.assertEqual(next((root / folder).rglob(world.WORLD)).read_bytes(), self.path.read_bytes())
        self.assertNotEqual(next((root / "recovered").rglob(world.WORLD)).read_bytes(), self.path.read_bytes())

    def test_failed_upgrade_never_reports_a_successful_rollback(self):
        root = self.profile()

        def drop_discovery(binary, home, args, expected):
            database, = home.rglob(world.WORLD)
            with closing(sqlite3.connect(database)) as db:
                db.execute("UPDATE kar SET data=json_remove(data,'$.journal.minnen[0]') WHERE id=2")
                db.commit()

        with patch.object(market_return, "starta", drop_discovery), redirect_stdout(io.StringIO()) as log:
            with self.assertRaisesRegex(ValueError, "trade discovery"):
                market_return.recover(root / "sale", root, "candidate", rollback="prior")
        self.assertNotIn("passed", log.getvalue())
        self.assertFalse((root / "rollback").exists())
        self.assertEqual((root / "closed" / world.FILES[world.WORLD]).read_bytes(), self.path.read_bytes())


if __name__ == "__main__":
    unittest.main()
