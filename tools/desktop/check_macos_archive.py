"""Verify a local Veyr Mac ZIP against this checkout without starting the game."""
import argparse
import hashlib
from pathlib import Path
import plistlib
import shutil
import stat
import subprocess
import sys
import tempfile
import zipfile
import zlib
from xml.parsers.expat import ExpatError

import build_macos as mac
import check
from check import require

CLIENT = mac.APP[:-4]
CONTENTS = f"{mac.APP}/Contents/"
RESOURCES = "Resources/"
HEADINGS = {
    "HELP.md": "# Your first flight",
    "SERVER.md": "# Host your own world",
    "CREDITS.md": "# Sources and licences",
}
# Bounds for the current local export, including the universal Godot executable.
LIMIT = 1024 * 1024 * 1024


def documents(folder):
    folder.mkdir()
    mac.include_docs(mac.ROOT, folder)
    for name, heading in HEADINGS.items():
        require((folder / name).read_text(encoding="utf-8-sig").startswith(heading + "\n"),
                f"expected English {name} in this checkout")
    for font in ("Caladea", "Inter"):
        path = folder / "licenses" / (font + ".txt")
        require("OFL-1.1" in path.read_text(encoding="utf-8"), f"missing licence for {font}")
    return {RESOURCES + p.relative_to(folder).as_posix(): p for p in folder.rglob("*") if p.is_file()}


def unpack(archive, root, docs):
    # Only the builder's exact payload may enter the isolated copy. No paths
    # or permissions from the ZIP are passed to an external unpacking tool.
    names = {"Info.plist", "PkgInfo", "_CodeSignature/CodeResources",
             f"MacOS/{CLIENT}", "MacOS/server", f"Frameworks/{mac.LIB}",
             f"Resources/{CLIENT}.pck", "Resources/icon.icns", "Resources/PrivacyInfo.xcprivacy", *docs}
    files = {CONTENTS + path for path in names}
    dirs = {str(d) + "/" for path in files for d in Path(path).parents if d != Path(".")}
    pending = set(files)
    seen = set()
    require(sum(i.file_size for i in archive.infolist()) <= LIMIT, "oversized Mac payload")
    for info in archive.infolist():
        path = info.orig_filename
        require(path not in seen and path in (dirs if info.is_dir() else files),
                f"unexpected or duplicate archive path {path!r}")
        seen.add(path)
        mode = info.external_attr >> 16
        require(info.create_system == 3 and not mode & 0o7000 and mode & stat.S_IRUSR,
                f"invalid Unix permissions for {path!r}")
        if info.is_dir():
            require(stat.S_ISDIR(mode) and mode & stat.S_IXUSR and not info.file_size,
                    f"invalid directory {path!r}")
            continue
        require(stat.S_ISREG(mode) and info.file_size > 0, f"expected non-empty file {path!r}")
        pending.remove(path)
        dest = root / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        with archive.open(info) as src, dest.open("xb") as out:
            shutil.copyfileobj(src, out, length=1024 * 1024)
            require(out.tell() == info.file_size, f"incomplete entry {path!r}")
        dest.chmod(mode & 0o777)
    require(not pending, "missing " + ", ".join(sorted(pending)))


def inspect_bundle(app, docs):
    contents = app / "Contents"
    errors = check.check("macos", app, startup=True)
    require(not errors, "\n".join(errors))
    info = plistlib.loads((contents / "Info.plist").read_bytes())
    for key, value in (("CFBundleExecutable", CLIENT), ("CFBundleIdentifier", "local.veyr.breathing"),
                       ("CFBundlePackageType", "APPL"), ("CFBundleIconFile", "icon.icns"),
                       ("CFBundleSupportedPlatforms", ["MacOSX"])):
        require(info.get(key) == value, f"incorrect {key} in Info.plist")
    require((contents / "PkgInfo").read_bytes().startswith(b"APPL"), "invalid PkgInfo")
    with (contents / "Resources/icon.icns").open("rb") as icon:
        require(icon.read(4) == b"icns", "invalid Mac icon")
    privacy = plistlib.loads((contents / "Resources/PrivacyInfo.xcprivacy").read_bytes())
    require(isinstance(privacy, dict) and privacy.get("NSPrivacyTracking") is False,
            "unexpected Mac privacy declaration")
    for name, reference in docs.items():
        require((contents / name).read_bytes() == reference.read_bytes(),
                f"{name} differs from the checked-out source")
    # Verify both architectures and nested code. Ad hoc signing establishes
    # consistency, not publisher identity. Never invoke any bundled executable.
    subprocess.run(["/usr/bin/codesign", "--verify", "--deep", "--strict", "--all-architectures", app],
                   check=True)


def verify(path, expected=None):
    require(sys.platform == "darwin", "macOS is required for strict signature verification")
    with tempfile.TemporaryDirectory(prefix="veyr-inspect-") as temp:
        root = Path(temp).resolve()
        docs = documents(root / "reference")
        # Inspect exactly the bytes fingerprinted, even in a synced folder.
        digest = hashlib.sha256()
        with tempfile.TemporaryFile(dir=temp) as snapshot, path.open("rb") as source:
            while chunk := source.read(1024 * 1024):
                require(snapshot.tell() + len(chunk) <= LIMIT, "oversized Mac ZIP")
                digest.update(chunk)
                snapshot.write(chunk)
            actual = digest.hexdigest()
            print("SHA256", actual, flush=True)
            require(expected is None or expected.lower() == actual, "archive SHA-256 mismatch")
            require(snapshot.tell() >= 22, "truncated ZIP")
            snapshot.seek(-22, 2)
            require(snapshot.read(4) == b"PK\x05\x06", "damaged ZIP ending or unexpected trailer")
            with zipfile.ZipFile(snapshot) as archive:
                unpack(archive, root, docs)
        inspect_bundle(root / mac.APP, docs)
        return actual


def main(args=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--sha256", help="Require a previously recorded SHA-256 digest.")
    options = parser.parse_args(args)
    try:
        verify(options.archive, options.sha256)
    except (OSError, ValueError, RuntimeError, EOFError, zipfile.BadZipFile, zlib.error,
            plistlib.InvalidFileException, ExpatError, subprocess.SubprocessError) as exc:
        print("ERROR", exc or type(exc).__name__, file=sys.stderr)
        return 1
    print("OK macOS ZIP · universal client, server, GDExtension, startup assets, English guides, "
          "credits, licences and signature. Game not launched.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
