#!/usr/bin/env python3
"""Check C. The game must impose no fixed limit on players in a world.

Scan for potential limits. Every match needs a documented reason. New,
unclassified matches fail this check.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
MAIN = ROOT / "server/src/main.rs"
ALIAS = '"--limit" => "--tak"'
PARSE = 'tak: arg("--tak").and_then(|s| s.parse().ok()),'
CLI_REASONS = {
    ALIAS: "The English flag maps to the existing owner-selected limit without assigning a default.",
    PARSE: "The owner must supply a value. An omitted or invalid value leaves the limit unset.",
    "[--limit N]": "Server help lists the optional owner setting.",
    "[--tak N]": "Legacy server help lists the same optional owner setting.",
}
REASONS = {
    "MAX_RORELSER": "Movement records per packet. Remaining records travel in subsequent packets.",
    "lankar.len() > 20_000": "Flood protection for pending logins, separate from active players.",
    "self.val.tak": "The world owner can opt into a limit. It is off by default.",
    "tak: Option<u32>": "The server stores the owner's limit as an optional value.",
    "val.tak.is_some_and": "The server checks the player count only when the owner sets a limit.",
    "let tak = MAX_RORELSER": "Movement records per packet.",
    "prio.": "Select the highest-priority characters for each packet.",
    # Projectile and stop fields made the Moln declaration longer. Check the same
    # particle budget even when the type name falls outside the context window.
    "VecDeque<(Kast, f32)>, pub p: Vec<P>, pub s: Slump, pub tak: usize": "Client particle pool and projectile trails.",
    "p: vec![], s: Slump(3), tak: 3500": "Initial particle budget in Moln.",
    "Moln {": "On-screen particles.",
    "self.tak": "On-screen particles and models.",
    "Grupp {": "On-screen models.",
    "buf: Vec<f32>, tak": "On-screen models.",
    "iter().filter(|p| p.agare": "Number of wind pillars a faction holds.",
    "assert!": "Test assertion.",
    "n_full": "Message for the owner's optional limit.",
    "grupper": "Party size, up to 16.",
    "v.len() < max": "Party size inside a dungeon or raid.",
    "v.len() >= 16": "Party size.",
}
PATTERNS = [
    r"\bMAX_[A-Z]+", r"\bmax_?(spelare|players|klienter|clients|antal)", r"\btak\b", r"--limit\b",
    r"(spelare|klienter|lankar|kar|inne|noder|baser|klaner|grupper\[&g\])\.len\(\) *(>=?|<=?) *[\w_]{2,}",
    r"v\.len\(\) (>=|<) (16|max)", r"\.count\(\) >= ",
]


def reviewed(path, code, match, context):
    # A CLI spelling must never exempt a second, unrelated match nearby.
    if path == MAIN:
        return any(span.start() <= match.start() and match.end() <= span.end()
                   for literal in CLI_REASONS for span in re.finditer(re.escape(literal), code))
    return match.group() != "--limit" and any(key in context for key in REASONS)


errors = matches = 0
for path in sorted([*ROOT.glob("server/src/*.rs"), *ROOT.glob("karna/src/*.rs"),
                    *ROOT.glob("klient/src/*.rs"), *ROOT.glob("spel/skript/*.gd")]):
    if path.name in ("robot.rs", "prov.rs"):
        continue
    for number, line in enumerate(path.read_text().splitlines(), 1):
        code = line.split("//")[0]
        for pattern in PATTERNS:
            for match in re.finditer(pattern, code):
                matches += 1
                context = code[max(0, match.start() - 60):match.end() + 60]
                if not reviewed(path, code, match, context):
                    errors += 1
                    print(f"ERROR {path.relative_to(ROOT)}:{number}: {context.strip()}")

coordinator = (ROOT / "server/src/hjarta.rs").read_text()
main = MAIN.read_text()
if "tak: Option<u32>" not in coordinator or PARSE not in main or ALIAS not in main:
    errors += 1
    print("ERROR Could not verify that --limit and --tak share the same optional setting.")
print(f"{matches} sites reviewed, {errors} unclassified limits")
sys.exit(bool(errors))
