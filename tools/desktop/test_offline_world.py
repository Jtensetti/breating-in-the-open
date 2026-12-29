"""Synthetic profiles only. Never inspect a real game directory."""
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import offline_world as world


@unittest.skipUnless(os.name == "posix", "Local POSIX profile tool")
class OfflineWorld(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.source = self.root / "sample #1"
        self.source.mkdir()
        self.backup = self.root / "backup"
        self.returned = self.root / "reopened"
        self.db = self.source / world.WORLD
        self.lock = self.source / world.LOCK
        self.lock.touch()
        player = b"ad" * 16
        (self.source / world.PLAYER).write_bytes(player)
        (self.source / world.SETTINGS).write_bytes(b'[val]\nnamn="Beryl"\n')
        (self.source / "logs").mkdir()
        (self.source / "discard.traveller").write_bytes(b"export")
        # Apple's SQLite may retain a zero-length WAL and a shared-memory
        # file after a clean close. Build a checkpointed fixture separately.
        fixture = self.root / "fixture.sqlite"
        with closing(sqlite3.connect(str(fixture))) as db:
            db.executescript("""
                PRAGMA journal_mode=WAL;
                CREATE TABLE saldo(konto,sak,antal);
                CREATE TABLE bok(op,konto,sak,antal);
                CREATE TABLE op(id,orsak);
                CREATE TABLE kar(id,namn,nyckel,data);
                CREATE TABLE kv(nyckel,data);
                INSERT INTO kv VALUES ('strand_v1', '{"struck":true}');
                INSERT INTO op VALUES (1,'trade');
                INSERT INTO bok VALUES (1,1,3,7),(1,2,3,-7);
                INSERT INTO saldo VALUES (1,3,7),(2,3,0);
            """)
            for number, name, key in [(1, "Beryl", player), (2, "Sage", b"cd" * 16)]:
                db.execute("INSERT INTO kar VALUES (?,?,?,?)", (
                    number, name, hashlib.sha256(key).hexdigest(),
                    json.dumps({"pos": [1, 2, 3], "journal": [5, 6]})))
            db.commit()
            self.assertEqual(db.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone(), (0, 0, 0))
        self.db.write_bytes(fixture.read_bytes())

    def snapshot(self):
        world.transfer("snapshot", self.source, self.backup)

    def restore(self):
        world.transfer("restore", self.backup, self.returned)

    def check_rejected(self, operation, dest):
        with self.assertRaises((ValueError, OSError, sqlite3.Error)):
            operation()
        self.assertFalse(os.path.lexists(dest))
        self.assertFalse(list(self.root.glob(".veyr-*")))

    def test_round_trip_copies_entire_database_and_settings_without_export_or_lock(self):
        original = {name: (self.source / name).read_bytes() for name in world.FILES}
        self.snapshot()
        self.restore()
        self.assertEqual({p.name for p in self.backup.iterdir()}, {*world.FILES.values(), world.MANIFEST})
        self.assertEqual({p.name for p in self.returned.iterdir()}, set(world.FILES))
        for directory in [self.backup, self.returned]:
            self.assertEqual(directory.stat().st_mode & 0o777, 0o700)
            for path in directory.iterdir():
                self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        for name, data in original.items():
            self.assertEqual((self.returned / name).read_bytes(), data)
            self.assertEqual((self.source / name).read_bytes(), data)
        with closing(sqlite3.connect(str(self.returned / world.WORLD))) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM kar").fetchone(), (2,))
            db.execute("DELETE FROM kar")
            db.commit()
        self.assertEqual(self.db.read_bytes(), original[world.WORLD])
        self.assertEqual((self.backup / world.FILES[world.WORLD]).read_bytes(), original[world.WORLD])

    def test_without_settings_or_stale_lock(self):
        (self.source / world.SETTINGS).unlink()
        self.lock.unlink()
        self.snapshot()
        self.restore()
        self.assertEqual({p.name for p in self.returned.iterdir()}, {world.WORLD, world.PLAYER})
        self.assertFalse(self.lock.exists())

    def test_active_server_lock_and_sqlite_sidecars_are_refused(self):
        import fcntl
        with self.lock.open("rb") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            self.check_rejected(self.snapshot, self.backup)
        for suffix in world.SIDECARS:
            path = self.source / (world.WORLD + suffix)
            path.write_bytes(b"preserve")
            self.check_rejected(self.snapshot, self.backup)
            self.assertEqual(path.read_bytes(), b"preserve")
            path.unlink()

    def test_mismatch_and_damaged_world_are_refused(self):
        identity = self.source / world.PLAYER
        player = identity.read_bytes()
        for bad in [None, b"wrong", b"00" * 16]:
            if bad is None:
                identity.unlink()
            else:
                identity.write_bytes(bad)
            self.check_rejected(self.snapshot, self.backup)
        identity.write_bytes(player)
        self.db.write_bytes(b"truncated")
        self.check_rejected(self.snapshot, self.backup)

    def test_missing_extra_and_modified_snapshot_parts_are_refused(self):
        self.snapshot()
        for path in list(self.backup.iterdir()):
            data = path.read_bytes()
            path.unlink()
            self.check_rejected(self.restore, self.returned)
            path.write_bytes(data + b"!")  # also catches changes to optional settings
            self.check_rejected(self.restore, self.returned)
            path.write_bytes(data)
        (self.backup / "extra").write_bytes(b"unexpected")
        self.check_rejected(self.restore, self.returned)

    def test_new_destination_only_even_when_existing_is_empty(self):
        self.snapshot()
        self.returned.mkdir()
        with self.assertRaises(ValueError):
            self.restore()
        (self.returned / world.WORLD).write_bytes(b"keep")
        with self.assertRaises(ValueError):
            self.restore()
        self.assertEqual((self.returned / world.WORLD).read_bytes(), b"keep")
        with self.assertRaises(ValueError):
            world.transfer("snapshot", self.source, self.source / "nested")
        self.assertFalse((self.source / "nested").exists())

    def test_links_refused_and_targets_untouched(self):
        other = self.root / "other"
        other.write_bytes(b"preserve")
        data = self.source / world.SETTINGS
        data.unlink()
        data.symlink_to(other)
        self.check_rejected(self.snapshot, self.backup)
        data.unlink()
        os.link(other, data)
        self.check_rejected(self.snapshot, self.backup)
        data.unlink()
        self.backup.symlink_to(other)
        with self.assertRaises(ValueError):
            self.snapshot()
        self.assertEqual(other.read_bytes(), b"preserve")

    def test_worker_lost_before_publication_can_retry_in_a_fresh_directory(self):
        # A dropped process bypasses the cleanup that an ordinary OSError runs.
        worker = """
import os
from pathlib import Path
import sys
import offline_world as world

action, source, dest = sys.argv[1:]
last = world.MANIFEST if action == "snapshot" else world.WORLD
link = os.link

def stop_before_commit(src, dst):
    if dst.name == last:
        os._exit(73)
    link(src, dst)

os.link = stop_before_commit
world.transfer(action, Path(source), Path(dest))
"""
        for action, source, final, marker in [
            ("snapshot", self.source, self.backup, world.MANIFEST),
            ("restore", self.backup, self.returned, world.WORLD),
        ]:
            with self.subTest(action=action):
                incomplete = self.root / ("lost-" + action)
                original = {f.name: f.read_bytes() for f in source.iterdir() if f.is_file()}
                child = subprocess.run(
                    [sys.executable, "-B", "-c", worker, action, source, incomplete],
                    cwd=Path(world.__file__).resolve().parent, timeout=15, capture_output=True)
                self.assertEqual(child.returncode, 73, child.stderr)
                self.assertFalse((incomplete / marker).exists())
                fragments = {f.name: f.read_bytes() for f in incomplete.iterdir()}
                self.assertTrue(fragments)
                with self.assertRaises(ValueError):
                    world.transfer(action, source, incomplete)
                if action == "snapshot":
                    with self.assertRaises(ValueError):
                        world.transfer("restore", incomplete, self.root / "bad")
                world.transfer(action, source, final)
                self.assertEqual(fragments, {f.name: f.read_bytes() for f in incomplete.iterdir()})
                self.assertEqual(original, {f.name: f.read_bytes() for f in source.iterdir() if f.is_file()})
        for name in world.FILES:
            self.assertEqual((self.source / name).read_bytes(), (self.returned / name).read_bytes())

    def test_source_changes_during_copy_and_interrupted_publication(self):
        copy_file = world.copy_file

        def change(*args):
            digest = copy_file(*args)
            (self.source / world.SETTINGS).write_bytes(b"changed")
            return digest

        with patch.object(world, "copy_file", side_effect=change):
            self.check_rejected(self.snapshot, self.backup)
        self.snapshot()
        link = os.link

        def interrupted(src, dst):
            if dst.name == world.WORLD:
                raise OSError("interrupted")
            link(src, dst)

        with patch.object(world.os, "link", side_effect=interrupted):
            self.check_rejected(self.restore, self.returned)
        self.restore()
        self.assertEqual(self.db.read_bytes(), (self.returned / world.WORLD).read_bytes())


if __name__ == "__main__":
    unittest.main()
