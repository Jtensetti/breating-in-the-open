"""Läs lokala exporter utan att exekvera dem. Se README.md för avgränsningar."""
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
    """Små läsningar även när klienten eller resurspaketet är stort."""

    def __init__(self, stream):
        self.stream = stream
        self.size = os.fstat(stream.fileno()).st_size

    def read(self, offset, length):
        require(0 <= offset <= self.size - length, f"avklippt fil eller ogiltig position {offset}")
        self.stream.seek(offset)
        data = self.stream.read(length)
        require(len(data) == length, "avbruten läsning")
        return data

    def fields(self, offset, fmt):
        return struct.unpack(fmt, self.read(offset, struct.calcsize(fmt)))


def elf(f, library):
    ident, kind, cpu, version, entry, table, _, _, size, stride, count = f.fields(0, "<16sHHIQQQIHHH")
    require(ident[:7] == b"\x7fELF\x02\x01\x01" and version == 1 and size == 64,
            "förväntade ELF64, little-endian")
    require(cpu == 62, f"förväntade x86_64, ELF-maskin {cpu}")
    require(kind == 3 if library else kind in (2, 3) and entry != 0,
            "fel ELF-typ eller saknad startadress")
    require(stride == 56 and 64 <= table and table + count * stride <= f.size,
            "ogiltig ELF-programtabell")
    code = False
    for i in range(count):
        tag, flags, offset, addr, _, length = f.fields(table + i * stride, "<IIQQQQ")
        require(offset + length <= f.size, "ELF-segment utanför filen")
        require(not (library and tag == 3), "GDExtension är en körfil med ELF-tolk")
        if tag == 1 and flags & 1 and length and (library or addr <= entry < addr + length):
            code = True
    require(code, "hittade inget körbart ELF-segment för rollen")


def pe(f, library):
    require(f.read(0, 2) == b"MZ", "saknar MZ-huvud")
    (start,) = f.fields(60, "<I")
    require(start >= 64 and f.read(start, 4) == b"PE\0\0", "ogiltigt PE-huvud")
    cpu, count, size, flags = f.fields(start + 4, "<HH12xHH")
    require(cpu == 0x8664, f"förväntade x86_64, PE-maskin {cpu:#x}")
    require(flags & 2 and bool(flags & 0x2000) == library, "fel roll, kontrollera EXE och DLL")
    opt = start + 24
    magic, entry = f.fields(opt, "<H14xI")
    require(magic == 0x20B and size >= 112, "förväntade PE32+")
    table = opt + size
    require(1 <= count <= 96 and table + 40 * count <= f.size, "ogiltig PE-sektionstabell")
    code = False
    for i in range(count):
        addr, length, offset, flags = f.fields(table + i * 40 + 12, "<III12xI")
        require(offset + length <= f.size, "PE-sektion utanför filen")
        if flags & 0x20000000 and length and (library or 0 < entry and addr <= entry < addr + length):
            code = True
    require(code, "hittade ingen körbar PE-sektion för rollen")


def macho(f, library):
    # Både den yttre tabellen och respektive Mach-O-huvud måste stämma.
    formats = {0xCAFEBABE: (">", "IIIII"), 0xCAFEBABF: (">", "IIQQII"),
               0xBEBAFECA: ("<", "IIIII"), 0xBFBAFECA: ("<", "IIQQII")}
    (magic,) = f.fields(0, ">I")
    require(magic in formats, "förväntade universell Mach-O med x86_64 och arm64")
    order, record = formats[magic]
    (count,) = f.fields(4, order + "I")
    stride = struct.calcsize(order + record)
    require(2 <= count <= 64, "ogiltigt antal Mach-O-arkitekturer")
    ranges = []
    found = set()
    for i in range(count):
        cpu, sub, start, size, align, *_ = f.fields(8 + i * stride, order + record)
        end = start + size
        require(align <= 31 and not start % (1 << align) and start >= 8 + count * stride
                and size >= 32 and end <= f.size, "ogiltigt Mach-O-intervall")
        require(all(end <= a or b <= start for a, b in ranges), "överlappande Mach-O-intervall")
        ranges.append((start, end))
        magic, actual, subtype, kind, commands, length = f.fields(start, "<6I")
        require(magic == 0xFEEDFACF and actual == cpu and sub == subtype,
                "inre Mach-O-huvud och arkitekturtabell stämmer inte")
        require(kind == (6 if library else 2), "fel Mach-O-roll, kontrollera dylib och program")
        require(0 < commands <= 65536 and 32 + length <= size, "ogiltig Mach-O-kommandotabell")
        p = start + 32
        code = False
        for _ in range(commands):
            require(p + 8 <= start + 32 + length, "avklippt Mach-O-kommando")
            cmd, n = f.fields(p, "<II")
            require(n >= 8 and p + n <= start + 32 + length, "ogiltig Mach-O-kommandolängd")
            if cmd == 0x19:  # LC_SEGMENT_64
                require(n >= 72, "avklippt Mach-O-segment")
                offset, amount, protection = f.fields(p + 40, "<QQ4xI")
                require(offset + amount <= size, "Mach-O-segment utanför sin arkitektur")
                code |= bool(protection & 4 and amount)
            p += n
        require(code and p == start + 32 + length, "saknar giltigt körbart Mach-O-segment")
        found.add((cpu, sub & 0xFFFFFF))
    require({(0x01000007, 3), (0x0100000C, 0)} <= found, "kräver både x86_64 och arm64")


def pck(f, platform, library):
    magic, fmt, major, minor, _, flags, base, index = f.fields(0, "<4s5IQQ")
    require((magic, fmt, major, minor) == (b"GDPC", 4, 4, 8), "förväntade Godot 4.8, PCK-format 4")
    require(flags == 2, "kräver separat okrypterad PCK med relativa offset")
    require(112 <= base < index < f.size, "ogiltig PCK-katalogposition")
    (count,) = f.fields(index, "<I")
    require(0 < count <= (f.size - index - 4) // 44, "ogiltigt antal PCK-poster")
    config = "klient.gdextension"
    listing = ".godot/extension_list.cfg"
    needed = {config, listing, "project.binary"}
    data = {}
    pos = index + 4
    for _ in range(count):
        (n,) = f.fields(pos, "<I")
        require(0 < n <= 4096 and not n % 4, "ogiltig PCK-sökvägslängd")
        name = f.read(pos + 4, n).rstrip(b"\0").decode()
        offset, size, entry_flags = f.fields(pos + 4 + n, "<QQ16xI")
        pos += 40 + n
        require(base + offset + size <= index, f"PCK-post utanför datadelen, {name!r}")
        if name in needed:
            require(name not in data and not entry_flags and size, f"ogiltig PCK-post, {name!r}")
            if name == "project.binary":
                require(size >= 8 and f.read(base + offset, 4) == b"ECFG", "ogiltig project.binary")
                data[name] = ""
            else:
                require(size <= 65536, f"för stor konfigurationsfil, {name!r}")
                data[name] = f.read(base + offset, size).decode("utf-8-sig")
    missing = needed - data.keys()
    require(not missing, "PCK saknar " + ", ".join(sorted(missing)))
    require("res://" + config in data[listing].splitlines(), f"{listing} saknar {config}")
    cfg = configparser.ConfigParser(interpolation=None)
    cfg.optionxform = str
    cfg.read_string(data[config])
    require(cfg.get("configuration", "entry_symbol", fallback="") == '"gdext_rust_init"',
            "fel entry_symbol i klient.gdextension")
    expected = f'"res://bin/{library}"'
    for arch in (("x86_64", "arm64") if platform == "macos" else ("x86_64",)):
        names = [f"{platform}.release.{arch}"]
        if platform == "macos":
            names.append("macos.release")
        require(any(cfg.get("libraries", name, fallback="") == expected for name in names),
                f"klient.gdextension saknar rätt releaseval för {platform}/{arch} och {library}")


# Paketmappens namn, inte res://-sökvägen inuti projektet.
PROFILES = {
    "linux": (elf, "breathing.x86_64", "server", "libklient.so", "breathing.pck"),
    "windows": (pe, "breathing.exe", "server.exe", "klient.dll", "breathing.pck"),
    "macos": (macho, None, "Contents/MacOS/server", "Contents/Frameworks/libklient.dylib", None),
}


def package_file(root, name):
    path = root / name
    require(path.resolve().is_relative_to(root), "sökvägen lämnar paketmappen")
    info = path.stat()
    require(stat.S_ISREG(info.st_mode) and info.st_size > 0, "kräver en vanlig fil med innehåll")
    return path


def mac_name(root):
    path = package_file(root, "Contents/Info.plist")
    require(path.stat().st_size <= 1024 * 1024, "Info.plist är större än 1 MiB")
    obj = plistlib.loads(path.read_bytes())
    name = obj.get("CFBundleExecutable") if isinstance(obj, dict) else None
    require(isinstance(name, str) and name.strip() and name not in (".", "..", "server")
            and not any(c in name for c in "/\\:\0"), "ogiltigt CFBundleExecutable")
    return name


def check(platform, root):
    root = Path(root).resolve()
    if not root.is_dir():
        return [f"{root} är ingen paketmapp"]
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
        errors.append("Unix-rättigheter måste kontrolleras på Linux eller macOS")
    for role, name in (("klient", client), ("server", server), ("GDExtension", library), ("PCK", pack)):
        if name is None:
            continue
        try:
            path = package_file(root, name)
            if platform != "windows" and role in ("klient", "server"):
                require(path.stat().st_mode & stat.S_IXUSR, "ägaren saknar körbit")
            with path.open("rb") as stream:
                if role == "PCK":
                    pck(File(stream), platform, Path(library).name)
                else:
                    inspect(File(stream), role == "GDExtension")
        except (OSError, ValueError, configparser.Error, RuntimeError) as exc:
            errors.append(f"{role} {name} – {exc}")
    return errors


def main(args=None):
    parser = argparse.ArgumentParser(description="Kontrollera ett lokalt, uppackat skrivbordspaket.")
    parser.add_argument("platform", choices=PROFILES)
    parser.add_argument("package", type=Path, help="paketmapp, för macOS själva .app-mappen")
    options = parser.parse_args(args)
    try:
        problems = check(options.platform, options.package)
    except (OSError, RuntimeError) as exc:
        problems = [str(exc)]
    if problems:
        for problem in problems:
            print("FEL", problem, file=sys.stderr)
        return 1
    print("OK", options.platform, "– klient, server, GDExtension och PCK. Ingen körning eller uppladdning.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
