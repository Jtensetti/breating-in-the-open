#!/usr/bin/env python3
"""Punkt C: inget i koden sätter ett tak för hur många som kan spela i världen.
Hittar allt som ser ut som en gräns för antal. Varje träff ska finnas i listan nedan med ett skäl. En ny träff underkänner provet."""
import pathlib, re, sys
rot = pathlib.Path(__file__).resolve().parent.parent
SKAL = {
    "MAX_RORELSER": "hur många figurer som ryms i ett paket, inte hur många som finns. Resten kommer i nästa paket",
    "lankar.len() > 20_000": "skydd mot en flod av påhittade inloggningar. Gäller inloggningar som pågår just nu, inte spelare",
    "self.val.tak": "frivilligt val för den som äger världen (--tak). Av om man inte väljer det",
    "tak: Option<u32>": "samma frivilliga val", "arg(\"--tak\")": "samma frivilliga val", "[--tak N]": "samma frivilliga val", "val.tak.is_some_and": "samma frivilliga val",
    "let tak = MAX_RORELSER": "se MAX_RORELSER", "prio.": "de viktigaste figurerna först i varje paket",
    # Fälten för kast och stopp förlängde raden i Moln. Granska exakt samma
    # partikelbudget som förut även när typnamnet ligger utanför textfönstret.
    "VecDeque<(Kast, f32)>, pub p: Vec<P>, pub s: Slump, pub tak: usize": "klientens partikelpöl och kastspår",
    "p: vec![], s: Slump(3), tak: 3500": "startvärde för just partikelpölen i Moln",
    "Moln {": "partiklar på skärmen", "self.tak": "partiklar och modeller på skärmen", "Grupp {": "modeller på skärmen", "buf: Vec<f32>, tak": "modeller på skärmen",
    "iter().filter(|p| p.agare": "antalet vindpelare ett folk håller", "assert!": "prov", "n_full": "texten till det frivilliga valet",
    "grupper": "gruppens storlek, högst 16", "v.len() < max": "gruppens storlek i en dungeon eller raid", "v.len() >= 16": "gruppens storlek",
}
MONSTER = [r"\bMAX_[A-Z]+", r"\bmax_?(spelare|players|klienter|clients|antal)", r"\btak\b", r"(spelare|klienter|lankar|kar|inne|noder|baser|klaner|grupper\[&g\])\.len\(\) *(>=?|<=?) *[\w_]{2,}", r"v\.len\(\) (>=|<) (16|max)", r"\.count\(\) >= "]
fel = 0; ant = 0
for f in sorted([*rot.glob("server/src/*.rs"), *rot.glob("karna/src/*.rs"), *rot.glob("klient/src/*.rs"), *rot.glob("spel/skript/*.gd")]):
    if f.name in ("robot.rs", "prov.rs"): continue
    for i, l in enumerate(f.read_text().splitlines(), 1):
        kod = l.split("//")[0]
        for m in MONSTER:
            for t in re.finditer(m, kod):
                ant += 1; runt = kod[max(0, t.start() - 60):t.end() + 60]
                if not any(k in runt for k in SKAL): fel += 1; print(f"FEL {f.relative_to(rot)}:{i}: {runt.strip()}")
h = (rot / "server/src/hjarta.rs").read_text()
if "tak: Option<u32>" not in h or 'arg("--tak").and_then' not in (rot / "server/src/main.rs").read_text(): fel += 1; print("FEL --tak är inte längre frivilligt")
print(f"{ant} ställen granskade, {fel} okända gränser")
sys.exit(bool(fel))
