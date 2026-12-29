#!/usr/bin/env python3
"""Check English game copy, island stories, format arguments, controls and server messages."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STRING = r'"((?:[^"\\]|\\.)*)"'
# These markers catch common untranslated phrases. Editorial review is still needed.
SWEDISH = re.compile(r"[åäö]|\b(?:och|eller|inte|finns|vandrare|saknas|uppdrag|tillbaka|avsluta|spela|inget|ingen)\b", re.I)
TOKEN = re.compile(r"%%|%[ds]|\{\w+\}")
errors = []


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def extract(pattern, source, description):
    match = re.search(pattern, source, re.S)
    if not match:
        raise ValueError(f"Missing or malformed {description}")
    return match[1]


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            errors.append(f"Duplicate key {key!r}")
        result[key] = value
    return result


def english(place, value):
    if not isinstance(value, str) or not value.strip():
        errors.append(f"{place} needs a non-empty English string")
    elif SWEDISH.search(value):
        errors.append(f"{place} may contain untranslated text {value!r}")


def check_table():
    text = read("spel/skript/text.gd")
    # T is a flat GDScript dictionary of string literals with an optional trailing comma.
    block = re.search(r"^const T\s*:=\s*(\{.*?^\})", text, re.M | re.S)
    if not block:
        raise ValueError("Missing or malformed English dictionary T")
    labels = json.loads(re.sub(r",\s*}$", "}", block[1]), object_pairs_hook=unique)
    formats = json.loads(read("tools/text-formats.json"), object_pairs_hook=unique)
    bindings = read("spel/skript/val.gd")
    actions = json.loads(extract(r"const HANDLINGAR := (\[.*?\])", bindings, "action list"))
    for key, value in labels.items():
        english(key, value)
        if not isinstance(value, str):
            continue
        tokens = [token for token in TOKEN.findall(value) if token != "%%"]
        if re.search(r"[%{}]", TOKEN.sub("", value)):
            errors.append(f"{key} has a malformed placeholder or unescaped percent sign")
        if tokens != formats.get(key, []):
            errors.append(f"{key} expects {formats.get(key, [])}, found {tokens}")
        for token in tokens:
            if token.startswith("{") and token[1:-1] not in actions:
                errors.append(f"{key} uses an unknown control {token}")
    for value in re.findall(STRING, text[:block.start()]):
        english("Place name", value)
    if len(labels) < 409:
        errors.append("The English dictionary has fewer than 409 labels")
    return labels, set(formats) | {"a_" + action for action in actions}


def client_keys():
    keys = set()
    for path in sorted((ROOT / "spel/skript").rglob("*.gd")):
        for i, line in enumerate(read(path).splitlines(), 1):
            code = line.partition("#")[0]
            keys.update(re.findall(r'Text\.t\(\s*"(\w+)"', code))
            keys.update(re.findall(r'Text\.t\("\w+" if [^"]+? else "(\w+)"', code))
            for choices in re.findall(r'Text\.t\(\s*\[([^]]+)\]', code):
                keys.update(re.findall(r'"(\w+)"', choices))
            if path.name == "text.gd":
                keys.update(re.findall(r'\bt\(\s*"(\w+)"', code))
                continue
            for value in re.findall(STRING, code):
                if re.search("[åäöÅÄÖ]", value) or re.search(r"[A-Za-z]{3,} [a-z]{2,} [a-z]{2,}", value):
                    errors.append(f"{path.name}:{i} move game text to text.gd {value!r}")
    # Generated keys and labels passed through arrays rather than literal t() calls.
    for prefix, count in {"el": 5, "zon": 5, "rad": 10, "verktyg": 6, "folk": 4,
                          "sjal": 4, "landing": 5, "ledare": 6, "tal_ledare": 6, "tal_folk": 15}.items():
        keys.update(f"{prefix}_{i}" for i in range(count))
    keys.update("skriv_namn name_length name_space name_symbols name_letter".split())
    keys.update(f"hamta_{i}" for i in range(1, 5))
    keys.update(f"kalla_{i}" for i in range(1, 6))
    keys.update("k_" + name for name in "Nara Folk Grupp Klan Varlden Viska".split())
    keys.update("ar_pagar ar_klara du_far du_ger fientliga vaksamma allierade vila".split())
    keys.update("g_broms g_slapp g_lucka g_lossa_lina g_kliv_av g_ga_in o_slapp o_fanga o_hall".split())
    keys.update("drakt vapen importera tillverka grupp klan handel folken".split())
    keys.update("volym musik kanslighet vand_y grafik sikt helskarm vsync textstorlek mindre_rorelse".split())
    keys.update("rorelseoskarpa farger vaxla_spring vaxla_parera visa_natlage visa_rad pa av".split())
    return keys


def rust(path):
    # External test modules can be declared before the first production item.
    source = re.sub(r"(?m)^[ \t]*#\[cfg\(test\)\]\s*mod\s+\w+\s*;", "", read(path))
    return source.partition("#[cfg(test)]")[0]


def server_keys():
    server = "\n".join(rust(path) for path in sorted((ROOT / "server/src").rglob("*.rs"))
                       if path.name not in {"robot.rs", "prov.rs", "verktygsprov.rs"})
    keys = {"n_" + reason for reason in re.findall(
        r'(?:nej!|Nej|Err|ok_or)\(\s*"(\w+)"', server)}
    keys.update("n_" + reason for reason in re.findall(r'\.map_err\(\|_\|\s*"(\w+)"', server))
    keys.update(re.findall(r'nyckel:\s*"(\w+)"', server))
    for expression in re.findall(r'\.sag(?:_alla)?\(([^;]*?),\s*&\[', server):
        keys.update(re.findall(r'"(\w+)"', expression))
    keys.update(re.findall(r'\.meddela\([^,]+,\s*"(\w+)"', server))
    keys.update(re.findall(r'"(casting_\w+)"', rust("server/src/innehall/roads.rs")))
    prompts = rust("klient/src/lib.rs") + rust("karna/src/back.rs") + rust("karna/src/varld.rs")
    keys.update("g_" + k for k in re.findall(r'prova\(d,\s*"(\w+)"', prompts))
    keys.update(re.findall(r'"((?:order|g)_\w+)"', server + prompts))
    keys.update(re.findall(r'"@(\w+)"', server + rust("karna/src/uppdrag.rs")))
    for name in re.findall(STRING, rust("server/src/innehall.rs")):
        if name:
            english("Server name", name)
            if " " in name:
                errors.append(f"Expected a single name or title key, found {name!r}")
    return keys


def check_names():
    pairs = []
    for path in ["karna/src/data.rs", "karna/src/varld.rs", "karna/src/instans.rs"]:
        source = rust(path)
        # Exclude only the empty Def template, never a concrete entity.
        source = re.sub(r"^const T: Def = .*?$", "", source, flags=re.M)
        pairs.extend(re.findall(r'(?:namn|folk|name):\s*\[\s*' + STRING + r'\s*,\s*' + STRING, source))
    data = rust("karna/src/data.rs")
    roles = extract(r"const INRIKTNING:.*?=\s*\[(.*?)\];", data, "role table")
    pairs.extend(re.findall(r'\[\s*' + STRING + r'\s*,\s*' + STRING, roles))
    for first, second in pairs:
        english("Legacy name", first)
        english("Display name", second)
        if first != second:
            errors.append(f"Legacy slots disagree on {first!r} and {second!r}")
    if len(pairs) < 57:
        errors.append("Expected at least 53 names and four roles in the legacy tables")
    sources = {
        "Equipment": extract(r"pub fn namn\(self\).*?\{(.*?)\n    \}", data, "equipment names"),
        "Shore": rust("karna/src/varld/ytter.rs"),
        "Flight routes": rust("karna/src/varld/skargard.rs"),
        "Islands": extract(r"const O_NAMN:.*?=\s*\[(.*?)\];", rust("karna/src/uppdrag.rs"), "island names"),
        "Atlas": extract(r"fn kartografi\(\).*?\{(.*?)\n\}", rust("klient/src/lib.rs"), "atlas names"),
    }
    for field in ("name", "worker", "work", "line"):
        if not re.search(rf"\bstory\.{field}\b", sources["Atlas"]):
            errors.append(f"Atlas no longer uses the checked island story {field}")
    for location, source in sources.items():
        for value in re.findall(STRING, source):
            if value or location != "Atlas":  # An unnamed island has an empty name by design.
                english(location, value)
    return len(pairs)


def check_stories():
    # Follow the same book order and row boundaries as island_story(). A
    # directory glob would put the east coast before the starting islands.
    source = rust("karna/src/island_life.rs")
    books = extract(r"const BOOKS:.*?=\s*\[(.*?)\];", source, "island story books")
    paths = re.findall(r'include_str!\(\s*' + STRING + r'\s*\)', books)
    if not paths:
        raise ValueError("No island story books included")
    motifs = extract(r"match motif\s*\{(.*?)\b_\s*=>", source, "island scenes")
    scenes = set(re.findall(STRING + r'\s*=>', motifs))
    chart = rust("karna/src/varld/skargard.rs")
    total = int(extract(r"const OAR:\s*\[[^;]+;\s*(\d+)\s*\]", chart, "island count"))
    if total < 176:
        errors.append(f"Expected at least 176 charted islands, found {total}")

    seen = {key: {} for key in ("name", "worker", "line")}
    count = 0
    for path in paths:
        for number, row in enumerate(read(Path("karna/src") / path).splitlines(), 1):
            place = f"{path}:{number} (island {count})"
            fields = row.split("|")
            if len(fields) != 7:
                errors.append(f"{place} needs seven fields, found {len(fields)}")
            else:
                index, name, worker, work, motif, tint, line = fields
                if index != str(count):
                    errors.append(f"{place} has out-of-order ID {index!r}")
                for key, value in (("name", name), ("worker", worker), ("work", work), ("line", line)):
                    english(f"{place} {key}", value)
                    if value != value.strip():
                        errors.append(f"{place} {key} has leading or trailing whitespace")
                    if key in seen:
                        first = seen[key].setdefault(value.casefold(), place)
                        if first != place:
                            errors.append(f"{place} repeats the {key} from {first}")
                if not 45 <= len(line) <= 165:
                    errors.append(f"{place} dialogue needs 45–165 characters, found {len(line)}")
                if motif not in scenes:
                    errors.append(f"{place} has unknown scene {motif!r}")
                if not re.fullmatch(r"[a-fA-F0-9]{6}", tint):
                    errors.append(f"{place} needs a six-digit RGB colour, found {tint!r}")
            count += 1
    if count != total:
        errors.append(f"Expected {total} island stories in chart order, found {count}")
    return count


def check_jobs(labels, keys):
    # Residents use add(&mut v, number, ...). The twelve ports add ordered tuples.
    source = rust("karna/src/uppdrag.rs")
    # Resolve the shared quest number before extracting the resident lines.
    job = extract(r"pub const JOB: u8 = (\d+);", rust("karna/src/uppdrag/waterline.rs"), "river job ID")
    source = source.replace("waterline::JOB", job)
    direct = re.findall(r"\badd\(\s*&mut v,\s*(\d+),\s*(.*?)\);", source, re.S)
    ports = extract(r"let list\s*=\s*\[(.*?)\];", source, "port jobs")
    rows = re.findall(r'\(\s*(?=")(.*?)\),\s*(?=\(\s*"|$)', ports, re.S)
    if len(rows) != 12:
        errors.append(f"Expected 12 port jobs, found {len(rows)}")
    jobs = [(int(n), body) for n, body in direct] + list(enumerate(rows, 16))
    # Stable keepers append jobs in route order. Their first argument is
    # a district ID, independent of the persistent journal number.
    stable = rust("karna/src/uppdrag/saddle.rs")
    first = int(extract(r"pub const FIRST: u8 = (\d+);", stable, "first stable job ID"))
    rounds = re.findall(r"\badd\(\s*\d+,\s*(.*?)\);", stable, re.S)
    if len(rounds) != 8:
        errors.append(f"Expected eight stable jobs, found {len(rounds)}")
    jobs.extend(enumerate(rounds, first))
    for value in re.findall(STRING, stable):
        english("Stable routes", value)
    ids = sorted(n for n, _ in jobs)
    if ids != list(range(len(ids))) or len(ids) < 31:
        errors.append(f"Expected consecutive resident IDs 0–30 or beyond, found {ids}")
    stops = extract(r"const WAYSTOPS:.*?=\s*\[(.*?)\];", source, "outer island names")
    waypoints = {}
    for number, name in re.findall(r'\(\s*(\d+),\s*' + STRING, stops):
        english(f"Island {number}", name)
        if number in waypoints:
            errors.append(f"Duplicate island ID {number}")
        waypoints[number] = name
    seen = set()
    for number, body in jobs:
        strings = re.findall(STRING, body)
        if len(strings) not in (4, 5):
            errors.append(f"Job {number} needs a name, title, offer and reply")
            continue
        for line in strings:
            english(f"Job {number}", line)
        if strings[0] in seen:
            errors.append(f"Duplicate resident {strings[0]!r}")
        seen.add(strings[0])
        if number < 6 and str(labels.get(f"ledare_{number}", "")).split(" · ")[0] != strings[0]:
            errors.append(f"Job {number} and the resident label disagree on {strings[0]!r}")
        island = re.search(r"oplats\((\d+)\)", body)
        if island and int(island[1]) >= 19 and waypoints.get(island[1]) != strings[1]:
            errors.append(f"Job {number} and the atlas disagree on island {island[1]}")
        keys.add(f"tal_ledare_{number}" if number < 5 else f"local_{number}")
    for i in range(10):
        keys.add(f"lesson_{i}")
        keys.add("ask_lesson" if i == 6 else f"ask_{i}")
        if i != 4:
            keys.add(f"next_{i}")
    # The separator between notebook sentences is typography, not a label.
    journal = rust("klient/src/arbete.rs").replace('.join(" ")', '.join()')
    for value in re.findall(STRING, journal):
        english("Journal", value)
    return len(jobs)


def main():
    labels, keys = check_table()
    keys.update(client_keys())
    keys.update(server_keys())
    names = check_names()
    jobs = check_jobs(labels, keys)
    stories = check_stories()
    for key in sorted(keys - labels.keys()):
        if key.endswith("_") and any(k.startswith(key) for k in labels):
            continue
        errors.append(f"Missing English label {key}")
    for error in errors:
        print(f"ERROR {error}")
    print(f"English game copy · {len(labels)} labels · {names} paired names · {jobs} jobs · "
          f"{stories} island stories · {len(errors)} errors")
    return int(bool(errors))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError) as error:
        sys.exit(f"ERROR {error}")
