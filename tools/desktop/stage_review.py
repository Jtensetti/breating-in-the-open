"""List route evidence on one Mac build. Never starts the game or certifies a stage."""
import argparse
import hashlib
from pathlib import Path
import re

from prova_macos import CASES, godkant, hel_resa

# ETAPPER 2, in order. A related route can cover part of more than one
# milestone. Remaining server, rendered and unprompted checks stay explicit.
REVIEW = (
    ("Home villages", ("origins",), "Read the trades from the street"),
    ("Detour", ("south", "school"), "Choose a fork without a bearing"),
    ("Larger map", ("coast",), "Twelve ports and active cell counts"),
    ("Sky routes", ("harbours", "revisit", "islander"), "Recover from a missed landing"),
    ("People", ("crew", "arbete"), "Revisit on a second profile"),
    ("Optional work", ("arbete",), "Restart, old save and duplicate hand-in"),
    ("First region", ("genomspelning", "leth"), "Group journey and trade"),
    ("Lasting change", ("islander", "arbete"), "New arrival after a shared repair"),
    ("Game feel", ("pace",), "Free exploration, frames and return frame times"),
)


def checked_route(digest, log):
    """Accept one complete --route invocation including the process and save verdict."""
    hashes = re.findall(r"^SHA256 (.*)$", log, re.M)
    if hashes != [digest]:
        raise ValueError("Missing, mixed or different archive digest")
    starts = list(re.finditer(r"^--- (\w+) \((\d+\.\d+) wall s\) ---$", log, re.M))
    if len(starts) != 1:
        raise ValueError("Expected one route per log")
    route, seconds = starts[0].groups()
    if route not in CASES and route != "genomspelning":
        raise ValueError("Unknown route")
    body = log[starts[0].end():].rstrip()
    verdicts = re.findall(r"^(\w+) (OK|FAIL)$", body, re.M)
    if verdicts != [(route, "OK")] or not body.endswith("\n" + route + " OK"):
        raise ValueError(f"{route} has no unique successful exit and save check")
    valid = hel_resa(body) if route == "genomspelning" else godkant(route, body)
    if not valid:
        raise ValueError(f"{route} failed its original gameplay checks")
    return route, float(seconds)


def report(digest, logs):
    evidence = {}
    for log in logs:
        name, wall = checked_route(digest, log)
        if name in evidence:
            raise ValueError(f"Duplicate route {name}")
        evidence[name] = wall
    lines = [f"SHA256 {digest}", "Headless routes on this archive only. All milestones require review."]
    for name in sorted(evidence):
        lines.append(f"  {name}  {evidence[name]:.1f} wall s")
    for n, (goal, probes, review) in enumerate(REVIEW, 1):
        missing = [key for key in probes if key not in evidence]
        pending = ", ".join(missing) or "none"
        lines.append(f"{n}  {goal}  |  Missing routes = {pending}  |  {review}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("logs", nargs="+", type=Path)
    args = parser.parse_args()
    digest = hashlib.sha256(args.archive.read_bytes()).hexdigest()
    try:
        print(report(digest, (path.read_text(encoding="utf-8") for path in args.logs)))
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
