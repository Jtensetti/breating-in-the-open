"""Synthetic archives only. No signing identity, game or external process required."""
import contextlib
import hashlib
import io
import os
from pathlib import Path
import plistlib
import stat
import struct
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import warnings
import zipfile

import check_macos_archive as audit
from test_check import macho, pck


def settings(key=b"application/run/main_scene", *, services=("Text", "Val", "Ljud")):
    entries = [(key, b"res://huvud.tscn")]
    entries.extend((f"autoload/{name}".encode(), f"*res://skript/{name.lower()}.gd".encode())
                   for name in services)
    data = bytearray(b"ECFG" + struct.pack("<I", len(entries)))
    for key, path in entries:
        value = struct.pack("<II", 4, len(path)) + path + b"\0" * (-len(path) % 4)
        data += struct.pack("<I", len(key)) + key + struct.pack("<I", len(value)) + value
    return bytes(data)


def game_pack(*, omit="", **changes):
    files = {
        "project.binary": settings(),
        "huvud.tscn.remap": b'[remap]\npath="res://.godot/exported/a-huvud.scn"\n',
        ".godot/exported/a-huvud.scn": b"RSRCscene",
        "skript/huvud.gd.remap": b'[remap]\npath="res://skript/huvud.gdc"\n',
        "skript/huvud.gdc": b"GDSCscript",
    }
    for script in ("text", "val", "ljud", "hud", "menyer"):
        path = f"skript/{script}.gd"
        files[path + ".remap"] = f'[remap]\n\npath="res://{path}c"\n'.encode()
        files[path + "c"] = b"GDSCscript"
    files.update(changes)
    return pck("macos", omit=omit, extra=files)


@unittest.skipUnless(os.name == "posix", "Mac bundles require Unix permissions")
class Archives(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "game.zip"
        self.files = {
            "Info.plist": plistlib.dumps({
                "CFBundleExecutable": audit.CLIENT, "CFBundleIdentifier": "local.veyr.breathing",
                "CFBundlePackageType": "APPL", "CFBundleIconFile": "icon.icns",
                "CFBundleSupportedPlatforms": ["MacOSX"],
            }),
            "MacOS/" + audit.CLIENT: macho(), "MacOS/server": macho(),
            "Frameworks/libklient.dylib": macho(True),
            f"Resources/{audit.CLIENT}.pck": game_pack(),
            "Resources/icon.icns": b"icnsdata", "PkgInfo": b"APPL????",
            "Resources/PrivacyInfo.xcprivacy": plistlib.dumps({"NSPrivacyTracking": False}),
            "_CodeSignature/CodeResources": b"signature fixture",
        }
        docs = audit.documents(self.path.parent / "docs")
        self.files.update((name, path.read_bytes()) for name, path in docs.items())
        platform = patch.object(audit.sys, "platform", "darwin")
        platform.start()
        self.addCleanup(platform.stop)
        tool = patch.object(audit.subprocess, "run")
        self.sign = tool.start()
        self.addCleanup(tool.stop)

    def pack(self, *, change=None, skip="", extra=(), modes=None):
        data = dict(self.files, **(change or {}))
        items = [(audit.CONTENTS + name, value) for name, value in data.items() if name != skip]
        with zipfile.ZipFile(self.path, "w") as archive, warnings.catch_warnings():
            warnings.filterwarnings("ignore", message="Duplicate name:")
            for name, value in [*items, *extra]:
                info = zipfile.ZipInfo(name)
                mode = 0o755 if name.startswith(audit.CONTENTS + "MacOS/") else 0o644
                info.create_system = 3
                info.external_attr = (modes or {}).get(name, stat.S_IFREG | mode) << 16
                archive.writestr(info, value)

    def run_check(self, *args, ok=False):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            status = audit.main([str(self.path), *args])
        self.assertEqual(status, 0 if ok else 1, out.getvalue() + err.getvalue())
        if not ok:
            self.assertNotIn("OK macOS", out.getvalue())
            self.assertIn("ERROR", err.getvalue())
        return out.getvalue() + err.getvalue()

    def test_digest_read_only_and_only_verifier_called(self):
        self.pack()
        raw = self.path.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        self.assertIn("SHA256 " + digest, self.run_check("--sha256", digest, ok=True))
        self.assertEqual(raw, self.path.read_bytes())
        self.sign.assert_called_once()
        command = self.sign.call_args.args[0]
        self.assertEqual(command[:-1], ["/usr/bin/codesign", "--verify", "--deep", "--strict", "--all-architectures"])
        self.assertTrue(self.sign.call_args.kwargs["check"])
        self.assertFalse(command[-1].exists())

    def test_changed_docs_or_missing_licences(self):
        for name in ("HELP.md", "SERVER.md", "CREDITS.md", "licenses/Caladea.txt", "licenses/Inter.txt"):
            with self.subTest(name=name):
                self.pack(skip="Resources/" + name)
                self.assertIn(name, self.run_check())
                self.pack(change={"Resources/" + name: b"outdated"})
                self.assertIn(name, self.run_check())
        self.sign.assert_not_called()

    def test_wrong_role_permission_or_bundle_metadata(self):
        self.pack(change={"MacOS/server": macho(True)})
        self.assertIn("Mach-O role", self.run_check())
        self.pack(modes={audit.CONTENTS + "MacOS/server": 0o100644})
        self.assertIn("execute bit", self.run_check())
        info = plistlib.loads(self.files["Info.plist"])
        info["CFBundleIdentifier"] = "elsewhere"
        self.pack(change={"Info.plist": plistlib.dumps(info)})
        self.assertIn("CFBundleIdentifier", self.run_check())
        self.sign.assert_not_called()

    def test_unresolved_scene_and_bad_script(self):
        for key, bad in (("huvud.tscn.remap", b'[remap]\npath="res://other.scn"'),
                         ("skript/huvud.gdc", b"BROKEN"), ("project.binary", b"ECFGother"),
                         ("project.binary", settings(b"other/unrelated/setting"))):
            self.pack(change={f"Resources/{audit.CLIENT}.pck": game_pack(**{key: bad})})
            self.assertIn(key, self.run_check())
        self.sign.assert_not_called()

    def test_missing_duplicate_or_unregistered_autoload(self):
        for name, config in (("Ljud", settings(services=("Text", "Val"))),
                             ("Text", settings(services=("Text", "Val", "Ljud", "Text"))),
                             ("Val", settings().replace(b"*res://skript/val", b" res://skript/val"))):
            with self.subTest(name=name):
                self.pack(change={f"Resources/{audit.CLIENT}.pck": game_pack(**{"project.binary": config})})
                self.assertIn("autoload/" + name, self.run_check())
        self.sign.assert_not_called()

    def test_first_run_script_chain(self):
        for path, replacement in (("skript/text.gdc", None), ("skript/val.gd.remap", None),
                                  ("skript/ljud.gdc", b"BROKEN"), ("skript/hud.gd.remap", b"bad"),
                                  ("skript/menyer.gd.remap", b'[remap]\npath="res://skript/hud.gdc"')):
            with self.subTest(path=path):
                data = game_pack(omit=path) if replacement is None else game_pack(**{path: replacement})
                self.pack(change={f"Resources/{audit.CLIENT}.pck": data})
                self.assertIn(path, self.run_check())
        self.sign.assert_not_called()

    def test_duplicate_unexpected_names_and_symlinks(self):
        for name in ("../outside", "Other.app/Contents/Info.plist", audit.CONTENTS + "Info.plist",
                     audit.CONTENTS + "MacOS/Server", audit.CONTENTS + "Resources/../Info.plist"):
            self.pack(extra=[(name, b"wrong")])
            self.assertIn("archive path", self.run_check())
        self.pack(modes={audit.CONTENTS + "MacOS/server": 0o120777})
        self.assertIn("non-empty file", self.run_check())
        self.sign.assert_not_called()

    def test_wrong_digest_crc_and_truncation(self):
        self.pack()
        self.assertIn("mismatch", self.run_check("--sha256", "0" * 64))
        raw = self.path.read_bytes()
        self.path.write_bytes(raw.replace(b"signature fixture", b"signature changed"))
        self.assertIn("CRC", self.run_check())
        self.path.write_bytes(raw[:-6])
        self.assertIn("ZIP", self.run_check())
        self.sign.assert_not_called()

    def test_bad_signature_or_unsupported_host_fails(self):
        self.pack()
        self.sign.side_effect = subprocess.CalledProcessError(1, ["codesign"])
        self.assertIn("codesign", self.run_check())
        with patch.object(audit.sys, "platform", "linux"):
            self.assertIn("macOS is required", self.run_check())
        self.sign.assert_called_once()


if __name__ == "__main__":
    unittest.main()
