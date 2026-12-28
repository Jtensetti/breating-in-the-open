"""Copy a closed Veyr profile between private directories on a local Mac or Linux disk."""
import argparse
from contextlib import closing, contextmanager, nullcontext
import hashlib
import os
from pathlib import Path
import re
import sqlite3
import stat
import sys
import tempfile


WORLD = "min.varld"
PLAYER = "nyckel.txt"
SETTINGS = "installningar.cfg"
LOCK = WORLD + ".las"
MANIFEST = "VEYR.sha256"
# Archive names deliberately can't be mistaken for a playable profile.
FILES = {PLAYER: "player.bin", SETTINGS: "settings.cfg", WORLD: "world.sqlite"}
SIDECARS = ("-wal", "-shm", "-journal")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def fingerprint(info):
    require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, "Expected a regular file with no other links.")
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


def reader(path):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    return os.fdopen(fd, "rb")


@contextmanager
def closed_world(path):
    # The server holds an exclusive File::try_lock on this file for its lifetime.
    import fcntl
    if not os.path.lexists(path):
        yield
        require(not os.path.lexists(path), "World opened during snapshot.")
        return
    before = fingerprint(path.lstat())
    with reader(path) as lock:
        require(before == fingerprint(os.fstat(lock.fileno())), "World lock changed.")
        try:
            fcntl.flock(lock, fcntl.LOCK_SH | fcntl.LOCK_NB)
        except BlockingIOError:
            raise ValueError("Close the game and server before taking a snapshot.") from None
        yield
        require(before == fingerprint(path.lstat()), "World lock changed during snapshot.")


def inventory(root, restore):
    world = FILES[WORLD] if restore else WORLD
    require(not any(os.path.lexists(root / (world + s)) for s in SIDECARS),
            "SQLite sidecars present. Let the server recover and close normally. Do not delete them.")
    names = list(FILES.values() if restore else FILES)
    settings = FILES[SETTINGS] if restore else SETTINGS
    if not os.path.lexists(root / settings):
        names.remove(settings)
    if restore:
        names.append(MANIFEST)
        require({p.name for p in root.iterdir()} == set(names), "Unexpected snapshot contents.")
    return {name: fingerprint((root / name).lstat()) for name in names}


def copy_file(source, dest, expected):
    digest = hashlib.sha256()
    with reader(source) as src:
        require(fingerprint(os.fstat(src.fileno())) == expected, "Source file changed.")
        with dest.open("xb") as out:
            os.fchmod(out.fileno(), 0o600)
            for block in iter(lambda: src.read(1024 * 1024), b""):
                digest.update(block)
                out.write(block)
            require(out.tell() == expected[2], "Source length changed.")
            out.flush()
            os.fsync(out.fileno())
    check = hashlib.sha256()
    with dest.open("rb") as staged:
        for block in iter(lambda: staged.read(1024 * 1024), b""):
            check.update(block)
    require(check.digest() == digest.digest(), "Staged copy differs from the original.")
    return digest.hexdigest()


def validate(world, identity):
    # Only open the staged copy. No migrations, writes or recovery on the original.
    require(identity.stat().st_size == 32 and re.fullmatch(b"[a-f0-9]{32}", identity.read_bytes()),
            "Expected a Veyr desktop identity.")
    uri = world.as_uri() + "?mode=ro&immutable=1"
    with closing(sqlite3.connect(uri, uri=True)) as db:
        db.execute("PRAGMA trusted_schema=OFF")
        require(db.execute("PRAGMA integrity_check").fetchall() == [("ok",)], "Damaged world database.")
        tables = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        require({"kar", "kv", "op", "bok", "saldo"} <= tables, "Unknown world format.")
        owner = hashlib.sha256(identity.read_bytes()).hexdigest()
        require(db.execute("SELECT 1 FROM kar WHERE nyckel=? LIMIT 1", (owner,)).fetchone(),
                "The saved identity has no character in this world.")


def transfer(action, source, destination):
    require(os.name == "posix", "This tool requires a local Mac or Linux filesystem.")
    require(action in ("snapshot", "restore"), "Unknown action.")
    restore = action == "restore"
    require(source.is_dir() and not source.is_symlink(), "Choose a regular source directory.")
    source = source.resolve(strict=True)
    require(not os.path.lexists(destination), "The destination must be a NEW directory.")
    parent = destination.parent.resolve(strict=True)
    require(parent.is_dir() and not destination.parent.is_symlink(), "Choose a real parent directory.")
    require(not any(p.samefile(source) for p in (parent, *parent.parents)),
            "The destination must be outside the source.")
    destination = parent / destination.name
    with tempfile.TemporaryDirectory(prefix=".veyr-", dir=parent) as tmp:
        stage = Path(tmp)
        with nullcontext() if restore else closed_world(source / LOCK):
            initial = inventory(source, restore)
            manifest = "Veyr offline world v1\n"
            outputs = []
            for name, archive in FILES.items():
                src, dst = (archive, name) if restore else (name, archive)
                if src not in initial:
                    continue
                digest = copy_file(source / src, stage / dst, initial[src])
                manifest += f"{digest}  {archive}\n"
                outputs.append(dst)
            if restore:
                with reader(source / MANIFEST) as f:
                    require(f.read(1024) == manifest.encode(), "Snapshot checksum or manifest mismatch.")
            else:
                with (stage / MANIFEST).open("xb") as f:
                    os.fchmod(f.fileno(), 0o600)
                    f.write(manifest.encode())
                    f.flush()
                    os.fsync(f.fileno())
                outputs.append(MANIFEST)
            require(inventory(source, restore) == initial, "Source changed while copying.")
        validate(stage / (WORLD if restore else FILES[WORLD]), stage / (PLAYER if restore else FILES[PLAYER]))
        # Reserve a fresh directory, then link verified files without replacement.
        # Publish the world or snapshot manifest last. Never remove a preexisting path.
        destination.mkdir(mode=0o700)
        created = []
        try:
            for name in outputs:
                os.link(stage / name, destination / name)
                created.append(name)
        except BaseException:
            for name in reversed(created):
                if (destination / name).samefile(stage / name):
                    (destination / name).unlink()
            destination.rmdir()
            raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("snapshot", "restore"))
    parser.add_argument("source", type=Path, help="Closed game profile or trusted private snapshot")
    parser.add_argument("destination", type=Path, help="New directory outside the source")
    args = parser.parse_args()
    try:
        transfer(args.action, args.source, args.destination)
    except (OSError, sqlite3.Error, ValueError) as exc:
        sys.exit(f"Offline {args.action} failed. {exc}")
    print("Verified offline copy created. Keep it private. It contains the player identity.")


if __name__ == "__main__":
    main()
