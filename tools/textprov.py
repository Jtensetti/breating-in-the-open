#!/usr/bin/env python3
"""Punkt I: varje text finns på svenska och engelska, och ingen text är inskriven direkt i klienten."""
import json, pathlib, re, sys
rot = pathlib.Path(__file__).resolve().parent.parent
las = lambda p: (rot / p).read_text()
fel = []
par = re.findall(r'"(\w+)": \[("(?:[^"\\]|\\.)*"), ("(?:[^"\\]|\\.)*")\]', las("spel/skript/text.gd"))
T = {k: (json.loads(a), json.loads(b)) for k, a, b in par}
SAMMA = {"titel", "fick"}
for k, (a, b) in T.items():
    if not a.strip() or not b.strip(): fel.append(f"{k}: tom text")
    if a.count("%s") + a.count("%d") != b.count("%s") + b.count("%d"): fel.append(f"{k}: olika antal platser för värden")
    if re.findall(r"\{\w+\}", a) and sorted(re.findall(r"\{\w+\}", a)) != sorted(re.findall(r"\{\w+\}", b)): fel.append(f"{k}: olika knappar i språken")
    if re.search(r"[åäöÅÄÖ]", b): fel.append(f"{k}: svenska tecken i engelskan: {b}")
    if a == b and k not in SAMMA and len(a.split()) > 1: fel.append(f"{k}: samma text på båda språken: {a}")
anv = set()
for f in (rot / "spel/skript").glob("*.gd"):
    s = f.read_text()
    anv |= set(re.findall(r'Text\.t\("(\w+)"', s))
    if f.name in ("text.gd",): continue
    for i, l in enumerate(s.splitlines(), 1):
        kod = l.split("#")[0] if '"#' not in l else l
        for t in re.findall(r'"((?:[^"\\]|\\.)*)"', kod):
            if re.search(r"[åäöÅÄÖ]", t) or re.search(r"[A-Za-z]{3,} [a-z]{2,} [a-z]{2,}", t):
                if not re.search(r"\[\"[^\"]*\", \"[^\"]*\"\]", l) and "print" not in l and f.name != "val.gd": fel.append(f"{f.name}:{i}: text utanför textlistan: {t}")
srv = "".join(p.read_text() for p in (rot / "server/src").glob("*.rs") if p.name not in ("prov.rs", "robot.rs"))
for k in set(re.findall(r'nej!\("(\w+)"\)', srv)) | set(re.findall(r'Nej\("(\w+)"', srv)) | set(re.findall(r'Err\("(\w+)"\)', srv)): anv.add("n_" + k)
anv |= set(re.findall(r'sag(?:_alla)?\((?:[^()"]|\([^()]*\))*"(\w+)"', srv)) | set(re.findall(r'nyckel: "(\w+)"', srv))
anv |= {f"tal_ledare_{i}" for i in range(6)} | {f"tal_folk_{i}" for i in range(15)}
inn = las("server/src/innehall.rs").split("#[cfg(test)]")[0]
anv |= set(re.findall(r'"@(\w+)"', inn))
for i, l in enumerate(inn.splitlines(), 1):   # namn som servern skickar: titlar ska vara nycklar, bara egennamn får stå rakt av
    for t in re.findall(r'"([^"]*)"', l.split("//")[0]):
        if re.search(r"[åäöÅÄÖ]| ", t): fel.append(f"innehall.rs:{i}: svensk text skickas till klienten: {t}")
anv -= {"n_fel"}
for k in sorted(anv):
    if k.endswith("_"):
        if not any(t.startswith(k) for t in T): fel.append(f"inga nycklar börjar på {k}")
    elif k not in T: fel.append(f"nyckeln {k} används men finns inte")
n = 0
for p in ("data", "instans", "varld"):
    for a, b in re.findall(r'(?:namn|name)?: ?\["([^"]*)", "([^"]*)"\]', las(f"karna/src/{p}.rs")):
        if a == b == '': continue  # mallen som andra sorter bygger på
        n += 1
        if not a or not b or re.search(r"[åäöÅÄÖ]", b): fel.append(f"{p}.rs: {a} / {b}")
for f in fel: print("FEL", f)
print(f"{len(T)} texter och {n} namn på två språk, {len(anv)} använda nycklar, {len(fel)} fel")
sys.exit(1 if fel or len(T) < 200 or n < 40 else 0)
