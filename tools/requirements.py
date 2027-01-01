#!/usr/bin/env python3
"""Production record for docs/MASTER_REQUIREMENTS.md.

  requirements.py --check        print a summary, exit 0 only when every ID is VERIFIED or BLOCKED
  requirements.py --set FILE     merge {"ID": {field: value}} into the record ("-" reads stdin)
  requirements.py --order        list open IDs, those that unblock the most others first

Evidence is a list of repository paths. "path#text" also requires that text in the file.
"""
import functools, json, pathlib, re, subprocess, sys
from collections import Counter

ROOT = pathlib.Path(__file__).resolve().parent.parent
RECORD = ROOT / "docs/production/record.json"
STATUS = ["NOT STARTED", "IN PROGRESS", "IMPLEMENTED", "VERIFIED", "FAILED", "BLOCKED"]
EMPTY = {"status": "NOT STARTED", "location": [], "owner": "Claude", "dependencies": [], "commit": "",
         "method": "", "result": "", "defects": [], "evidence": [], "blocked_on": ""}


def wanted():
    text = (ROOT / "docs/MASTER_REQUIREMENTS.md").read_text(encoding="utf-8")
    return dict(re.findall(r"^- \*\*([A-Z-]+-\d+):\*\* (.+)$", text, re.M))


def known_commit(sha):
    return subprocess.run(["git", "merge-base", "--is-ancestor", sha, "HEAD"], cwd=ROOT, capture_output=True).returncode == 0


@functools.cache
def evidence_fault(item):
    path, _, text = item.partition("#")
    file = (ROOT / path).resolve()
    if not path or not file.is_relative_to(ROOT) or not file.is_file():
        return f"evidence {path!r} does not exist"
    if path.startswith(("docs/art/", "docs/plates/", "design/")):
        return f"concept material is not evidence: {path}"
    if text and text not in file.read_text(encoding="utf-8", errors="replace"):
        return f"{text!r} is not in {path}"


def faults(record, ids, commit_ok=known_commit):
    out = [f"{i}: missing from the record" for i in ids if i not in record]
    out += [f"{i}: not a requirement" for i in record if i not in ids]
    commits = {}
    for i, row in record.items():
        bad = [f"unknown field {k!r}" for k in row if k not in EMPTY] + [f"missing field {k!r}" for k in EMPTY if k not in row]
        if bad:
            out += [f"{i}: {b}" for b in bad]
            continue
        if row["status"] not in STATUS:
            bad.append(f"unknown status {row['status']!r}")
        bad += [f"unknown dependency {d}" for d in row["dependencies"] if d not in ids]
        if row["status"] == "VERIFIED":
            bad += [f"VERIFIED without {k}" for k in ("commit", "method", "result", "evidence") if not row[k]]
            sha = row["commit"]
            if sha and not commits.setdefault(sha, commit_ok(sha)):
                bad.append(f"commit {sha} is not in this branch")
            bad += filter(None, map(evidence_fault, row["evidence"]))
        if row["status"] == "BLOCKED" and not row["blocked_on"]:
            bad.append("BLOCKED without naming what the project owner must provide")
        out += [f"{i}: {b}" for b in bad]
    return out


def order(record):
    """Open IDs by how many open IDs wait for them, directly or through others."""
    open_ids = {i for i, r in record.items() if r["status"] not in ("VERIFIED", "BLOCKED")}
    users = {i: [] for i in record}
    for i in open_ids:
        for d in record[i]["dependencies"]:
            users[d].append(i)

    def waiting(i):
        seen, todo = set(), [i]
        while todo:
            new = [u for u in users[todo.pop()] if u not in seen]
            seen.update(new)
            todo += new
        return len(seen - {i})

    ready = lambda i: all(d not in open_ids for d in record[i]["dependencies"])
    return sorted(((waiting(i), ready(i), i) for i in open_ids), key=lambda x: (-x[0], not x[1], x[2]))


def main(argv):
    ids = wanted()
    record = json.loads(RECORD.read_text(encoding="utf-8")) if RECORD.exists() else {}
    if argv[:1] == ["--set"] and len(argv) == 2:
        change = json.loads(sys.stdin.read() if argv[1] == "-" else pathlib.Path(argv[1]).read_text(encoding="utf-8"))
        for i, row in change.items():
            record[i] = {**EMPTY, **record.get(i, {}), **row}
        record = {i: record.get(i, EMPTY) for i in ids} | {i: r for i, r in record.items() if i not in ids}
        bad = faults(record, ids)
        if not bad:
            RECORD.parent.mkdir(parents=True, exist_ok=True)
            RECORD.write_text("{\n" + ",\n".join(f"{json.dumps(i)}: {json.dumps(r, ensure_ascii=False)}" for i, r in record.items()) + "\n}\n", encoding="utf-8")
    elif argv == ["--order"]:
        for n, ready, i in order(record):
            print(f"{n:4} {'ready  ' if ready else 'waiting'} {i:12} {record[i]['status']:12} {ids.get(i, '')}")
        return 0
    elif argv == ["--check"]:
        bad = faults(record, ids)
    else:
        print(__doc__)
        return 2
    count = Counter(r.get("status") for r in record.values())
    print(f"{len(ids)} requirements: " + ", ".join(f"{count[s]} {s}" for s in STATUS))
    print("\n".join(bad[:40]) + (f"\n… and {len(bad) - 40} more faults" if len(bad) > 40 else "") if bad else "The record is consistent.")
    for i, r in record.items():
        if r.get("status") == "BLOCKED" and argv == ["--check"]:
            print(f"BLOCKED {i}: {r['blocked_on']}")
    if argv[0] == "--set":
        return int(bool(bad))
    done = not bad and len(record) == len(ids) and count["VERIFIED"] + count["BLOCKED"] == len(ids)
    print("DONE" if done else "NOT DONE", f"· {count['VERIFIED'] + count['BLOCKED']} of {len(ids)} closed")
    return 0 if done else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
