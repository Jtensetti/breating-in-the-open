"""Generate an offline wardrobe atlas from a verified portrait set and local renderings."""
from pathlib import Path
import argparse
import base64
import html
import json
import re

TEMPLATE = r'''<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="dark">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:">
<title>Veyr · The Wardrobe Atlas</title>
<style>
:root{color-scheme:dark;--ground:#121a1e;--plate:#243239;--ink:#f3ecdb;--soft:#aabdc1;--copper:#e0bb83;--rule:#35464c;--serif:Georgia,'Times New Roman',serif}
*{box-sizing:border-box}
body{margin:0;background:var(--ground);color:var(--ink);font:15px/1.5 system-ui,-apple-system,sans-serif}
body:has(dialog[open]){overflow:hidden}
[hidden]{display:none!important}
button,input,select{font:inherit;color:inherit;background:#182327;border:1px solid #465962;border-radius:4px;min-height:44px;padding:8px 14px}
button,select{cursor:pointer}
input::placeholder{color:var(--soft)}
button:hover,select:hover{border-color:var(--copper)}
button:focus-visible,select:focus-visible,input:focus-visible{outline:2px solid var(--copper);outline-offset:3px}
button:disabled{opacity:.42;cursor:default}
button[aria-pressed=true]{background:var(--copper);border-color:var(--copper);color:#152025}
main{width:min(1710px,93%);margin:auto}
header,footer,.line,.brand,.stats,.controls,.views{display:flex;align-items:center;gap:14px;justify-content:space-between}
header{margin-top:24px;padding-bottom:16px;border-bottom:1px solid var(--rule)}
.brand{font:26px var(--serif);letter-spacing:.23em;gap:10px}
.brand svg{height:30px;width:25px;color:var(--copper)}
.tag,.plate,footer,.counter,dt{font:600 11px/1.4 system-ui,sans-serif;letter-spacing:.13em;text-transform:uppercase;color:var(--soft)}
.plate{color:var(--copper);font-variant-numeric:tabular-nums;white-space:nowrap}
.intro{display:flex;justify-content:space-between;align-items:end;gap:18px;flex-wrap:wrap;padding:29px 0}
h1,h2,h3,p,dl,dd{margin:0}
h1,h2,.name,dd{font:normal clamp(38px,4.7vw,72px)/1.07 var(--serif);letter-spacing:-.03em}
.stats{gap:26px}.stats b{font:normal 27px/1.15 var(--serif);color:var(--copper);letter-spacing:0;display:block}
nav{display:grid;grid-template-columns:minmax(210px,1.8fr) repeat(3,minmax(135px,1fr)) auto;gap:10px}
nav>*{min-width:0;width:100%}
.search{display:flex;position:relative;align-items:center}
.search svg{position:absolute;left:13px;width:18px;pointer-events:none;color:var(--soft)}
input{padding-left:42px;width:100%;min-width:0}
.mini{border-color:transparent;background:transparent;color:var(--copper);padding-inline:10px}
.tools{margin:12px 0 15px;flex-wrap:wrap;gap:10px}
.controls{gap:6px;flex-wrap:wrap}
.controls button{font-size:13px;min-height:36px;padding:6px 12px}
#grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(204px,100%),1fr));gap:26px clamp(11px,1.35vw,22px);align-items:start}
.card{background:none;border:0;text-align:left;display:block;padding:0;width:100%;min-width:0}
.card:disabled{opacity:1}.card img{width:100%;aspect-ratio:416/576;display:block;background:var(--plate);object-fit:contain;outline:1px solid #ffffff0f;outline-offset:-1px}
.card:hover img{outline-color:var(--copper)}
.card:hover .name{color:var(--copper)}
.name{display:block;font-size:clamp(18px,1.35vw,24px);letter-spacing:-.025em;line-height:1.13;text-wrap:pretty;overflow-wrap:anywhere}
.card .line{margin:12px 0 6px;gap:7px;flex-wrap:wrap}
.card .tag,.card .plate{font-size:10px;letter-spacing:.105em}
.faction{display:block;margin-top:3px;color:var(--soft);font-size:13px}
footer{border-top:1px solid var(--rule);padding:22px 0 40px;margin-top:40px;line-height:1.6;flex-wrap:wrap;letter-spacing:.09em}
#empty{text-align:center;padding:12vh 0}
#empty p{margin-bottom:20px;color:var(--soft)}
dialog{background:var(--ground);color:var(--ink);border:1px solid var(--rule);border-radius:8px;padding:0;width:min(960px,95vw);max-width:100%;max-height:94vh;max-height:94dvh;overscroll-behavior:contain}
dialog::backdrop{background:#050a0de6}
.head{position:sticky;top:0;padding:10px 18px;background:var(--ground);border-bottom:1px solid var(--rule);z-index:2}
.head .controls button{font-size:21px;padding:5px 13px;line-height:1.2;min-height:42px;min-width:45px}
.detail{display:grid;grid-template-columns:1.05fr 1fr}
.figure{padding:0;background:#1a252a;min-width:0;display:flex;align-items:center;flex-direction:column;justify-content:center;gap:12px}
#portrait{display:block;width:100%;max-height:70vh;max-height:70dvh;object-fit:contain}
.views{justify-content:center;gap:6px;padding:0 12px 14px;font-size:14px}
.copy{display:flex;flex-direction:column;justify-content:center;padding:clamp(20px,3vw,40px);gap:18px}
h2{font-size:clamp(30px,3vw,45px);text-wrap:balance;margin:8px 0 12px}
.copy p{color:#d1dcda;text-wrap:pretty;font-size:15px}
h3{margin:0 0 6px;color:var(--copper)!important}
dl{display:grid;grid-template-columns:1fr 1fr;gap:12px;border-top:1px solid var(--rule);padding-top:17px}
dd{font-size:25px;margin-top:5px}
button.close{margin-left:6px;background:none;border-color:transparent;color:var(--copper)}
.role{font-size:14px;color:var(--soft)}
@media(max-width:890px){nav{grid-template-columns:repeat(3,minmax(0,1fr)) auto}.search{grid-column:1/-1}.detail{grid-template-columns:1fr}#portrait{max-height:50vh;max-height:50dvh}.intro{padding:22px 0}.stats{gap:18px}.stats b{font-size:21px}.stats>div{display:flex;align-items:center;gap:6px}.copy{gap:17px}dialog{width:min(560px,96vw)}.head{padding:8px 12px}#grid{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(max-width:590px){main{width:91%}.brand{font-size:21px}header{margin-top:14px;padding-bottom:12px}.tag,dt,.counter,.plate{font-size:10px}.intro{gap:12px}h1{font-size:38px}.stats{gap:10px;flex-wrap:wrap}.stats b{font-size:19px}.stats .tag{letter-spacing:.08em}nav{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}nav button,nav select{padding-inline:9px;font-size:14px}input{font-size:16px}#grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:22px 12px}.card .line{margin:9px 0 5px}.card .tag,.card .plate{font-size:9px}.card .faction{font-size:12px}.controls button{min-height:40px}.name{font-size:18px}.tools{margin:8px 0 13px}.counter{letter-spacing:.09em}.head{gap:4px}.head .controls{gap:4px}.head .controls button{min-width:39px;padding:5px 8px}.head .plate{letter-spacing:.06em}.copy{padding:19px}.copy p{font-size:14px}}
</style></head>
<body><main>
<header><div class="brand"><svg aria-hidden="true" viewBox="0 0 32 40" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M16 1 30 10 16 39 2 10Z M2 10 16 21 30 10 M16 1V39 M9 6 16 13 23 6"/></svg>VEYR</div><div class="tag">Character studies</div></header>
<div class="intro"><h1>The Wardrobe Atlas</h1><div class="stats">
<div class="tag"><b>213</b>Portraits</div><div class="tag"><b>8</b>Peoples</div><div class="tag"><b>4</b>Factions</div></div></div>
<nav id="picker" hidden aria-label="Filter the collection">
<div class="search"><svg aria-hidden="true" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.8"><circle cx="10" cy="10" r="7"/><path d="m15 15 7 7"/></svg><input id="query" type="search" placeholder="Search title or plate ID" aria-label="Search title or plate ID" autocomplete="off"></div>
<select id="faction" aria-label="Faction"><option value="">All factions</option>__FACTIONS__</select>
<select id="people" aria-label="People"><option value="">All peoples</option>__PEOPLES__</select>
<select id="role" aria-label="Role"><option value="">All roles</option>__ROLES__</select>
<button type="button" class="mini" id="reset">Clear filters</button>
</nav>
<div id="tools" class="tools line" hidden><span id="counter" role="status" class="counter"></span><div class="controls" aria-label="Sort order"><button id="curated" aria-pressed="true">Collection</button><button id="numbered" aria-pressed="false">Plate ID</button></div></div>
<div id="grid" aria-label="Portraits">__CARDS__</div>
<div id="empty" hidden><p>No portraits match those filters.</p><button id="restore">Show all portraits</button></div>

<footer><span>Idle poses · Software rendering · Studio lighting</span><span>Veyr &nbsp; / &nbsp; Wardrobe studies</span></footer>
</main>
<dialog id="study" aria-labelledby="heading"><div class="line head"><span class="plate" id="index"></span>
<div class="controls"><button id="prev" aria-label="Previous portrait" title="Previous portrait (left arrow)">←</button><button id="next" aria-label="Next portrait" title="Next portrait (right arrow)">→</button><button class="close" id="close" aria-label="Close portrait" title="Close (Escape)">×</button></div></div>
<div class="detail"><div class="figure"><img id="portrait" alt="">
<div class="views" id="views"><button id="front" aria-pressed="true">Front</button><button id="rear" aria-pressed="false">Back</button></div></div>
<div class="copy"><div><div id="affiliation" class="plate"></div><h2 id="heading" aria-live="polite"></h2><div class="role" id="identity"></div></div>
<div><h3 class="tag">Concept notes</h3><p id="notes"></p></div>
<div><h3 class="tag">Motion brief</h3><p id="motion"></p></div>
<div><h3 class="tag">Portrait detail</h3><p id="method"></p></div>
<dl><div><dt>Close rig triangles</dt><dd id="base"></dd></div><div><dt>Portrait triangles</dt><dd id="high"></dd></div></dl></div></div></dialog>
<script id="records" type="application/json">__RECORDS__</script>
<script>
'use strict';
const byId=id=>document.getElementById(id);
const entries=JSON.parse(byId('records').textContent);
const grid=byId('grid'), study=byId('study'), input=byId('query');
const pickers=['faction','people','role'];
const shown=count=>count.toLocaleString('en-US');
const text=(id,value)=>{byId(id).textContent=value};
let visible=[], current=0, rear=false, numbered=false, opener;
const index=entries.map((e,i)=>{
  const card=grid.children[i];
  const photo=card.querySelector('img');
  e.front=photo.getAttribute('src');e.back=photo.getAttribute('data-back');
  card.onclick=()=>openPortrait(e,card);card.disabled=false;
  return {entry:e,card,haystack:[e.id,e.title,e.people,e.faction,e.role,e.lineage,e.region].filter(Boolean).join(' ').toLowerCase()};
});
byId('tools').hidden=false;byId('picker').hidden=false;
function sortMode(value){
  numbered=value;
  byId('curated').setAttribute('aria-pressed',String(!value));
  byId('numbered').setAttribute('aria-pressed',String(value));
  render();
}
function render(){
  const terms=input.value.replace(/#/g,'').trim().toLowerCase().split(/\s+/).filter(Boolean);
  const list=index.filter(r=>terms.every(t=>r.haystack.includes(t)) && pickers.every(k=>!byId(k).value || r.entry[k]===byId(k).value));
  if(numbered)list.sort((a,b)=>a.entry.id.localeCompare(b.entry.id,'en',{numeric:true}));
  grid.replaceChildren(...list.map(r=>r.card));
  visible=list.map(r=>r.entry);
  byId('empty').hidden=visible.length!==0;
  text('counter',visible.length+' of '+entries.length);
}
function clearFilters(){input.value='';for(const k of pickers)byId(k).value='';render();input.focus()}
function angle(back){
  const e=visible[current];
  rear=Boolean(back && e.back);
  byId('portrait').src=rear?e.back:e.front;
  byId('portrait').alt=e.title+' · '+(rear?'rear view':'front view');
  byId('views').hidden=!e.back;
  byId('front').setAttribute('aria-pressed',String(!rear));
  byId('rear').setAttribute('aria-pressed',String(rear));
}
function change(amount){
  current=(current+amount+visible.length)%visible.length;
  const e=visible[current];
  text('index','Plate '+e.id+'   /   '+(current+1)+' of '+visible.length);
  text('affiliation',e.faction+'  ·  '+e.region);
  text('heading',e.title);text('identity',[e.people,e.role,e.lineage].filter(Boolean).join('  ·  '));
  text('notes',e.appearance);text('motion',e.motion_check);
  const methods=['Curved refinement and surface shading'];
  if(e.tailored)methods.push(shown(e.tailored)+' rebuilt sections');
  if(e.restored)methods.push(shown(e.restored)+(e.restored===1?' restored part':' restored parts'));
  if(e.cards)methods.push(shown(e.cards)+' fibre cards');
  text('method',methods.join(' · '));
  text('base',shown(e.base));text('high',shown(e.high));
  byId('prev').disabled=byId('next').disabled=visible.length===1;
  angle(rear);study.scrollTop=0;
}
function openPortrait(e,from){
  opener=from;current=visible.indexOf(e);rear=false;change(0);study.showModal();
  byId('close').focus({preventScroll:true});
}
input.oninput=render;for(const k of pickers)byId(k).onchange=render;
byId('curated').onclick=()=>sortMode(false);byId('numbered').onclick=()=>sortMode(true);
byId('reset').onclick=byId('restore').onclick=clearFilters;
byId('front').onclick=()=>angle(false);byId('rear').onclick=()=>angle(true);
byId('next').onclick=()=>change(1);byId('prev').onclick=()=>change(-1);
byId('close').onclick=()=>study.close();
study.onclose=()=>opener?.focus({preventScroll:true});
study.onclick=e=>{if(e.target===study){const r=study.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)study.close()}};
document.addEventListener('keydown',e=>{
  if(!study.open || e.ctrlKey || e.metaKey || e.altKey)return;
  if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();change(e.key==='ArrowRight'?1:-1)}
  if(e.key==='Escape'){e.preventDefault();study.close()}
});
render();
</script></body></html>'''

def image_uri(folder, stem):
    for suffix in ('.jpg','.png','.jpeg'):
        path=folder/(stem+suffix)
        if path.is_file():
            raw=path.read_bytes()
            if raw[:8]==b'\x89PNG\r\n\x1a\n' and raw[-8:-4]==b'IEND':
                mime='png'
            elif raw[:2]==b'\xff\xd8' and raw[-2:]==b'\xff\xd9':
                mime='jpeg'
            else:
                raise ValueError(f'Bad or truncated image {path}')
            return 'data:image/'+mime+';base64,'+base64.b64encode(raw).decode('ascii')
    raise FileNotFoundError(stem)

def static_card(row,front,back):
    # The entire collection stays visible in file previews that disable JavaScript.
    values={k:html.escape(v) for k,v in row.items() if isinstance(v,str)}
    rear=f' data-back="{back}"' if back else ''
    return f"""<button type="button" class="card" disabled><img src="{front}"{rear} loading="lazy" decoding="async" alt="">
<span class="line"><span class="plate">{values['id']}</span><span class="tag">{values['people']}</span></span>
<span class="name">{values['title']}</span><span class="faction">{values['faction']}</span></button>"""

def build(manifest, catalog, folder, dest):
    models=json.loads(manifest.read_text())['models']
    plates=json.loads(catalog.read_text())['plates']
    lookup={m['code']:m for m in models}
    if len(lookup)!=213 or len(models)!=213 or len(plates)!=213 or {p['id'] for p in plates}!=lookup.keys():
        raise ValueError('Expected corresponding sets of 213 unique portrait IDs')
    if len({p['people'] for p in plates})!=8 or len({p['faction'] for p in plates})!=4:
        raise ValueError('Unexpected collection counts')
    selected=('711','111','611','V108','212','411','312','512')
    def key(p):
        code=p['id']
        return selected.index(code) if code in selected else len(selected)
    rows=[]
    cards=[]
    rear_count=0
    for p in sorted(plates,key=key):
        code=p['id']
        m=lookup[code]
        if not re.fullmatch(r'[A-Z]?\d{3}',code) or m['people']!=p['people']:
            raise ValueError(f'Invalid plate or mismatched people {code}')
        r={k:p[k] for k in ('id','title','faction','role','lineage','region','people','appearance','motion_check')}
        r.update(base=m['base_triangles'],high=m['portrait_triangles'],cards=m['cards'],
                 tailored=len(m.get('tailored',[])),restored=len(m['restored']))
        rear=image_uri(folder,code+'-back')
        rear_count+=int(bool(rear))
        cards.append(static_card(r,image_uri(folder,code),rear))
        rows.append(r)
    page=TEMPLATE
    for field in ('faction','people','role'):
        labels=sorted({p[field] for p in plates})
        tags=''.join('<option>'+html.escape(label)+'</option>' for label in labels)
        page=page.replace('__'+field.upper()+'S__',tags)
    serialized=json.dumps(rows,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    dest.write_text(page.replace('__RECORDS__',serialized).replace('__CARDS__',''.join(cards)),encoding='utf-8')
    print(f'{len(rows)} front views, {rear_count} back views, {dest.stat().st_size:,} bytes at {dest}')

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for key in ('manifest','catalog','folder','dest'):
        cli.add_argument(key,type=Path)
    build(**vars(cli.parse_args()))
