"""Small test ledgers for the Leth route. No user profiles are opened."""
from contextlib import closing
from pathlib import Path
import sqlite3
import tempfile
import unittest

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
              (1,'Seller','local','{{"pos":[394,11,402],"mer":{{"fron":0,"klarat":0}}}}'),
              (2,'Buyer','local','{{"pos":[395,11,402],"mer":{{"fron":2,"klarat":1}}}}');
            INSERT INTO kv VALUES ('samhalle','{{"klapp":false}}'), ('bud','{{}}');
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


if __name__ == "__main__":
    unittest.main()
