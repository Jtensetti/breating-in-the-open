"""Unpack and test a local Mac build created by build_macos.py."""
import argparse
from contextlib import contextmanager, nullcontext
from concurrent.futures import ThreadPoolExecutor
import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time

import check
from build_macos import APP

# Older builds can ignore new flags. Check that the expected outcome was reached.
PROV = {
    "klient": (["klient"], 1205, "no stale invitations after logout"),
    "pace": (["pace", "tempo=2"], 8, "fully recovered on the road"),
    "origins": (["origins", "practice"], 39, "birthplace cannot move an existing character"),
    "arbete": (["arbete"], 22, "receipt and payment persisted"),
    "hav": (["hav", "harvest", "onward"], 6, "harvested rock removed from the world"),
    "lek": (["lek"], 9, "grass fire creates an updraught at the same spot"),
    "hearth": (["norr", "hearth"], 6, "crossed on fire alone while the grates were quiet"),
    "norr": (["norr"], 3, "glide to (91.0, 355.0, 158.0)"),
    "sal": (["resa", "tempo=2", "sal"], 20, "the pillar in Kharoven awoke"),
    "leth": (["resa", "tempo=2", "leth"], 27, "sold item still absent after another restart"),
}


ISLAND_ROUTES = {
    "school": [
        "no school clue on arrival", "read the school rail on foot",
        "the school and its clerk are still unknown", "the inscription survived away from the gate",
        "Mara remembers the receipt without giving an order",
        "a second traveller has no inherited evidence",
    ],
    "islander": [
        "all 180 islands have distinct names", "the worker offers an optional trade",
        "listening costs nothing", "the worker offers an optional trade",
        "one exchange at the displayed rate", "no pledge, job or bearing",
        "crossed the mill threshold", "reopened indoors with the traded goods",
        "left the same doorway on foot",
    ],
    "harbours": [
        "gained altitude on the wing", "landed without taking damage",
        "standing on the bridge above the spring", "reached the eastern bank",
    ],
}
EXPEDITIONS = {
    "school": (["islander", "school"], 6, ISLAND_ROUTES["school"][-1]),
    "islander": (["islander"], 9, ISLAND_ROUTES["islander"][-1]),
    "harbours": (["hav", "harbours"], 4, ISLAND_ROUTES["harbours"][-1]),
    "coast": (["coast", "tempo=4"], 12, "cold ground retires outside the active set"),
    "revisit": (["norr", "hearth", "revisit"], 9, "returned unpledged to the same bridge"),
    "south": (["hav", "south", "tempo=2"], 35, "Joby paid the same traveller"),
}
CREW = ["unpledged arrival at Old Kettle"]
for person, role in (("Iona Cole", "rim"), ("Bea Law", "haul"), ("Ren Shale", "strip"), ("Joss Vane", "sail")):
    CREW.extend((f"{person} · casting_{role}", f"{person} leaves the choice open"))
CREW.extend(("arrived on foot at The Bellfoundry", "all four visits and the yard on foot"))
WOOL = [
    "new reader at Crow’s Rest",
    "approach alone leaves the lamp dark",
    "one press reads the runner",
    "only local evidence in field notes",
    "no pledge or assignment",
    "a second look without a duplicate page",
    "the same reader keeps the light after restart",
]
CASES = {**PROV, **EXPEDITIONS,
         "crew": (["coast", "crew", "tempo=2"], len(CREW), CREW[-1]),
         "wool": (["wool"], len(WOOL), WOOL[-1])}
# Wall-clock ceilings, including process startup and world reloads.
# Acceleration changes only the number of fixed simulation steps per second.
LONG_LIMIT = 2700
TIMEOUT = {"wool": 150, "crew": 240, "coast": 2100, "leth": 1800, "sal": 1800}


def routes(args):
    if args.all:
        # Start long cases first. Keep three independent worlds at most.
        first = ["genomspelning", "coast", "leth", "sal", "south"]
        return first + [name for name in CASES if name not in first]
    if args.route:
        return [args.route]
    if args.bara_genomspelning:
        return ["genomspelning"]
    return list(EXPEDITIONS if args.expeditions else PROV)

# This route belongs to the test traveller. Players can choose another order.
RESMAL = (
    "choosing a people", "arrived at Old Kettle", "cleared The Bellfoundry",
    "cleared The Crucible of Kharoven", "cleared The Sea That Swallowed Heaven",
    "cleared The Court of Hollow Kings", "cleared The Mother of Thunder",
    "arrived at the smithy", "forged and equipped Plain Ward Armour",
    "forged and equipped Plain Ward Hammer", "forged and equipped Fine Ward Armour",
    "the Rift is open", "entered The Underfold", "cleared The Last Exhalation",
    "THE FIRST BREATH IS FREE.",
)


def hel_resa(logg):
    if re.search(r"ERROR:|FAILED|^\s*FAIL |lost connection|panicked", logg, re.M):
        return False
    if logg.splitlines().count("PLAYTHROUGH COMPLETE") != 1:
        return False
    fore = logg.split("PLAYTHROUGH COMPLETE", 1)[0]
    steg = re.findall(r"^\[ *[0-9]+ s\] (.+)$", fore, re.M)
    return (len(steg) >= len(RESMAL) and steg[-1].startswith(RESMAL[-1])
            and [rad for rad in steg if rad in RESMAL] == list(RESMAL[:-1]))


def godkant(namn, logg):
    _, minst, slut = CASES[namn]
    typ = {"wool": "WOOL", "crew": "CREW", "klient": "CLIENT", "pace": "PACE", "hav": "HAV", "arbete": "JOURNAL", "origins": "ORIGINS", "lek": "TOOLS", "norr": "NORTH", "hearth": "HEARTH",
           "coast": "COAST", "revisit": "HEARTH", "south": "DETOUR",
           "islander": "ISLANDER", "harbours": "HAV", "school": "SCHOOL"}.get(namn, "JOURNEY")
    resultat = re.findall(rf"^{typ} DONE: (\d+) of (\d+) checks$", logg, re.M)
    mandatory = {
        "klient": ["walk rebound", "walk forward using stick", "walk forward using keyboard",
                   "walk forward using remapped key"],
        "pace": ["unpledged arrival at Old Kettle", "walk steady speed", "jog steady speed",
                 "sprint steady speed", "sprint exhausts a fresh traveller", "held sprint slows to a jog",
                 "rest restores stamina gradually", "fully recovered on the road"],
        "lek": ["a fire teaches lift before meeting Orla", "the cooking fire lifts a wing before an ember is thrown"],
        "hearth": ["glide to (107.0, 324.0, 235.0)", "embers within reach at Reedwake",
                   "steady lift beside the pot", "gained altitude on the wing",
                   "landed without taking damage", slut],
    }
    if any(logg.splitlines().count("  ok  " + label) != 1 for label in mandatory.get(namn, [])):
        return False
    if namn == "pace":
        measures = re.findall(
            r"^\[ *[0-9]+ s\] PACE (walk|jog|sprint) ([0-9]+\.[0-9]+) km/h "
            r"over ([0-9]+\.[0-9]+) m in ([0-9]+\.[0-9]+) game s$", logg, re.M)
        if [row[0] for row in measures] != ["walk", "jog", "sprint"]:
            return False
        for (_, speed, metres, duration), target, window in zip(measures, [5, 9, 24], [6, 6, 2.5]):
            if (float(duration) < window or abs(float(speed) - target) >= target * 0.1
                    or abs(float(metres) * 3.6 / float(duration) - float(speed)) > 0.1):
                return False
    if namn == "arbete" and "  ok  a fresh local world starts in morning light" not in logg.splitlines():
        return False
    if namn in ("crew", "wool"):
        expected = CREW if namn == "crew" else WOOL
        labels = [line[6:] for line in logg.splitlines() if line.startswith("  ok  ")]
        if labels != expected or resultat != [(str(minst), str(minst))] or "lost connection" in logg:
            return False
    if namn in EXPEDITIONS:
        labels = [line[6:] for line in logg.splitlines() if line.startswith("  ok  ")]
        if len(labels) != minst or labels[-1] != slut or "lost connection" in logg:
            return False
        if namn in ISLAND_ROUTES:
            # Earlier archives recorded two fewer or four fewer islands. Accept their
            # original exact catalogue assertion when replaying them.
            if namn == "islander" and labels[0] in ("all 176 islands have distinct names", "all 178 islands have distinct names"):
                labels[0] = ISLAND_ROUTES[namn][0]
            if labels != ISLAND_ROUTES[namn] or resultat != [(str(minst), str(minst))]:
                return False
        elif namn == "coast":
            travel = re.findall(
                r"^COAST travel ([0-9]+\.[0-9]+) m in ([0-9]+\.[0-9]+) game s "
                r"and ([0-9]+\.[0-9]+) wall s over 86 legs$", logg, re.M)
            if len(travel) != 1:
                return False
            metres, simulated, wall = map(float, travel[0])
            if metres <= 5400 or simulated < metres / 6.7 or wall <= 0:
                return False
            ports = ["Greasewater", "Ladles", "Greasewater return"]
            if [x.removeprefix("arrived on foot at ") for x in labels if x.startswith("arrived on foot at ")] != ports:
                return False
            if (labels.count("same traveller and position after server restart") != 2 or
                    labels.count("no pledge or objective imposed on return") != 2 or
                    "resident client terrain stays local" not in labels or
                    "server samples include active and populated cells" not in labels or
                    "continuous road and both crossings of the district boundary" not in labels or
                    "unpledged arrival at Old Kettle" not in labels or "fell at " in logg):
                return False
        else:
            legs = 14 if namn == "south" else 2
            needed = (["inspected the right landmark"] * 2 + ["accepted the pie investigation",
                       "the table is only part of the story", "the roost explains the missing pie",
                       "no assignment before meeting Joby"] if namn == "south" else mandatory["hearth"][:3] +
                      [PROV["hearth"][2]])
            if sorted(labels[:-1]) != sorted(needed + ["gained altitude on the wing", "landed without taking damage"] * legs):
                return False
    if namn == "origins":
        # All four villages need a real solution. Only Old Kettle needs a cooked meal.
        required = {
            "arrival alone does not count": 4,
            "supper cooked at the village fire": 1,
            "the right change reaches the journal": 4,
            "resident settles the debt": 4,
            slut: 1,
        }
        lines = logg.splitlines()
        if any(lines.count("  ok  " + label) != count for label, count in required.items()):
            return False
    return (len(resultat) == 1 and int(resultat[0][0]) == int(resultat[0][1]) >= minst
            and "  ok  " + slut in logg
            and not re.search(r"ERROR:|FAILED|^\s*FAIL |panicked|lost connection", logg, re.M))


def langkorning(kommando, katalog, env, starttid=45, maxtid=LONG_LIMIT):
    """A fixed random seed can make two long tests share a local server port."""
    import fcntl
    las = katalog.parent.parent / "veyr-genomspelning.lock"
    with las.open("a") as fil:
        try:
            fcntl.flock(fil, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise ValueError("Another playthrough is running. Run one long journey at a time.") from exc
        with subprocess.Popen(kommando, cwd=katalog, env=env, text=True,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT) as barn:
            try:
                try:
                    logg, _ = barn.communicate(timeout=starttid)
                except subprocess.TimeoutExpired:
                    if not any(katalog.rglob("min.varld")):
                        raise ValueError("The playthrough started no world of its own. Check for a port conflict.")
                    logg, _ = barn.communicate(timeout=maxtid - starttid)
            finally:
                if barn.poll() is None:
                    barn.kill()
                    barn.wait()
            return subprocess.CompletedProcess(kommando, barn.returncode, logg)


@contextmanager
def client_probe():
    """Both the legacy and current client probes claim loopback port 19555."""
    import fcntl
    with (Path(tempfile.gettempdir()) / "veyr-client-19555.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def kor(program, hem, namn):
    katalog = hem / namn
    katalog.mkdir()
    env = dict(os.environ, HOME=str(katalog), CFFIXED_USER_HOME=str(katalog))
    hela = namn == "genomspelning"
    argument = [namn, "tempo=4"] if hela else CASES[namn][0]
    kommando = [program, "--headless", "--audio-driver", "Dummy", "--", *argument]
    began = time.monotonic()
    if hela:
        svar = langkorning(kommando, katalog, env)
    else:
        with client_probe() if namn == "klient" else nullcontext():
            svar = subprocess.run(kommando, cwd=katalog, env=env, text=True, timeout=TIMEOUT.get(namn, 1200),
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    logg = svar.stdout
    print(f"\n--- {namn} ({time.monotonic() - began:.1f} wall s) ---\n{logg}", flush=True)
    profil = any(katalog.rglob("min.varld"))
    if not profil:
        print(f"{namn} did not create its own save file.", file=sys.stderr)
    return svar.returncode == 0 and profil and (hel_resa(logg) if hela else godkant(namn, logg))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arkiv", metavar="archive", type=Path, help="A local Veyr-Stage-2-macOS.zip. This runs the game.")
    parser.add_argument("--parallellt", action="store_true", help="Run tests in parallel.")
    route = parser.add_mutually_exclusive_group()
    route.add_argument("--all", action="store_true", help="Run the default tests, expeditions and entire four-pillar journey.")
    route.add_argument("--route", choices=[*CASES, "genomspelning"], help="Run one named route with its usual checks.")
    route.add_argument("--expeditions", action="store_true", help="Run the coast, return flights, trade, indoor save and spring crossing with fresh saves.")
    route.add_argument("--bara-genomspelning", action="store_true", help="Run only the complete four-pillar journey at four times speed.")
    args = parser.parse_args()
    if sys.platform != "darwin":
        parser.error("This test requires macOS.")
    with tempfile.TemporaryDirectory(prefix="veyr-prov-") as temp:
        rot = Path(temp).resolve()
        app = rot / "paket" / APP
        print("SHA256", hashlib.sha256(args.arkiv.read_bytes()).hexdigest(), flush=True)
        subprocess.run(["ditto", "-x", "-k", args.arkiv, app.parent], check=True)
        subprocess.run(["codesign", "--verify", "--deep", "--strict", app], check=True)
        fel = check.check("macos", app)
        if fel:
            raise ValueError("\n".join(fel))
        program = app / "Contents" / "MacOS" / check.mac_name(app)
        with ThreadPoolExecutor(max_workers=3 if args.parallellt else 1) as pool:
            jobb = {n: pool.submit(kor, program, rot, n) for n in routes(args)}
            utfall = {n: task.result() for n, task in jobb.items()}
        for n, ok in utfall.items():
            print(n, "OK" if ok else "FAIL")
        return 0 if all(utfall.values()) else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        sys.exit(f"Package test failed. {exc}")
