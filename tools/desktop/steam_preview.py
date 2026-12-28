"""Write local SteamPipe preview definitions only. No SDK, network or credentials."""
import argparse
from pathlib import Path
import re
import sys

import check
import offline_world

# A detached profile fragment can carry the identity even without a database.
PRIVATE = {name.casefold() for name in (
    *offline_world.FILES, *offline_world.FILES.values(), offline_world.MANIFEST,
)}


def render(root, app, depot_ids):
    if set(depot_ids) != set(check.PROFILES):
        raise ValueError("Specify one depot per platform.")
    if not all(re.fullmatch(r"[1-9][0-9]*", s) for s in (app, *depot_ids.values())):
        raise ValueError("Use numeric IDs.")
    if len(set(depot_ids.values())) != 3:
        raise ValueError("The three depots must have distinct IDs.")
    root = root.resolve()
    if any(c in str(root) for c in '"\n\r\t'):
        raise ValueError("Invalid path for VDF output.")
    routes = []
    scripts = {}
    for platform, depot in depot_ids.items():
        folder = root / platform
        package = folder / "Breathing in the open.app" if platform == "macos" else folder
        if folder.is_symlink() or package.is_symlink():
            raise ValueError(f"{folder} must contain the actual package.")
        errors = check.check(platform, package)
        if errors:
            raise ValueError(platform + " – " + ", ".join(errors))
        for p in folder.rglob("*"):
            if (p.is_symlink() or p.name.startswith(".") or p.name.casefold() in PRIVATE or
                    p.suffix.lower() in {".varld", ".log", ".key", ".sqlite", ".pem", ".db",
                                         ".varld-wal", ".varld-shm", ".varld-journal", ".las", ".traveller"}):
                raise ValueError(f"Review the contents first. Found {p.relative_to(root)}.")
        if platform == "macos" and set(folder.iterdir()) != {package}:
            raise ValueError("Use a macos directory containing only the app.")
        name = f"depot_{platform}.vdf"
        routes.append(f'        "{depot}" "{name}"')
        scripts[name] = f'''"DepotBuild"
{{
    "DepotID" "{depot}"
    "ContentRoot" "{folder.as_posix()}"
    "FileMapping"
    {{
        "LocalPath" "*"
        "DepotPath" "."
        "Recursive" "1"
    }}
}}
'''
    scripts["preview.vdf"] = f'''"AppBuild"
{{
    "AppID" "{app}"
    "Desc" "Veyr desktop layout preview"
    "Preview" "1"
    "ContentRoot" "{root.as_posix()}"
    "BuildOutput" "output"
    "Depots"
    {{
{chr(10).join(routes)}
    }}
}}
'''
    return scripts


def main():
    parser = argparse.ArgumentParser(description="Create local VDF files for preview.")
    parser.add_argument("build", type=Path, help="Root containing linux/, windows/ and macos/")
    parser.add_argument("dest", type=Path, help="New directory for the VDF files")
    parser.add_argument("--app", required=True)
    for platform in check.PROFILES:
        parser.add_argument("--" + platform, required=True, help="DepotID")
    args = parser.parse_args()
    try:
        if any(args.dest.resolve().is_relative_to((args.build / p).resolve()) for p in check.PROFILES):
            raise ValueError("Place the preview outside the package directories.")
        files = render(args.build, args.app, {p: getattr(args, p) for p in check.PROFILES})
        args.dest.mkdir(parents=True, exist_ok=False)
        (args.dest / "output").mkdir()
        for name, content in files.items():
            (args.dest / name).write_bytes(content.encode("utf-8"))
    except (OSError, ValueError, RuntimeError) as exc:
        print("ERROR", exc, file=sys.stderr)
        return 1
    print(args.dest / "preview.vdf", "· Local definitions only. Nothing was sent to Steam.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
