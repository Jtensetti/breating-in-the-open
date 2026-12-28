"""Synthetic headers and directories. No fixture is a playable game."""
import contextlib
import io
import os
from pathlib import Path
import plistlib
import struct
import tempfile
import unittest

import check


def elf(library=False, machine=62, dynamic=False):
    data = bytearray(256)
    struct.pack_into("<16sHHIQQQIHHH", data, 0, b"\x7fELF\x02\x01\x01",
                     3 if library or dynamic else 2, machine, 1, 0 if library else 160,
                     64, 0, 0, 64, 56, 1)
    struct.pack_into("<IIQQQQQQ", data, 64, 1, 5, 0, 0, 0, 256, 256, 4096)
    return data


def pe(library=False, machine=0x8664):
    data = bytearray(1024)
    data[:2] = b"MZ"
    struct.pack_into("<I", data, 60, 128)
    struct.pack_into("<4sHH12xHH", data, 128, b"PE\0\0", machine, 1, 240,
                     0x2022 if library else 0x22)
    struct.pack_into("<H14xI", data, 152, 0x20B, 4096)
    struct.pack_into("<8sIIII12xI", data, 392, b".text", 512, 4096, 512, 512, 0x60000020)
    return data


def macho(library=False, fat64=False):
    data = bytearray(768)
    struct.pack_into(">II", data, 0, 0xCAFEBABF if fat64 else 0xCAFEBABE, 2)
    for i, (cpu, sub) in enumerate(((0x01000007, 3), (0x0100000C, 0))):
        off = (i + 1) * 256
        if fat64:
            struct.pack_into(">IIQQII", data, 8 + i*32, cpu, sub, off, 256, 8, 0)
        else:
            struct.pack_into(">IIIII", data, 8 + i*20, cpu, sub, off, 256, 8)
        struct.pack_into("<6I", data, off, 0xFEEDFACF, cpu, sub, 6 if library else 2, 1, 72)
        struct.pack_into("<II16sQQQQIIII", data, off + 32, 0x19, 72, b"__TEXT",
                         0, 256, 0, 256, 7, 5, 0, 0)
    return data


def pck(platform, omit="", listing=b"res://klient.gdextension\n", *, extra=None):
    setting = {
        "linux": 'linux.release.x86_64 = "res://bin/libklient.so"',
        "windows": 'windows.release.x86_64 = "res://bin/klient.dll"',
        "macos": 'macos.release = "res://bin/libklient.dylib"',
    }[platform]
    entries = {
        "project.binary": b"ECFG\x00\x00\x00\x00",
        ".godot/extension_list.cfg": listing,
        "klient.gdextension": ('[configuration]\nentry_symbol = "gdext_rust_init"\n'
                               '[libraries]\n' + setting + '\n').encode(),
    }
    entries.update(extra or {})
    entries.pop(omit, None)
    data = bytearray(112)
    index = bytearray(struct.pack("<I", len(entries)))
    for path, content in entries.items():
        name = path.encode() + b"\0" * (-len(path) % 4)
        index += struct.pack("<I", len(name)) + name
        index += struct.pack("<QQ16xI", len(data) - 112, len(content), 0)
        data += content
    struct.pack_into("<4s5IQQ", data, 0, b"GDPC", 4, 4, 8, 0, 2, 112, len(data))
    return data + index


class Packages(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "Breathing in the open.app"
        self.root.mkdir()

    def put(self, name, data):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        path.chmod(0o755)
        return path

    def bundle(self, platform):
        if platform == "macos":
            self.put("Contents/Info.plist", plistlib.dumps({"CFBundleExecutable": "Breathing Test"}))
            self.put("Contents/MacOS/Breathing Test", macho())
            self.put("Contents/MacOS/server", macho(fat64=True))
            self.put("Contents/Frameworks/libklient.dylib", macho(True))
            self.put("Contents/Resources/Breathing Test.pck", pck(platform))
        else:
            if platform == "windows":
                self.put("breathing.exe", pe())
                self.put("server.exe", pe())
                self.put("klient.dll", pe(True))
            else:
                self.put("breathing.x86_64", elf())
                self.put("server", elf(dynamic=True))
                self.put("libklient.so", elf(True))
            self.put("breathing.pck", pck(platform))

    def test_formats(self):
        for platform in ("linux", "windows", "macos"):
            with self.subTest(platform=platform):
                self.bundle(platform)
                errors = check.check(platform, self.root)
                if os.name == "posix" or platform == "windows":
                    self.assertEqual(errors, [])
                else:
                    self.assertEqual(len(errors), 1)
                    self.assertIn("Unix permissions", errors[0])

    def test_missing_and_cli_status(self):
        self.bundle("windows")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(check.main(["windows", str(self.root)]), 0)
        (self.root / "server.exe").unlink()
        (self.root / "breathing.pck").unlink()
        with contextlib.redirect_stderr(io.StringIO()) as stderr:
            self.assertEqual(check.main(["windows", str(self.root)]), 1)
        self.assertIn("server.exe", stderr.getvalue())
        self.assertIn("breathing.pck", stderr.getvalue())

    def failure(self, platform, name, data, part):
        self.put(name, data)
        messages = "\n".join(check.check(platform, self.root))
        self.assertIn(name, messages)
        self.assertIn(part, messages)

    def test_elf(self):
        self.bundle("linux")
        self.failure("linux", "server", elf(machine=183), "x86_64")
        self.failure("linux", "server", elf(True), "entry point")
        self.failure("linux", "server", elf()[:-10], "beyond the file")
        self.failure("linux", "libklient.so", elf(), "ELF type")

    @unittest.skipUnless(os.name == "posix", "tests Unix permissions")
    def test_owner_execute_bit(self):
        for platform, path in (("linux", "server"), ("macos", "Contents/MacOS/Breathing Test")):
            self.bundle(platform)
            (self.root / path).chmod(0o644)
            self.assertIn("execute bit", check.check(platform, self.root)[0])

    def test_pe(self):
        self.bundle("windows")
        self.failure("windows", "server.exe", pe(machine=0xAA64), "x86_64")
        self.failure("windows", "server.exe", pe(True), "EXE")
        self.failure("windows", "server.exe", pe()[:-100], "beyond the file")
        self.failure("windows", "klient.dll", pe(), "DLL")
        self.failure("windows", "breathing.exe", b"MZ", "truncated")

    def test_mach_requires_both_real_slices(self):
        self.bundle("macos")
        path = "Contents/MacOS/server"
        self.failure("macos", path, macho()[256:512], "universal")
        bad = macho()
        struct.pack_into("<I", bad, 516, 0x01000007)
        self.failure("macos", path, bad, "inner Mach-O")
        bad = macho()
        struct.pack_into(">II", bad, 28, 0x01000007, 3)
        bad[512:] = bad[256:512]
        self.failure("macos", path, bad, "both x86_64 and arm64")
        bad = macho()
        struct.pack_into(">I", bad, 36, 256)
        self.failure("macos", path, bad, "overlapping")
        self.failure("macos", path, macho()[:-1], "Mach-O range")
        self.failure("macos", path, macho(True), "Mach-O role")

    def test_plist(self):
        self.bundle("macos")
        self.failure("macos", "Contents/Info.plist", b"no plist", "Info.plist")
        self.failure("macos", "Contents/Info.plist",
                     plistlib.dumps({"CFBundleExecutable": "../outside"}), "CFBundleExecutable")

    def test_godot_metadata(self):
        self.bundle("windows")
        def bad(data, text):
            self.failure("windows", "breathing.pck", data, text)
        bad(b"GDPC", "truncated")
        bad(pck("windows")[:-1], "truncated")
        bad(pck("windows", omit="klient.gdextension"), "PCK is missing")
        bad(pck("windows", listing=b"res://other.gdextension"), "extension_list.cfg is missing")
        bad(pck("linux"), "release entry")
        bad(pck("windows").replace(b"gdext_rust_init", b"gdext_fake_init"), "entry_symbol")
        bad(pck("windows").replace(b"ECFG", b"DEMO"), "project.binary")
        bad(pck("windows").replace(b"GDPC", b"junk"), "Godot 4.8")

    @unittest.skipUnless(os.name == "posix", "requires symbolic links")
    def test_external_server_is_not_in_bundle(self):
        self.bundle("linux")
        path = self.root / "server"
        path.rename(self.root.parent / "server")
        path.symlink_to("../server")
        self.assertIn("leaves the package directory", check.check("linux", self.root)[0])


if __name__ == "__main__":
    unittest.main()
