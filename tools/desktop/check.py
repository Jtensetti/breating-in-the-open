"""Inspect local exports without running them. See README.md for limitations."""
import argparse
import configparser
import os
from pathlib import Path
import plistlib
import stat
import struct
import sys
from xml.parsers.expat import ExpatError


def require(condition, message):
    if not condition:
        raise ValueError(message)


class File:
    """Read small chunks even from large client binaries or resource packs."""

    def __init__(self, stream):
        self.stream = stream
        self.size = os.fstat(stream.fileno()).st_size

    def read(self, offset, length):
        require(0 <= offset <= self.size - length, f"truncated file or invalid offset {offset}")
        self.stream.seek(offset)
        data = self.stream.read(length)
        require(len(data) == length, "incomplete read")
        return data

    def fields(self, offset, fmt):
        return struct.unpack(fmt, self.read(offset, struct.calcsize(fmt)))


def elf(f, library):
    ident, kind, cpu, version, entry, table, _, _, size, stride, count = f.fields(0, "<16sHHIQQQIHHH")
    require(ident[:7] == b"\x7fELF\x02\x01\x01" and version == 1 and size == 64,
            "expected little-endian ELF64")
    require(cpu == 62, f"expected x86_64, found ELF machine {cpu}")
    require(kind == 3 if library else kind in (2, 3) and entry != 0,
            "incorrect ELF type or missing entry point")
    require(stride == 56 and 64 <= table and table + count * stride <= f.size,
            "invalid ELF program header table")
    code = False
    for i in range(count):
        tag, flags, offset, addr, _, length = f.fields(table + i * stride, "<IIQQQQ")
        require(offset + length <= f.size, "ELF segment extends beyond the file")
        require(not (library and tag == 3), "GDExtension is an executable with an ELF interpreter")
        if tag == 1 and flags & 1 and length and (library or addr <= entry < addr + length):
            code = True
    require(code, "no executable ELF segment for the specified role")


def pe(f, library):
    require(f.read(0, 2) == b"MZ", "missing MZ header")
    (start,) = f.fields(60, "<I")
    require(start >= 64 and f.read(start, 4) == b"PE\0\0", "invalid PE header")
    cpu, count, size, flags = f.fields(start + 4, "<HH12xHH")
    require(cpu == 0x8664, f"expected x86_64, found PE machine {cpu:#x}")
    require(flags & 2 and bool(flags & 0x2000) == library, "incorrect binary role, check the EXE and DLL")
    opt = start + 24
    magic, entry = f.fields(opt, "<H14xI")
    require(magic == 0x20B and size >= 112, "expected PE32+")
    table = opt + size
    require(1 <= count <= 96 and table + 40 * count <= f.size, "invalid PE section table")
    code = False
    for i in range(count):
        addr, length, offset, flags = f.fields(table + i * 40 + 12, "<III12xI")
        require(offset + length <= f.size, "PE section extends beyond the file")
        if flags & 0x20000000 and length and (library or 0 < entry and addr <= entry < addr + length):
            code = True
    require(code, "no executable PE section for the specified role")


def macho(f, library):
    # Check both the outer architecture table and each Mach-O header.
    formats = {0xCAFEBABE: (">", "IIIII"), 0xCAFEBABF: (">", "IIQQII"),
               0xBEBAFECA: ("<", "IIIII"), 0xBFBAFECA: ("<", "IIQQII")}
    (magic,) = f.fields(0, ">I")
    require(magic in formats, "expected a universal Mach-O with x86_64 and arm64")
    order, record = formats[magic]
    (count,) = f.fields(4, order + "I")
    stride = struct.calcsize(order + record)
    require(2 <= count <= 64, "invalid Mach-O architecture count")
    ranges = []
    found = set()
    for i in range(count):
        cpu, sub, start, size, align, *_ = f.fields(8 + i * stride, order + record)
        end = start + size
        require(align <= 31 and not start % (1 << align) and start >= 8 + count * stride
                and size >= 32 and end <= f.size, "invalid Mach-O range")
        require(all(end <= a or b <= start for a, b in ranges), "overlapping Mach-O ranges")
        ranges.append((start, end))
        magic, actual, subtype, kind, commands, length = f.fields(start, "<6I")
        require(magic == 0xFEEDFACF and actual == cpu and sub == subtype,
                "inner Mach-O header disagrees with the architecture table")
        require(kind == (6 if library else 2), "incorrect Mach-O role, check the dylib and executable")
        require(0 < commands <= 65536 and 32 + length <= size, "invalid Mach-O load command table")
        p = start + 32
        code = False
        for _ in range(commands):
            require(p + 8 <= start + 32 + length, "truncated Mach-O load command")
            cmd, n = f.fields(p, "<II")
            require(n >= 8 and p + n <= start + 32 + length, "invalid Mach-O load command length")
            if cmd == 0x19:  # LC_SEGMENT_64
                require(n >= 72, "truncated Mach-O segment")
                offset, amount, protection = f.fields(p + 40, "<QQ4xI")
                require(offset + amount <= size, "Mach-O segment extends beyond its architecture slice")
                code |= bool(protection & 4 and amount)
            p += n
        require(code and p == start + 32 + length, "missing valid executable Mach-O segment")
        found.add((cpu, sub & 0xFFFFFF))
    require({(0x01000007, 3), (0x0100000C, 0)} <= found, "both x86_64 and arm64 are required")


AUTOLOADS = ("Text", "Val", "Ljud")
STARTUP_SCRIPTS = {f"skript/{name.lower()}.gdc" for name in (*AUTOLOADS, "huvud", "hud", "menyer")}


def startup_scene(data):
    """Godot 4.8 ECFG has a count followed by length-prefixed key/value pairs."""
    count, = struct.unpack_from("<I", data, 4)
    offset = 8

    def item():
        nonlocal offset
        require(offset + 4 <= len(data), "truncated project.binary setting")
        size, = struct.unpack_from("<I", data, offset)
        offset += 4 + size
        require(offset <= len(data), "invalid project.binary setting length")
        return data[offset - size:offset]

    scenes = []
    services = {}
    for name in AUTOLOADS:
        path = f"*res://skript/{name.lower()}.gd".encode()
        # Godot Variant type 4 is String, padded to four bytes.
        services[f"autoload/{name}".encode()] = struct.pack("<II", 4, len(path)) + path + b"\0" * (-len(path) % 4)
    seen = set()
    for _ in range(count):
        key, value = item(), item()
        if key == b"application/run/main_scene":
            scenes.append(value)
        if key in services:
            require(key not in seen and value == services[key], f"incorrect or duplicate {key.decode()} in project.binary")
            seen.add(key)
    path = b"res://huvud.tscn"
    # Variant type 4 is String. This particular path has no padding.
    require(offset == len(data) and scenes == [struct.pack("<II", 4, len(path)) + path],
            "project.binary must identify exactly one Veyr main scene")
    missing = services.keys() - seen
    require(not missing, "project.binary is missing " + ", ".join(k.decode() for k in sorted(missing)))


def pck(f, platform, library, *, startup=False):
    magic, fmt, major, minor, _, flags, base, index = f.fields(0, "<4s5IQQ")
    require((magic, fmt, major, minor) == (b"GDPC", 4, 4, 8), "expected Godot 4.8, PCK format 4")
    require(flags == 2, "requires a separate unencrypted PCK with relative offsets")
    require(112 <= base < index < f.size, "invalid PCK directory offset")
    (count,) = f.fields(index, "<I")
    require(0 < count <= (f.size - index - 4) // 44, "invalid PCK entry count")
    config = "klient.gdextension"
    listing = ".godot/extension_list.cfg"
    needed = {config, listing, "project.binary"}
    data = {}
    if startup:
        needed.add("huvud.tscn.remap")
        needed.update(path[:-1] + ".remap" for path in STARTUP_SCRIPTS)
    targets = set()
    pos = index + 4
    for _ in range(count):
        (n,) = f.fields(pos, "<I")
        require(0 < n <= 4096 and not n % 4, "invalid PCK path length")
        name = f.read(pos + 4, n).rstrip(b"\0").decode()
        offset, size, entry_flags = f.fields(pos + 4 + n, "<QQ16xI")
        pos += 40 + n
        require(base + offset + size <= index, f"PCK entry outside the data section, {name!r}")
        if startup and (name.endswith("-huvud.scn") or name in STARTUP_SCRIPTS):
            signature = b"RSRC" if name.endswith(".scn") else b"GDSC"
            require(name not in targets and not entry_flags and size > 4
                    and f.read(base + offset, 4) == signature, f"invalid startup asset, {name!r}")
            targets.add(name)
        if name in needed:
            require(name not in data and not entry_flags and size, f"invalid PCK entry, {name!r}")
            if name == "project.binary":
                require(size >= 8 and f.read(base + offset, 4) == b"ECFG", "invalid project.binary")
                if startup:
                    require(size <= 1024 * 1024, "oversized project.binary")
                    startup_scene(f.read(base + offset, size))
                data[name] = ""
            else:
                require(size <= 65536, f"configuration file too large, {name!r}")
                data[name] = f.read(base + offset, size).decode("utf-8-sig")
    missing = needed - data.keys()
    require(not missing, "PCK is missing " + ", ".join(sorted(missing)))
    if startup:
        missing = STARTUP_SCRIPTS - targets
        require(not missing, "PCK is missing " + ", ".join(sorted(missing)))
        for path in sorted(name for name in needed if name.endswith(".remap")):
            remap = configparser.ConfigParser(interpolation=None)
            remap.read_string(data[path], source=path)
            target = remap.get("remap", "path", fallback="")
            if path == "huvud.tscn.remap":
                valid = any(name.endswith("-huvud.scn") and target == f'"res://{name}"' for name in targets)
            else:
                valid = target == f'"res://{path.removesuffix(".remap")}c"'
            require(valid,
                    f"missing or incorrect startup target in {path}")
    require("res://" + config in data[listing].splitlines(), f"{listing} is missing {config}")
    cfg = configparser.ConfigParser(interpolation=None)
    cfg.optionxform = str
    cfg.read_string(data[config])
    require(cfg.get("configuration", "entry_symbol", fallback="") == '"gdext_rust_init"',
            "incorrect entry_symbol in klient.gdextension")
    expected = f'"res://bin/{library}"'
    for arch in (("x86_64", "arm64") if platform == "macos" else ("x86_64",)):
        names = [f"{platform}.release.{arch}"]
        if platform == "macos":
            names.append("macos.release")
        require(any(cfg.get("libraries", name, fallback="") == expected for name in names),
                f"klient.gdextension is missing the correct release entry for {platform}/{arch} and {library}")


# Use package directory names here. The project uses separate res:// paths.
PROFILES = {
    "linux": (elf, "breathing.x86_64", "server", "libklient.so", "breathing.pck"),
    "windows": (pe, "breathing.exe", "server.exe", "klient.dll", "breathing.pck"),
    "macos": (macho, None, "Contents/MacOS/server", "Contents/Frameworks/libklient.dylib", None),
}


def package_file(root, name):
    path = root / name
    require(path.resolve().is_relative_to(root), "path leaves the package directory")
    info = path.stat()
    require(stat.S_ISREG(info.st_mode) and info.st_size > 0, "expected a non-empty regular file")
    return path


def mac_name(root):
    path = package_file(root, "Contents/Info.plist")
    require(path.stat().st_size <= 1024 * 1024, "Info.plist exceeds 1 MiB")
    obj = plistlib.loads(path.read_bytes())
    name = obj.get("CFBundleExecutable") if isinstance(obj, dict) else None
    require(isinstance(name, str) and name.strip() and name not in (".", "..", "server")
            and not any(c in name for c in "/\\:\0"), "invalid CFBundleExecutable")
    return name


def check(platform, root, *, startup=False):
    root = Path(root).resolve()
    if not root.is_dir():
        return [f"{root} is not a package directory"]
    inspect, client, server, library, pack = PROFILES[platform]
    errors = []
    if platform == "macos":
        try:
            name = mac_name(root)
            client = f"Contents/MacOS/{name}"
            pack = f"Contents/Resources/{name}.pck"
        except (OSError, ValueError, plistlib.InvalidFileException, ExpatError, RuntimeError) as exc:
            errors.append(f"Contents/Info.plist – {exc or type(exc).__name__}")
    if platform != "windows" and os.name != "posix":
        errors.append("Unix permissions must be checked on Linux or macOS")
    for role, name in (("client", client), ("server", server), ("GDExtension", library), ("PCK", pack)):
        if name is None:
            continue
        try:
            path = package_file(root, name)
            if platform != "windows" and role in ("client", "server"):
                require(path.stat().st_mode & stat.S_IXUSR, "owner execute bit is missing")
            with path.open("rb") as stream:
                if role == "PCK":
                    pck(File(stream), platform, Path(library).name, startup=startup)
                else:
                    inspect(File(stream), role == "GDExtension")
        except (OSError, ValueError, configparser.Error, RuntimeError) as exc:
            errors.append(f"{role} {name} – {exc}")
    return errors


def main(args=None):
    parser = argparse.ArgumentParser(description="Check a local unpacked desktop package.")
    parser.add_argument("platform", choices=PROFILES)
    parser.add_argument("package", type=Path, help="Package directory. For macOS, supply the .app directory itself.")
    options = parser.parse_args(args)
    try:
        problems = check(options.platform, options.package)
    except (OSError, RuntimeError) as exc:
        problems = [str(exc)]
    if problems:
        for problem in problems:
            print("ERROR", problem, file=sys.stderr)
        return 1
    print("OK", options.platform, "– client, server, GDExtension and PCK. Nothing was run or uploaded.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
