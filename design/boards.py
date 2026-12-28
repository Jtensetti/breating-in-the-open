"""Rebuild veyr-boards.html from the Swedish storyboard. Python 3, offline."""
from hashlib import sha256
from pathlib import Path
import json
import re
import sys

here = Path(__file__).resolve().parent
docs = here.parent / "docs"
text = (docs / "STORYBOARD.md").read_text(encoding="utf-8")
blocks = text.split("\n## ")[1:]
if len(blocks) != 18:
    sys.exit("Expected A–R")
data = []
seen = set()
for i, block in enumerate(blocks):
    title, refs, question, top, bottom, rest = block.split("\n\n", 5)
    letter = chr(65+i)
    cues = []
    for row in (top, bottom):
        for caption in row.splitlines()[-1].strip("| ").split(" | "):
            key = letter + str(len(cues)+1)
            path = "plates/" + key + ".webp"
            if row.count("]("+path+")") != 1:
                sys.exit("Missing or repeated plate " + key)
            raw = (docs / path).read_bytes()
            if raw[8:12] != b"WEBP":
                sys.exit("Invalid file " + key)
            seen.add(sha256(raw).digest())
            cues.append(caption)
    if len(cues) != 4 or not title.startswith(letter+" · "):
        sys.exit("Check order " + title)
    alt = rest.splitlines()[0].replace("**Prova också.** ", "")
    data.append([title, refs.strip("*"), question, cues, alt])
if len(seen) != 72:
    sys.exit("Expected 72 distinct plates")
html = """<!doctype html>
<html lang="sv">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Veyr · Fältalbum</title>
<style>
*{box-sizing:border-box}
body{margin:0;background:#10292e;color:#fff4d9;font:17px/1.53 system-ui,sans-serif}
main{width:min(94%,1220px);margin:auto;padding:3vh 0}
nav,footer{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
header{color:#f5ca74;font:bold 16px Georgia,serif;letter-spacing:.18em}
select,button{background:#19393e;border:1px solid #6f837c;color:inherit;font:inherit;border-radius:4px;padding:.45em .7em;max-width:100%;cursor:pointer}
button:hover,select:hover,button[aria-current=true]{border-color:#ffce72;background:#385650}
article{display:grid;grid-template-columns:2fr 1fr;gap:4%;align-items:center;margin:3vh auto;border-block:1px solid #4f625b;padding:4vh 0}
img{display:block;width:100%;height:auto;border-radius:3px}
h1{font:normal clamp(27px,3vw,44px)/1.07 Georgia,serif;margin:.5em 0}
p{margin:.65em 0}small,summary{color:#f5ca74;letter-spacing:.03em}
summary{cursor:pointer}details{font-size:.92em}details p{color:#c6d9cd}
#thumbs{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-top:12px}
#thumbs button{padding:3px;position:relative}span{position:absolute;bottom:3px;left:3px;padding:1px 5px;background:#10292ee0;font-size:13px}
button:focus-visible,summary:focus-visible,select:focus-visible{outline:3px solid #f5ca74;outline-offset:3px}
@media(max-width:850px){article{display:block;padding:18px 0;margin:16px 0}section{margin-top:20px}main{max-width:680px}footer{font-size:15px}}
</style>
<main>
<nav><header>VEYR　/　1.5</header><select aria-label="Bildserie" id="series"></select></nav>
<article>
<div><a id="open"><img width="828" height="465" id="art"></a><div id="thumbs"></div></div>
<section aria-live="polite">
<small id="refs"></small><h1 id="title"></h1><p id="cue"></p>
<details><summary>Pröva i spelet</summary><p id="aim"></p><p id="change"></p></details>
</section>
</article>
<footer><button id="back">← Föregående</button><small id="step"></small><button id="next">Nästa →</button></footer>
</main>
<script>
const data=DATA;
const el=id=>document.getElementById(id);
const key=i=>String.fromCharCode(65+Math.floor(i/4))+(i%4+1);
const url=i=>"../docs/plates/"+key(i)+".webp";
data.forEach((s,n)=>el("series").add(new Option(s[0],n)));
let pos=0;
function move(i){location.hash=key((i+72)%72)}
function show(){
  const m=location.hash.match(/^#([A-R])([1-4])$/);
  pos=m?(m[1].charCodeAt(0)-65)*4+Number(m[2])-1:0;
  const n=Math.floor(pos/4), [title,refs,aim,cues,change]=data[n];
  el("series").value=n;
  el("open").href=el("art").src=url(pos);
  el("art").alt=cues[pos%4];
  for(const [id,value] of Object.entries({refs,title:title.slice(4),aim,change,cue:cues[pos%4],step:key(pos)+" · "+(pos+1)+" / 72"}))el(id).textContent=value;
  const buttons=el("thumbs").children;
  for(let i=0;i<4;i++){
    const j=n*4+i, button=buttons[i];
    button.setAttribute("aria-current",String(j===pos));
    button.setAttribute("aria-label",key(j)+" "+cues[i]);
    button.firstChild.src=url(j);
    button.lastChild.textContent=key(j);
    button.onclick=()=>move(j);
  }
  document.title=key(pos)+" · "+title.slice(4)+" · Veyr";
}
for(let i=0;i<4;i++){
  const b=document.createElement("button"),img=new Image();
  img.alt=""; b.append(img,document.createElement("span")); el("thumbs").append(b);
}
el("back").onclick=()=>move(pos-1);
el("next").onclick=()=>move(pos+1);
el("series").onchange=e=>move(4*Number(e.target.value));
addEventListener("keydown",e=>{
  if(e.target.tagName==="SELECT"||e.altKey||e.ctrlKey||e.metaKey)return;
  if(e.key==="ArrowLeft")move(pos-1);
  if(e.key==="ArrowRight")move(pos+1);
});
addEventListener("hashchange",show);show();
</script>
</html>
""".replace("DATA", json.dumps(data, ensure_ascii=False).replace("</","<\\/"), 1)
dest = here / "veyr-boards.html"
if "--check" in sys.argv:
    if dest.read_text(encoding="utf-8") != html:
        sys.exit("Regenerate the album with python3 design/boards.py")
else:
    dest.write_bytes(html.encode())
print("OK · 18 series, 72 unique plates")
