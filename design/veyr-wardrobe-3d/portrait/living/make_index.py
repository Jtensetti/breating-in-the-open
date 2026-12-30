"""Generate an offline wardrobe proof index with no network or server dependencies."""
import argparse
import html
import json
from pathlib import Path
import re
from PIL import Image

PAGE = r'''<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Veyr · Wardrobe review</title>
<style>
:root{color-scheme:light;--ink:#262f2c;--paper:#f5f2ea;--rule:#d8d1c5;--leaf:#22493c;--rust:#99442b;--board:#faeedd;--white:#fffdf9}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);font:15px/1.45 system-ui,sans-serif;color:var(--ink)}
button,input,select,a{font:inherit;color:inherit}button,select{cursor:pointer}
button{border:0;background:none;padding:0}
:focus-visible{outline:3px solid #1972c3;outline-offset:3px}
main,.wrap{margin:auto;max-width:1620px;padding-inline:clamp(16px,4vw,70px)}
header{background:#1d3730;color:#fffbef;border-top:4px solid #c97551}
.wrap{display:flex;align-items:center;justify-content:space-between;gap:12px;padding-block:24px}
h1,h2{font:normal clamp(31px,4vw,47px)/1.08 Georgia,serif;letter-spacing:-.03em;margin:4px 0}
.kicker,label,.number,.badge{font:bold 11px/1.35 ui-monospace,monospace;text-transform:uppercase;letter-spacing:.11em}
.kicker{color:#edbd97}header p{margin:0;font:15px/1.6 system-ui;text-align:right;color:#e1e8dc}
form{display:grid;grid-template-columns:repeat(5,minmax(0,1fr)) auto;gap:12px;align-items:end;padding-block:22px;border-bottom:1px solid var(--rule)}
label{display:block;color:#46524c}
input,select,.control{display:block;font:normal 15px/1.25 system-ui;background:var(--white);border:1px solid #bcbfb4;border-radius:5px;height:42px;width:100%;margin-top:5px;padding:0 10px;letter-spacing:normal;color:var(--ink)}
.control{width:auto;padding-inline:15px;margin-top:0}
.control:hover{border-color:var(--leaf);background:#e8ebe4}
.bar{display:flex;align-items:center;justify-content:space-between;gap:10px;padding-block:15px}
.bar button{color:var(--rust);text-decoration:underline;text-underline-offset:3px}
#total{font-weight:600}
#grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,260px),1fr));gap:18px;padding-bottom:38px}
.card{background:var(--white);border:1px solid var(--rule);border-radius:8px;overflow:hidden;text-align:left;display:flex;flex-direction:column;justify-content:space-between}
.card:hover{border-color:var(--leaf);box-shadow:0 4px 10px #25382112}
img{display:block;width:100%;height:auto;background:var(--board);object-fit:contain}
.caption{width:100%;padding:13px 15px;display:grid;gap:6px;border-top:1px solid #e6dfd0}
.headline{display:flex;align-items:center;justify-content:space-between;gap:8px}
.number{color:var(--rust);font-size:14px;letter-spacing:.045em}
.badge{font-size:10px;color:var(--leaf)}
.detail{font-size:13px;color:#565c54}
dialog{border:none;border-radius:10px;background:var(--white);color:var(--ink);width:min(1010px,96vw);max-height:94dvh;padding:0}
dialog::backdrop{background:#101f1ce0}
nav{display:flex;align-items:center;gap:7px;position:sticky;top:0;padding:12px 16px;background:var(--white);border-bottom:1px solid var(--rule)}
nav span{flex:1}
.layout{display:grid;grid-template-columns:1.55fr 1fr;align-items:center}
.layout img{max-height:78dvh}.spec{padding:clamp(14px,2.4vw,31px)}
dl{margin-block:18px}dt,dd{margin:0}dl div{display:flex;justify-content:space-between;gap:12px;border-bottom:1px solid var(--rule);padding:7px 0}
dd{text-align:right;font-weight:600;font-variant-numeric:tabular-nums}
.download{display:block;background:var(--leaf);color:white;text-align:center;padding:12px;border-radius:5px;text-decoration:none}
.download:hover{background:#34624f}
@media(max-width:980px){form{grid-template-columns:repeat(3,minmax(0,1fr))}.layout{grid-template-columns:1fr 1fr}}
@media(max-width:700px){.wrap{display:block;padding-block:16px}header p{text-align:left;font-size:13px;margin-top:8px}header br{display:none}form{grid-template-columns:repeat(2,minmax(0,1fr));padding-block:14px}input,select{font-size:16px}#grid{gap:12px;grid-template-columns:repeat(auto-fill,minmax(min(100%,215px),1fr))}.layout{display:block}.layout img{max-height:48dvh}nav{gap:5px;padding:9px}nav .control{padding-inline:10px}.bar{font-size:13px}}
</style></head>
<body>
<header><div class="wrap"><div><div class="kicker">Veyr &nbsp; / &nbsp; Character studies</div><h1>Wardrobe review</h1></div>
<p>Front and rear views of the close models.<br> Open a study for rig details and its GLB.</p></div></header>
<main>
<form id="filters">
<label>Find by ID<input id="search" type="search" placeholder="e.g. V115" autocomplete="off"></label>
<label>People<select id="people"><option value="">All peoples</option>@PEOPLE@</select></label>
<label>Faction<select id="faction"><option value="">All factions</option>@FACTIONS@</select></label>
<label>Face<select id="face"><option value="">All faces</option><option value="yes">New tracks</option><option value="no">Preserved</option></select></label>
<label>Cloth<select id="cloth"><option value="">All cloth</option><option value="idle">Idle bake</option><option value="probe-only">Probe only</option><option value="no-textile-binding">No binding</option></select></label>
<button type="reset" class="control">Clear filters</button>
</form>
<div class="bar"><span id="total" role="status" aria-live="polite"></span><button id="driver">Reference · V115</button></div>
<noscript>Enable JavaScript to filter the local previews, or open the <a href="views/">image folder</a> and <a href="rigged/">model folder</a>.</noscript>
<section id="grid" aria-label="Character studies"></section>
</main>
<dialog id="study" aria-labelledby="name">
<nav aria-label="Study navigation"><span id="position"></span><button id="prev" class="control" aria-label="Previous study">←</button><button id="next" class="control" aria-label="Next study">→</button><button id="close" class="control">Close</button></nav>
<div class="layout"><img id="image" alt="" width="640" height="610">
<div class="spec"><div id="code" class="number"></div><h2 id="name"></h2><div id="team"></div><dl id="facts"></dl>
<a class="download" id="file" download></a>
<p class="detail">Idle bakes are recorded motions. Probes are response tests. Neither verifies live wind or collision clearance.</p></div></div>
</dialog>
<script>
'use strict';
const all=@DATA@;
const by=id=>document.getElementById(id);
const clothLabel={'idle':'Idle bake','probe-only':'Probe only','no-textile-binding':'No binding'};
const faceLabel=m=>m.tracks?'New face tracks':'Face preserved';
const src=m=>'views/'+m.id+'.jpg';
const desc=m=>m.id+' '+m.p+' · '+m.f+' · front and rear';
const fmt=n=>n.toLocaleString('en-US');
const dlg=by('study');
let filtered=[],current=0;
function select(records,id,people,faction,face,cloth){
  const q=id.trim().toUpperCase();
  return records.filter(m=>m.id.includes(q)&&(!people||people===m.p)&&(!faction||faction===m.f)&&
    (!face||face===(m.tracks?'yes':'no'))&&(!cloth||cloth===m.mode));
}
function refresh(){
  filtered=select(all,...['search','people','faction','face','cloth'].map(k=>by(k).value));
  by('total').textContent=filtered.length?filtered.length+' of '+all.length+' studies':'No matches. Try clearing filters.';
  by('grid').innerHTML=filtered.map((m,i)=>`<button class="card" data-index="${i}" aria-haspopup="dialog">
    <img width="640" height="610" decoding="async" loading="lazy" src="${src(m)}" alt="${desc(m)}">
    <span class="caption"><span class="headline"><b class="number">${m.id}</b><span class="badge">${m.id==='V115'?'Reference':m.p}</span></span>
    <span>${m.f}</span><span class="detail">${faceLabel(m)} · ${clothLabel[m.mode]}</span></span></button>`).join('');
}
function show(index){
  if(!filtered.length)return;
  current=(index+filtered.length)%filtered.length;
  const m=filtered[current];
  by('image').src=src(m);by('image').alt=desc(m);
  by('code').textContent=m.id+(m.id==='V115'?' · Reference':'');
  by('name').textContent=m.p;
  by('team').textContent=m.f;
  by('position').textContent=(current+1)+' / '+filtered.length;
  by('next').disabled=by('prev').disabled=filtered.length===1;
  const rows=[['Triangles',fmt(m.tri)],['Bones',m.bones],['Expression tracks',m.tracks||'Preserved'],
    ['Cloth',clothLabel[m.mode]],['Cloth bakes',m.bakes],['Weight side',m.side==='L'?'Left':'Right']];
  by('facts').innerHTML=rows.map(([k,v])=>'<div><dt>'+k+'</dt><dd>'+v+'</dd></div>').join('');
  by('file').href='rigged/'+m.id+'.glb';by('file').download=m.id+'.glb';
  by('file').textContent='Download '+m.id+'.glb · '+(m.bytes/1048576).toFixed(1)+' MiB';
  if(!dlg.open){dlg.showModal();by('close').focus()}
  dlg.scrollTop=0;
}
by('filters').oninput=refresh;
by('filters').onsubmit=e=>e.preventDefault();
by('filters').onreset=()=>queueMicrotask(refresh);
by('grid').onclick=e=>{const btn=e.target.closest('button[data-index]');if(btn)show(Number(btn.dataset.index))};
by('driver').onclick=()=>{by('filters').reset();refresh();show(filtered.findIndex(m=>m.id==='V115'))};
by('close').onclick=()=>dlg.close();
by('prev').onclick=()=>show(current-1);
by('next').onclick=()=>show(current+1);
dlg.onkeydown=e=>{if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();show(current+(e.key==='ArrowLeft'?-1:1))}};
refresh();
</script></body></html>'''


def build(folder):
    models = json.loads((folder/'build.json').read_text())['models']
    rows = []
    for code in sorted(models,key=lambda k:(k!='V115',k)):
        m = models[code]
        if not re.fullmatch('[A-Z]?[0-9]{3}',code) or m['code'] != code:
            raise ValueError(code)
        if not all(re.fullmatch(r"[A-Za-z '-]+",m[k]) for k in ('people','faction')):
            raise ValueError('Unexpected label '+code)
        with Image.open(folder/'views'/(code+'.jpg')) as view:
            if view.size != (640,610):raise ValueError((code,view.size))
            view.verify()
        if (folder/'rigged'/(code+'.glb')).stat().st_size != m['bytes']:
            raise ValueError('Model size mismatch '+code)
        rows.append(dict(id=code,p=m['people'],f=m['faction'],mode=m['cloth']['mode'],
                         bakes=m['cloth']['bakes'],tracks=m['expression_tracks'],
                         side=m['pose']['weight_side'],tri=m['triangles'],bones=m['bones'],bytes=m['bytes']))
    if 'V115' not in models:raise ValueError('Missing reference')
    def options(field):
        return ''.join('<option>'+html.escape(x)+'</option>' for x in sorted({m[field] for m in rows}))
    page = PAGE.replace('@PEOPLE@',options('p')).replace('@FACTIONS@',options('f'))
    page = page.replace('@DATA@',json.dumps(rows,separators=(',',':')).replace('<',r'\u003c'))
    (folder/'index.html').write_text(page,encoding='utf-8')
    print(len(rows),'verified study pairs')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    build(parser.parse_args().folder)
