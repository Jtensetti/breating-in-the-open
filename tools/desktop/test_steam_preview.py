import os
from pathlib import Path
import tempfile
import unittest

import steam_preview
import test_check


@unittest.skipUnless(os.name == "posix", "POSIX package permissions required")
class SteamPreview(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "game files"
        self.ids = {"linux": "901", "windows": "902", "macos": "903"}
        for platform in self.ids:
            source = test_check.Packages()
            source.root = self.root / platform
            if platform == "macos":
                source.root /= "Breathing in the open.app"
            source.bundle(platform)

    def test_isolated_depots(self):
        files = steam_preview.render(self.root, "900", self.ids)
        self.assertEqual(len(files), 4)
        self.assertIn('"Preview" "1"', files["preview.vdf"])
        for text in files.values():
            self.assertNotIn("SetLive", text)
        for platform, depot in self.ids.items():
            name = "depot_" + platform + ".vdf"
            self.assertIn(f'"{depot}" "{name}"', files["preview.vdf"])
            self.assertIn((self.root / platform).resolve().as_posix(), files[name])

    def test_detached_private_profile_files_are_excluded(self):
        for name in ("Nyckel.txt", "Beryl.traveller", "min.varld-wal", "installningar.cfg",
                     "VEYR.sha256", "PLAYER.bin", "settings.cfg"):
            with self.subTest(name=name):
                private = self.root / "linux" / name
                private.touch()
                with self.assertRaises(ValueError):
                    steam_preview.render(self.root, "900", self.ids)
                private.unlink()

    def test_incomplete_or_dirty(self):
        with self.assertRaises(ValueError):
            steam_preview.render(self.root, "900", {**self.ids, "windows": "901"})
        (self.root / "linux/min.varld").touch()
        with self.assertRaises(ValueError):
            steam_preview.render(self.root, "900", self.ids)
        (self.root / "linux/min.varld").unlink()
        (self.root / "windows/server.exe").unlink()
        with self.assertRaises(ValueError):
            steam_preview.render(self.root, "900", self.ids)
