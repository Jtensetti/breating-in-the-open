"""Generate an offline acting gallery from a complete or selected cast build."""
import argparse
import html
import json
import os
from pathlib import Path
import re
import struct

METHOD = {
    'mask': 'Fitted mask inlays',
    'landmarks': 'Individual eye landmarks',
    'harbour': 'Harbour bear eyelids',
    'driver': 'Driver eyes and mouth',
    'paired': 'Paired eye regions',
}

PAGE = r'''<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Veyr · Cast in motion</title>
<style>
:root{color-scheme:light;--green:#20453c;--paper:#f5f2ea;--card:#fffdf9;--line:#d8d1c5;--rust:#99442b;--muted:#545e58}
*{box-sizing:border-box}
body{margin:0;color:#242f2c;background:var(--paper);font:15px/1.45 system-ui,sans-serif}
html:has(dialog[open]){overflow:hidden}
button,select,input,a{font:inherit;color:inherit}
button,select{cursor:pointer}button{border:0;padding:0;background:none}
button:disabled{opacity:.5;cursor:default}
:focus-visible{outline:3px solid #1972c3;outline-offset:3px}
main,.wrap{margin:auto;max-width:1640px;padding-inline:clamp(16px,4vw,70px)}
header{border-top:4px solid #cb7855;background:#1d3730;color:#fffbef}
.wrap,.bar,nav,.actions,.meta{display:flex;align-items:center;justify-content:space-between;gap:12px}
.wrap{padding-block:26px}
h1,h2,.title{font:normal clamp(33px,4vw,50px)/1.07 Georgia,serif;letter-spacing:-.03em;margin:4px 0}
h2{font-size:clamp(27px,3vw,39px)}
.title{font-size:24px;line-height:1.13}
.stamp,label,.id,.tag,dt{font:bold 11px/1.3 ui-monospace,monospace;text-transform:uppercase;letter-spacing:.085em}
.stamp{color:#edbd97}header p{margin:0 0 2px;color:#edeee6;text-align:right}
form{display:grid;grid-template-columns:1.6fr repeat(4,1fr) auto;gap:12px;align-items:end;padding-block:22px;border-bottom:1px solid var(--line)}
label{color:#46524c}
input,select,.control{display:block;width:100%;margin-top:5px;font:normal 15px/1.25 system-ui;background:var(--card);border:1px solid #bcbfb4;border-radius:6px;min-height:44px;padding:0 10px;letter-spacing:normal;color:#242f2c}
.control{width:auto;padding-inline:14px;margin:0}
.control:hover:enabled{border-color:var(--green);background:#e8ebe4}
.bar{margin-block:12px}
.bar button{color:var(--rust);text-underline-offset:3px;text-decoration:underline;min-height:40px}
#total{font-weight:600}
#grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,264px),1fr));gap:18px;padding-bottom:38px}
.card{background:var(--card);border:1px solid var(--line);border-radius:8px;overflow:hidden;text-align:left;display:flex;flex-direction:column}
.card:hover{border-color:var(--green);box-shadow:0 4px 12px #25382115}
img,video{width:100%;display:block;height:auto;object-fit:contain;background:#faeedd}
[hidden]{display:none!important}
.caption{width:100%;padding:14px 16px 16px;display:grid;gap:6px;border-top:1px solid #e6dfd0}
.id{color:var(--rust);font-size:13px}.tag{color:var(--green);letter-spacing:.05em}
.detail,#team{font-size:14px;color:var(--muted)}
dialog{border:none;border-radius:10px;background:var(--card);color:inherit;width:min(1180px,96vw);max-height:94vh;max-height:94dvh;padding:0}
dialog::backdrop{background:#101f1ce0}
nav{position:sticky;z-index:2;top:0;padding:12px 16px;background:var(--card);border-bottom:1px solid var(--line);gap:8px}
nav span{flex:1;font-variant-numeric:tabular-nums}
.layout{display:grid;grid-template-columns:minmax(0,1.95fr) minmax(295px,1fr)}
.media{background:#faeedd;align-self:stretch;display:grid;align-content:center;min-width:0}
.media img,.media video{max-height:69vh;max-height:69dvh}
.actions{justify-content:center;gap:6px;padding:12px}
.actions button{border:1px solid #aeaa9f;border-radius:24px;padding:9px 16px;min-height:44px;font-size:14px}
.actions button[aria-pressed=true],.download{background:var(--green);color:white;border-color:var(--green)}
.spec{padding:clamp(16px,2.1vw,30px);align-self:center}
#cue{padding-left:12px;border-left:3px solid #c97551;font:italic 20px/1.35 Georgia,serif;margin:20px 0}
dl{margin-block:16px}dt,dd{margin:0}
dl div{display:flex;align-items:baseline;justify-content:space-between;gap:12px;border-bottom:1px solid var(--line);padding:7px 0}
dt{color:#54605b;letter-spacing:.05em}dd{text-align:right;font-size:14px}
.download{display:block;border-radius:6px;text-align:center;padding:12px;text-decoration:none}
.download:hover{background:#34624f}
#direct{display:block;text-align:center;color:var(--rust);padding-top:10px;font-size:14px;text-underline-offset:3px}
@media(max-width:1110px){form{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(max-width:790px){.layout{display:block}.media img,.media video{max-height:54vh}.wrap{display:block;padding-block:16px}header p{text-align:left;font-size:14px;margin-top:8px}header br{display:none}nav{gap:6px;padding:9px}.control{padding-inline:11px}}
@media(max-width:650px){form{grid-template-columns:repeat(2,minmax(0,1fr));padding-block:14px;gap:9px}.query{grid-column:1/-1}input,select{font-size:16px}#grid{gap:12px;grid-template-columns:repeat(auto-fill,minmax(min(100%,215px),1fr))}.bar{font-size:13px;gap:4px;flex-wrap:wrap}.bar button{min-height:32px}.actions{padding:8px}}
</style></head>
<body>
<header><div class="wrap"><div><div class="stamp">Veyr &nbsp; / &nbsp; Character studies</div><h1>Cast in motion</h1></div>
<p>Choose a portrait to see the face and body in motion.<br> Each study includes two still views and the rigged model.</p></div></header>
<main>
<form id="filters">
<label class="query">Search the cast<input id="search" type="search" placeholder="Title, ID, cue or role" autocomplete="off"></label>
<label>People<select id="people"><option value="">All peoples</option>@PEOPLE@</select></label>
<label>Faction<select id="faction"><option value="">All factions</option>@FACTIONS@</select></label>
<label>Face animation<select id="face"><option value="">All faces</option><option value="new">New this pass</option><option value="prior">Previously animated</option></select></label>
<label>Stance<select id="stance"><option value="">All stances</option>@STANCES@</select></label>
<button type="reset" class="control">Clear filters</button>
</form>
<div class="bar"><span id="total" role="status" aria-live="polite"></span><button id="driver" @DRIVER@>Reference · V115</button></div>
<noscript>Open the <a href="clips/">motion clips</a>, <a href="views/">stills</a> or <a href="rigged/">models</a>. Enable JavaScript for the interactive gallery.</noscript>
<section id="grid" aria-label="Character studies"></section>
</main>
<dialog id="study" aria-labelledby="name">
<nav aria-label="Cast navigation">
<span id="position" aria-live="polite"></span>
<button id="prev" class="control" aria-label="Previous study">←</button>
<button id="next" class="control" aria-label="Next study">→</button>
<button id="close" class="control">Close</button>
</nav>
<div class="layout">
<div class="media">
<video id="film" width="800" height="480" controls muted loop playsinline preload="none" aria-describedby="cue"></video>
<img id="image" alt="" width="640" height="610" hidden>
<div class="actions" role="group" aria-label="View">
<button id="motion" aria-pressed="true" aria-controls="film">Motion</button>
<button id="still" aria-pressed="false" aria-controls="image">Front &amp; back</button>
</div></div>
<div class="spec">
<div id="code" class="id"></div><h2 id="name"></h2>
<div id="team"></div><p id="cue"></p>
<dl id="facts"></dl>
<a class="download" id="file" download></a>
<a id="direct" download>Save motion clip</a>
</div></div>
</dialog>
<script>
'use strict';
const all=@DATA@;
const by=id=>document.getElementById(id);
const dlg=by('study'), film=by('film');
const stillPath=m=>'views/'+m.id+'.jpg';
const clipPath=m=>'clips/'+m.id+'.mp4';
const normalize=s=>s.normalize('NFKD').toLowerCase().replace(/[\u0300-\u036f’']/g,'').replace(/[^a-z0-9]+/g,' ').trim();
const desc=m=>m.title+' · front and back';
const escapeText=s=>s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
for(const m of all)m.key=normalize([m.id,m.title,m.p,m.f,m.cue,m.role,m.age,m.action,m.stance,m.method,m.left,m.right].join(' '));
let filtered=[],current=0,mode='motion';
function select(records,query,people,faction,face,stance){
  const words=normalize(query).split(' ');
  return records.filter(m=>words.every(w=>m.role&&['man','woman','child'].includes(w)?m.role.toLowerCase()===w:m.key.includes(w))&&(!people||people===m.p)&&
    (!faction||faction===m.f)&&(!face||face===m.face)&&(!stance||stance===m.stance));
}
function refresh(){
  filtered=select(all,...['search','people','faction','face','stance'].map(k=>by(k).value));
  by('total').textContent=filtered.length?filtered.length+' of '+all.length+' studies':'No matches. Try clearing filters.';
  by('grid').innerHTML=filtered.map((m,i)=>`<button class="card" data-index="${i}" aria-haspopup="dialog">
    <img width="640" height="610" decoding="async" loading="lazy" src="${stillPath(m)}" alt="">
    <span class="caption"><span class="meta"><b class="id">${m.id}</b><span class="tag">${m.id==='V115'?'Reference':escapeText(m.stance)}</span></span>
    <span class="title">${escapeText(m.title)}</span><span class="detail">${escapeText(m.p)} · ${escapeText(m.f)}</span>
    </span></button>`).join('');
}
function release(){
  film.pause();
  film.removeAttribute('src');
  film.load();
}
function view(which){
  const m=filtered[current], watch=which==='motion';
  mode=which;
  release();
  film.hidden=!watch;
  by('image').hidden=watch;
  by('motion').setAttribute('aria-pressed',String(watch));
  by('still').setAttribute('aria-pressed',String(!watch));
  if(!watch)return;
  film.muted=true;
  film.setAttribute('aria-label',m.title+' · face and full body, silent loop');
  film.src=clipPath(m);
  film.preload='metadata';
  if(!window.matchMedia('(prefers-reduced-motion: reduce)').matches)film.play().catch(()=>{});
}
function show(index){
  if(!filtered.length)return;
  current=(index+filtered.length)%filtered.length;
  const m=filtered[current];
  by('image').src=stillPath(m);by('image').alt=desc(m);
  by('code').textContent=m.id+(m.id==='V115'?' · Reference':'');
  by('name').textContent=m.title;
  by('team').textContent=m.p+' · '+m.f;
  by('cue').textContent=m.cue;
  by('position').textContent=(current+1)+' / '+filtered.length;
  by('next').disabled=by('prev').disabled=filtered.length===1;
  const facts=[['Stance',m.stance],['Support',m.side==='L'?'Left leg':'Right leg'],
    ['Face',m.method],['Expression',m.face==='new'?'New this pass':'Previously animated'],
    ['Rig action',m.action],['Triangles',m.tri.toLocaleString('en-US')]];
  by('facts').innerHTML=facts.map(([k,v])=>'<div><dt>'+k+'</dt><dd>'+escapeText(v)+'</dd></div>').join('');
  by('file').href='rigged/'+m.id+'.glb';by('file').download=m.id+'.glb';
  by('file').textContent='Download '+m.id+'.glb · '+(m.bytes/1048576).toFixed(1)+' MiB';
  by('direct').href=clipPath(m);by('direct').download=m.id+'.mp4';
  if(!dlg.open){mode='motion';dlg.showModal();by('close').focus()}
  view(mode);
  dlg.scrollTop=0;
}
by('filters').oninput=refresh;
by('filters').onsubmit=e=>e.preventDefault();
by('filters').onreset=()=>queueMicrotask(refresh);
by('grid').onclick=e=>{const btn=e.target.closest('button[data-index]');if(btn)show(Number(btn.dataset.index))};
by('driver').onclick=()=>{by('filters').reset();refresh();show(filtered.findIndex(m=>m.id==='V115'))};
by('close').onclick=()=>dlg.close();
dlg.onclose=()=>{if(!dlg.open)release()};
by('motion').onclick=()=>view('motion');
by('still').onclick=()=>view('still');
by('prev').onclick=()=>show(current-1);
by('next').onclick=()=>show(current+1);
dlg.onkeydown=e=>{
  if(e.target===film||e.altKey||e.ctrlKey||e.metaKey)return;
  if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();show(current+(e.key==='ArrowLeft'?-1:1))}
};
refresh();
</script></body></html>'''


def dimensions(path):
    """Read the encoded JPEG size without decoding the image."""
    with path.open('rb') as f:
        if f.read(2) != b'\xff\xd8':
            raise ValueError(path)
        while f.read(1) == b'\xff':
            marker = f.read(1)
            while marker == b'\xff':
                marker = f.read(1)
            size = int.from_bytes(f.read(2), 'big')
            if size < 2:
                break
            if marker in (b'\xc0', b'\xc1', b'\xc2'):
                _, height, width = struct.unpack('>BHH', f.read(5))
                return width, height
            f.seek(size-2, 1)
    raise ValueError(path)


def build(folder):
    document = json.loads((folder/'build.json').read_text(encoding='utf-8'))
    models = document['models']
    root = Path(os.environ.get('VEYR_ROOT', Path(__file__).resolve().parents[2]))
    catalog = root.parent/'veyr-wardrobe/catalog.json'
    roles = {}
    if catalog.is_file():
        roles = {r['id']:r['role'] for r in json.loads(catalog.read_text(encoding='utf-8'))['plates']}
    rows = []
    for code in sorted(models, key=lambda k:(k!='V115', k)):
        m = models[code]
        if not re.fullmatch('[A-Z]?[0-9]{3}', code) or m['code'] != code:
            raise ValueError(code)
        d = m['direction']
        if dimensions(folder/'views'/(code+'.jpg')) != (640,610):
            raise ValueError('Unexpected still size '+code)
        with (folder/'clips'/(code+'.mp4')).open('rb') as clip:
            if clip.read(12)[4:8] != b'ftyp':
                raise ValueError('Expected an MP4 clip '+code)
        if (folder/'rigged'/(code+'.glb')).stat().st_size != m['bytes']:
            raise ValueError('Model size mismatch '+code)
        rows.append(dict(id=code,p=m['people'],f=m['faction'],title=d['title'],cue=d['cue'],
                         role=roles.get(code,''),age=d['age_group'],left=d['left'],right=d['right'],
                         action=d['action'].replace('_',' ').capitalize(),stance=d['stance'].capitalize(),
                         face='new' if m['new_face'] else 'prior',method=METHOD[m['face']['face']],
                         side=m['pose']['weight_side'],tri=m['triangles'],bytes=m['bytes']))
    if not rows or sum(m['face']=='new' for m in rows)!=document['summary']['new_faces']:
        raise ValueError('Check face coverage')
    def options(field):
        return ''.join('<option>'+html.escape(x)+'</option>' for x in sorted({m[field] for m in rows}))
    page = PAGE.replace('@PEOPLE@',options('p')).replace('@FACTIONS@',options('f'))
    page = page.replace('@STANCES@',options('stance')).replace('@DRIVER@','' if 'V115' in models else 'hidden')
    page = page.replace('@DATA@',json.dumps(rows,separators=(',',':')).replace('<',r'\u003c'))
    (folder/'index.html').write_text(page,encoding='utf-8')
    print(len(rows),'cast entries with still, clip and model links')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    build(parser.parse_args().folder)
