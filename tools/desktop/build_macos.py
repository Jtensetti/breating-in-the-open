"""Build a local Mac test package. All Godot edits happen in a copy of spel/."""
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
    """Copy clean sources and preserve the original presets and library entries."""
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
        raise ValueError("Review export_presets.cfg before adding a new LocalMac preset.")
    presets.write_text(preset_text.rstrip() + "\n" + PRESET.format(i=max(indexes) + 1), encoding="utf-8")

    extension = dest / "klient.gdextension"
    cfg = configparser.ConfigParser(interpolation=None)
    cfg.optionxform = str
    cfg.read_string(extension.read_text(encoding="utf-8"))
    expected = {f"macos.{mode}": f'"res://bin/{LIB}"' for mode in ("debug", "release")}
    if not cfg.has_section("libraries"):
        raise ValueError("Missing [libraries] section in klient.gdextension.")
    current = {k: v for k, v in cfg["libraries"].items() if k.startswith("macos.")}
    if current and current != expected:
        raise ValueError("Review [libraries] in klient.gdextension. Stopping to avoid duplicate Mac entries.")
    cfg["libraries"].update(expected)
    with extension.open("w", encoding="utf-8") as file:
        cfg.write(file)

    (dest / "bin").mkdir(exist_ok=True)
    (dest / ".godot").mkdir()
    (dest / ".godot/extension_list.cfg").write_text("res://klient.gdextension\n", encoding="utf-8")


def publish(folder, build_root):
    # Claim an unused directory atomically even if two local builds finish together.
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
    """Include the same documents as bygg.sh in the app's signed resources directory."""
    for path in (root / "CREDITS.md", root / "docs/SERVER.md", root / "docs/HJALP.md",
                 *sorted(root.glob("LICENSE*"))):
        if not path.is_dir():
            shutil.copy2(path, resources / ("HELP.md" if path.name == "HJALP.md" else path.name))
    shutil.copytree(root / "licenser", resources / "licenses")


def run_editor(*command):
    # Godot can exit with status 0 even if a GDExtension library failed to load.
    print("+", *command, flush=True)
    result = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True, errors="replace")
    print(result.stdout)
    if result.returncode or "ERROR:" in result.stdout:
        raise ValueError("Godot reported errors during import or export. See the log above.")


def build(godot):
    if sys.platform != "darwin":
        raise ValueError("This build requires macOS. No build steps have run.")
    for tool in (godot, "cargo", "lipo", "codesign", "ditto"):
        if not shutil.which(tool):
            raise ValueError(f"Could not find {tool}. See tools/desktop/README.md.")
    version = subprocess.check_output([godot, "--version"], text=True).strip()
    if not re.match(r"^4\.8(?:\.|$)", version):
        raise ValueError(f"Godot 4.8 is required. Found {version}.")

    def run(*command):
        print("+", *command, flush=True)
        subprocess.run(command, cwd=ROOT, check=True)

    out = ROOT / "build"
    if out.is_symlink():
        raise ValueError("Use a regular build directory to keep the build separate from the source files.")
    out.mkdir(exist_ok=True)
    # Sign outside synced document folders that may set FinderInfo.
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
        sign(dylib)  # The Godot editor loads the extension during import.
        app = work / APP
        editor = (godot, "--headless", "--path", project)
        run_editor(*editor, "--import")
        run_editor(*editor, "--export-release", "LocalMac", app)

        contents = app / "Contents"
        client = contents / "MacOS" / check.mac_name(app)
        server = contents / "MacOS/server"
        library = contents / "Frameworks" / LIB
        if not client.is_file():
            raise ValueError(f"Godot did not create a client at {client}.")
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
        # Mac document folders can set FinderInfo immediately after a move.
        # Keep a verified archive of the signed bundle.
        archive = work / "Veyr-Stage-2-macOS.zip"
        run("ditto", "-c", "-k", "--norsrc", "--noextattr", "--keepParent", app, archive)
        unpack = work / "unpacked"
        run("ditto", "-x", "-k", archive, unpack)
        run("codesign", "--verify", "--deep", "--strict", unpack / APP)
        errors = check.check("macos", unpack / APP)
        if errors:
            raise ValueError("\n".join(errors))
        saved = publish(app, out)
        print("Verified archive", shutil.move(str(archive), str(saved.parent / archive.name)))
        return saved


def main(args=None):
    parser = argparse.ArgumentParser(description="Build an ad hoc signed Mac package for local testing.")
    parser.add_argument("--godot", default=os.environ.get("GODOT") or "godot",
                        help="Path to the Godot 4.8 executable. Defaults to the GODOT environment variable or godot.")
    options = parser.parse_args(args)
    try:
        # Resolve a relative path before changing the working directory for build tools.
        path = shutil.which(options.godot)
        app = build(str(Path(path).absolute()) if path else options.godot)
    except (OSError, ValueError, configparser.Error, subprocess.CalledProcessError) as exc:
        print("ERROR", exc, file=sys.stderr)
        return 1
    print("Local bundle", app)
    print("Archive signature and structure verified. Test startup separately.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
