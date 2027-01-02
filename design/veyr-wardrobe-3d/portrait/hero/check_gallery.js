const fs=require('fs'),vm=require('vm'),assert=require('node:assert/strict');
const html=fs.readFileSync(process.argv[2],'utf8');
if(/__[A-Z]+__/.test(html))throw Error('Missing replacement');
let nodes={},listeners={},focus;
function create(){return {children:[],value:'',open:false,setAttribute(k,v){this[k]=v},appendChild(o){this.children.push(o)},replaceChildren(...args){this.children=args},showModal(){this.open=true},close(){this.open=false;this.onclose?.()},focus(){focus=this}}}
for(let id of html.matchAll(/\bid="([^"]+)"/g))nodes[id[1]]=create();
nodes.records.textContent=html.split('<script id="records" type="application/json">')[1].split('</script>')[0];
let raw=JSON.parse(nodes.records.textContent);
assert.equal(raw.length,213);
const images=[...html.matchAll(/class="card" disabled><img src="([^"]+)"(?: data-back="([^"]+)")?/g)];
assert.equal(images.length,213);
assert.equal(new Set(images.flatMap(m=>[m[1],m[2]])).size,426);
assert.equal(raw.filter(e=>e.tailored||e.restored).length,52);
assert.equal(raw.filter(e=>e.cards>0).length,153);
assert.equal(raw.reduce((sum,e)=>sum+e.cards,0),440781);
assert.equal(new Set(raw.map(r=>r.id)).size,213);
const path=require('node:path');

for(const [i,m] of images.entries()) {
  const button=create(), front=m[1],back=m[2]||null;
  assert.ok(back);
  if(process.argv[3]){
    for (const [view,suffix] of [[front,'.jpg'],[back,'-back.jpg']]) {
      const file=path.join(process.argv[3],raw[i].id+suffix);
      assert.ok(fs.readFileSync(file).equals(Buffer.from(view.split(',')[1],'base64')),file);
    }
  }
  button.querySelector=()=>({getAttribute:key=>key==='src'?front:back});
  nodes.grid.appendChild(button);raw[i].front=front;raw[i].back=back;
}
let doc={getElementById:id=>nodes[id],createElement:create,addEventListener:(type,fn)=>listeners[type]=fn};
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],{document:doc});
const press=key=>listeners.keydown({key,preventDefault(){}});
const count=()=>nodes.grid.children.length;
assert.equal(count(),213);
nodes.grid.children[0].onclick();
assert.equal(nodes.heading.textContent,'The Tracker in the Snow Pass');
assert.equal(nodes.portrait.src,raw[0].front);
assert.equal(nodes.study.open,true);
if(raw[0].back){nodes.rear.onclick();assert.equal(nodes.portrait.src,raw[0].back)}
press('ArrowRight');assert.equal(nodes.heading.textContent,raw[1].title);
press('ArrowLeft');press('ArrowLeft');assert.equal(nodes.heading.textContent,raw[212].title);
press('Escape');assert.equal(nodes.study.open,false);assert.equal(focus,nodes.grid.children[0]);
nodes.faction.value='Skeld Watch';nodes.faction.onchange();assert.equal(count(),56);
nodes.people.value='Foxfolk';nodes.people.onchange();
assert.equal(count(),raw.filter(x=>x.faction==='Skeld Watch'&&x.people==='Foxfolk').length);
nodes.role.value='Woman';nodes.role.onchange();
assert.equal(count(),raw.filter(x=>x.faction==='Skeld Watch'&&x.people==='Foxfolk'&&x.role==='Woman').length);
nodes.query.value='#711';nodes.query.oninput();assert.equal(count(),1);
nodes.grid.children[0].onclick();assert.equal(nodes.next.disabled,true);nodes.close.onclick();
nodes.query.value='__missing__';nodes.query.oninput();assert.equal(count(),0);assert.equal(nodes.empty.hidden,false);
nodes.restore.onclick();assert.equal(count(),213);assert.equal(nodes.empty.hidden,true);
nodes.numbered.onclick();nodes.grid.children[0].onclick();assert.ok(nodes.index.textContent.startsWith('Plate 111'));nodes.close.onclick();
nodes.curated.onclick();
for(let i=0;i<raw.length;i++){
 nodes.grid.children[i].onclick();let r=raw[i];
 assert.equal(nodes.portrait.src,r.front);
 assert.equal(nodes.views.hidden,!r.back);
 if(r.back){nodes.rear.onclick();assert.equal(nodes.portrait.src,r.back)}
 assert.equal(nodes.motion.textContent,r.motion_check);
 assert.equal(nodes.method.textContent.includes('fibre cards'),Boolean(r.cards));
 assert.equal(nodes.method.textContent.includes('rebuilt sections'),Boolean(r.tailored));
 assert.equal(nodes.method.textContent.includes('restored part'),Boolean(r.restored));
 assert.equal(nodes.heading.textContent,r.title);
 assert.equal(nodes.base.textContent,r.base.toLocaleString('en-US'));
 assert.equal(nodes.high.textContent,r.high.toLocaleString('en-US'));
 nodes.close.onclick()
}
console.log('PASS · DOM fixture ·',raw.length,'entries ·',raw.filter(e=>e.back).length,'rear views');
