"""Test Mac build preparation locally with small standalone projects."""
import contextlib
import io
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import build_macos as mac


class LocalMac(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.project = self.root / "spel"
        self.copy = self.root / "work"
        self.project.mkdir()
        (self.project / "export_presets.cfg").write_text(
            '[preset.0]\nname="Linux"\n[preset.1]\nname="Windows"\n')
        (self.project / "klient.gdextension").write_text(
            '[configuration]\nentry_symbol = "gdext_rust_init"\n[libraries]\n'
            'linux.release.x86_64 = "res://bin/libklient.so"\n')
        (self.project / ".godot").mkdir()
        (self.project / ".godot/cache").write_text("stale")
        (self.project / "bin").mkdir()
        (self.project / "bin/libklient.dylib").write_text("old")

    def snapshot(self):
        return {p: p.read_bytes() for p in self.project.rglob("*") if p.is_file()}

    def test_isolated_config_and_import(self):
        before = self.snapshot()
        mac.prepare_project(self.project, self.copy)
        self.assertEqual(self.snapshot(), before)
        self.assertFalse((self.copy / ".godot/cache").exists())
        self.assertFalse((self.copy / "bin/libklient.dylib").exists())
        self.assertEqual((self.copy / ".godot/extension_list.cfg").read_text(),
                         "res://klient.gdextension\n")
        preset = (self.copy / "export_presets.cfg").read_text()
        self.assertIn('[preset.2]\nname="LocalMac"\nplatform="macOS"', preset)
        self.assertIn('binary_format/architecture="universal"', preset)
        self.assertIn("codesign/codesign=0", preset)
        cfg = (self.copy / "klient.gdextension").read_text()
        self.assertIn("linux.release.x86_64", cfg)
        for key in ("macos.debug", "macos.release"):
            self.assertIn(key + ' = "res://bin/libklient.dylib"', cfg)

    def test_repository_has_mac_libraries(self):
        with (self.project / "klient.gdextension").open("a") as out:
            for mode in ("debug", "release"):
                out.write(f'macos.{mode} = "res://bin/libklient.dylib"\n')
        before = self.snapshot()
        mac.prepare_project(self.project, self.copy)
        self.assertEqual(self.snapshot(), before)
        cfg = (self.copy / "klient.gdextension").read_text()
        for key in ("macos.debug", "macos.release"):
            self.assertEqual(cfg.count(key), 1)

    def test_duplicate_extension_key(self):
        with (self.project / "klient.gdextension").open("a") as out:
            out.write('macos.release = "original"\n')
        before = self.snapshot()
        with self.assertRaisesRegex(ValueError, "duplicate Mac entries"):
            mac.prepare_project(self.project, self.copy)
        self.assertEqual(self.snapshot(), before)

    def test_preserve_previous_exports(self):
        previous = self.root / "macos" / mac.APP
        previous.mkdir(parents=True)
        (previous / "version").write_text("old")
        source = self.root / mac.APP
        source.mkdir()
        (source / "version").write_text("new")
        saved = mac.publish(source, self.root)
        self.assertEqual(saved, self.root / "macos-2" / mac.APP)
        self.assertEqual((previous / "version").read_text(), "old")
        self.assertEqual((saved / "version").read_text(), "new")

    def test_editor_error_even_with_zero_exit(self):
        result = subprocess.CompletedProcess("godot", 0, stdout="ERROR: Error loading extension")
        with patch.object(mac.subprocess, "run", return_value=result), contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaisesRegex(ValueError, "Godot reported errors"):
                mac.run_editor("godot", "--headless", "--import")

    def test_documentation_in_resources(self):
        resources = self.root / "work" / "Contents" / "Resources"
        resources.mkdir(parents=True)
        for name in ("CREDITS.md", "LICENSE-game", "docs/HJALP.md", "docs/SERVER.md", "licenser/a.txt"):
            path = self.root / name
            path.parent.mkdir(exist_ok=True)
            path.write_text(name)
        mac.include_docs(self.root, resources)
        self.assertEqual((resources / "licenses/a.txt").read_text(), "licenser/a.txt")
        for name in ("CREDITS.md", "LICENSE-game", "SERVER.md", "HELP.md"):
            self.assertTrue((resources / name).is_file())

    def test_linux_refusal_before_tools(self):
        with patch.object(mac.sys, "platform", "linux"), patch.object(mac.subprocess, "run") as run:
            with self.assertRaisesRegex(ValueError, "macOS"):
                mac.build("godot")
            run.assert_not_called()

    def test_failed_build_preserves_source_and_output(self):
        before = self.snapshot()
        with patch.object(mac, "ROOT", self.root), patch.object(mac.sys, "platform", "darwin"), \
             patch.object(mac.shutil, "which", return_value="/usr/bin/test"), \
             patch.object(mac.subprocess, "check_output", return_value="4.8.stable"), \
             patch.object(mac.subprocess, "run", side_effect=subprocess.CalledProcessError(1, "cargo")), \
             contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(mac.main([]), 1)
        self.assertEqual(list((self.root / "build").iterdir()), [])
        self.assertEqual(self.snapshot(), before)


if __name__ == "__main__":
    unittest.main()
