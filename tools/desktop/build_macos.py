"""Lokalt Mac-prov. All Godot-redigering sker i en kopia av spel/."""
import argparse
import configparser
import os
import platform
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

import check

ROOT = Path(__file__).resolve().parents[2]
APP = "Breathing in the open.app"
LIB = "libklient.dylib"
TARGETS = ("x86_64-apple-darwin", "aarch64-apple-darwin")
PRESET = """
[preset.{i}]
name="LocalMac"
platform="macOS"
runnable=false
advanced_options=false
dedicated_server=false
custom_features=""
export_filter="all_resources"
include_filter=""
exclude_filter=""
export_path=""
script_export_mode=2

[preset.{i}.options]
binary_format/architecture="universal"
application/bundle_identifier="local.veyr.breathing"
codesign/codesign=0
notarization/notarization=0
texture_format/s3tc_bptc=true
texture_format/etc2_astc=true
"""


def prepare_project(source, dest):
    """Kopiera rena källor. Behåll ursprungliga profiler och libraries-poster."""
    def ignore(path, names):
        if Path(path) == source:
            return {".godot", ".git"}
        if Path(path) == source / "bin":
            return {"libklient.so", "klient.dll", LIB}
        return set()

    shutil.copytree(source, dest, ignore=ignore)
    presets = dest / "export_presets.cfg"
    preset_text = presets.read_text(encoding="utf-8")
    indexes = [int(i) for i in re.findall(r"(?m)^\[preset\.(\d+)\]\s*$", preset_text)]
    if not indexes or 'name="LocalMac"' in preset_text:
        raise ValueError("Granska export_presets.cfg innan en ny LocalMac-profil läggs till.")
    presets.write_text(preset_text.rstrip() + "\n" + PRESET.format(i=max(indexes) + 1), encoding="utf-8")

    extension = dest / "klient.gdextension"
    cfg = configparser.ConfigParser(interpolation=None)
    cfg.optionxform = str
    cfg.read_string(extension.read_text(encoding="utf-8"))
    expected = {f"macos.{mode}": f'"res://bin/{LIB}"' for mode in ("debug", "release")}
    if not cfg.has_section("libraries"):
        raise ValueError("Saknar [libraries] i klient.gdextension.")
    current = {k: v for k, v in cfg["libraries"].items() if k.startswith("macos.")}
    if current and current != expected:
        raise ValueError("Granska [libraries] i klient.gdextension. Avbryter för att undvika dubbla Mac-val.")
    cfg["libraries"].update(expected)
    with extension.open("w", encoding="utf-8") as file:
        cfg.write(file)

    (dest / "bin").mkdir(exist_ok=True)
    (dest / ".godot").mkdir()
    (dest / ".godot/extension_list.cfg").write_text("res://klient.gdextension\n", encoding="utf-8")


def publish(folder, build_root):
    # Ta en ledig mapp atomärt, även om två lokala försök avslutas samtidigt.
    number = 1
    while True:
        target = build_root / ("macos" if number == 1 else f"macos-{number}")
        try:
            target.mkdir()
        except FileExistsError:
            number += 1
            continue
        shutil.move(str(folder), str(target / APP))
        return target / APP


def include_docs(root, resources):
    """Samma dokument som i bygg.sh, i appens signerade resurskatalog."""
    for path in (root / "CREDITS.md", root / "docs/SERVER.md", root / "docs/HJALP.md",
                 *sorted(root.glob("LICENSE*"))):
        if not path.is_dir():
            shutil.copy2(path, resources / path.name)
    shutil.copytree(root / "licenser", resources / "licenser")


def run_editor(*command):
    # Godot kan returnera 0 trots att ett GDExtension-bibliotek inte laddades.
    print("+", *command, flush=True)
    result = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True, errors="replace")
    print(result.stdout)
    if result.returncode or "ERROR:" in result.stdout:
        raise ValueError("Godot rapporterade fel vid import eller export. Se loggen ovan.")


def build(godot):
    if sys.platform != "darwin":
        raise ValueError("Bygget kräver macOS. Inga byggsteg har körts.")
    for tool in (godot, "cargo", "lipo", "codesign", "ditto"):
        if not shutil.which(tool):
            raise ValueError(f"Saknar verktyget {tool}. Se tools/desktop/README.md.")
    version = subprocess.check_output([godot, "--version"], text=True).strip()
    if not re.match(r"^4\.8(?:\.|$)", version):
        raise ValueError(f"Godot 4.8 krävs. Hittade {version}.")

    def run(*command):
        print("+", *command, flush=True)
        subprocess.run(command, cwd=ROOT, check=True)

    out = ROOT / "build"
    if out.is_symlink():
        raise ValueError("Använd en vanlig build-mapp för att hålla bygget skilt från källorna.")
    out.mkdir(exist_ok=True)
    # Bygg signaturen utanför synkade dokumentmappar som kan sätta FinderInfo.
    with tempfile.TemporaryDirectory(prefix="veyr-mac-") as temp:
        work = Path(temp).resolve()
        project = work / "spel"
        prepare_project(ROOT / "spel", project)
        release = []
        for target in TARGETS:
            native = {"arm64": "aarch64", "x86_64": "x86_64"}.get(platform.machine())
            flags = [] if target == f"{native}-apple-darwin" else ["--target", target]
            run("cargo", "build", "--frozen", "--release", *flags,
                "--target-dir", ROOT / "target", "-p", "klient", "-p", "server")
            release.append(ROOT / "target" / (target if flags else "") / "release")

        def universal(name, dest):
            run("lipo", "-create", *(path / name for path in release), "-output", dest)

        def sign(path):
            run("codesign", "--force", "--sign", "-", "--timestamp=none", path)

        dylib = project / "bin" / LIB
        universal(LIB, dylib)
        sign(dylib)  # Importen laddar tillägget redan i Godots editor.
        app = work / APP
        editor = (godot, "--headless", "--path", project)
        run_editor(*editor, "--import")
        run_editor(*editor, "--export-release", "LocalMac", app)

        contents = app / "Contents"
        client = contents / "MacOS" / check.mac_name(app)
        server = contents / "MacOS/server"
        library = contents / "Frameworks" / LIB
        if not client.is_file():
            raise ValueError(f"Godot skapade ingen klient på {client}.")
        library.parent.mkdir(exist_ok=True)
        if not library.exists():
            shutil.copy2(dylib, library)
        universal("server", server)
        for binary in (client, server):
            binary.chmod(binary.stat().st_mode | 0o755)
        include_docs(ROOT, contents / "Resources")
        sign(library)
        sign(server)
        sign(app)
        run("codesign", "--verify", "--deep", "--strict", "--verbose=2", app)
        errors = check.check("macos", app)
        if errors:
            raise ValueError("\n".join(errors))
        # Dokumentmappar på Mac kan sätta FinderInfo direkt efter en flytt.
        # Behåll därför en kontrollerad arkivkopia av det signerade paketet.
        archive = work / "Veyr-Etapp-2-macOS.zip"
        run("ditto", "-c", "-k", "--norsrc", "--noextattr", "--keepParent", app, archive)
        unpack = work / "unpacked"
        run("ditto", "-x", "-k", archive, unpack)
        run("codesign", "--verify", "--deep", "--strict", unpack / APP)
        errors = check.check("macos", unpack / APP)
        if errors:
            raise ValueError("\n".join(errors))
        saved = publish(app, out)
        print("Verifierat arkiv", shutil.move(str(archive), str(saved.parent / archive.name)))
        return saved


def main(args=None):
    parser = argparse.ArgumentParser(description="Bygg ett lokalt ad hoc-signerat Mac-prov.")
    parser.add_argument("--godot", default=os.environ.get("GODOT") or "godot",
                        help="Godot 4.8-programmet, alternativt miljövariabeln GODOT")
    options = parser.parse_args(args)
    try:
        # Gör en relativ sökväg oberoende av verktygens arbetskatalog.
        path = shutil.which(options.godot)
        app = build(str(Path(path).absolute()) if path else options.godot)
    except (OSError, ValueError, configparser.Error, subprocess.CalledProcessError) as exc:
        print("FEL", exc, file=sys.stderr)
        return 1
    print("Lokalt paket", app)
    print("Arkivets signatur och struktur kontrollerade. Startprova separat.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
