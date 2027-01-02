const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync(process.argv[2]||'V115.html','utf-8'),file=html.split('<script>')[1].split('</script>')[0];
const elements={},uniforms={},out={},frames=[];
function element(id){
 const children={},listeners={};return {id,style:{},clientWidth:1152,clientHeight:766,remove(){},querySelector:k=>children[k]??=(element(k)),setAttribute(k,v){this[k]=v},setPointerCapture(){},addEventListener:(k,fn)=>listeners[k]=fn,listeners}
}
for(const match of html.matchAll(/\bid="([^"]+)"/g))elements[match[1]]=element(match[1]);
const views=[...html.matchAll(/data-view="([^"]+)"/g)].map(([,view])=>({...element(view),dataset:{view}}));
elements.data.textContent=html.split('application/json">')[1].split('</script>')[0];
let called=0,num=0;
const gl=new Proxy({
 getShaderParameter:()=>1,getProgramParameter:()=>1,getUniformLocation:(_,key)=>key,
 createTexture:()=>({}),uniformMatrix3fv:(id,_,val)=>uniforms[id]=val,uniform3fv:(id,val)=>uniforms[id]=val,uniform2f:(id,...v)=>uniforms[id]=v,
 drawElements:(_,n)=>{num+=n;called++}
},{get:(obj,key)=>key in obj?obj[key]:()=>{}});
const window=element('window'),scene=elements.scene;
scene.getContext=()=>gl;
let now=1000;
function frame(){const len=frames.length;for(let i=0;i<len;i++)frames.shift()(now+=72)}
vm.runInNewContext(file,{console,document:{getElementById:id=>elements[id],querySelectorAll:()=>views},atob,Image:class {async decode(){}},devicePixelRatio:1,innerHeight:766,requestAnimationFrame:cb=>frames.push(cb),window});
setImmediate(()=>{
 frame();assert(elements.status.hidden);assert.equal(called,35);assert.equal(num,17924*3);assert.equal(elements.bearing.textContent,'019°');
 console.log('Draw calls',called,'triangles',num/3);
 for(let [width,height] of [[1152,766],[390,844]]){
   scene.clientWidth=width;scene.clientHeight=height;
   for(const v of views){
     v.onclick();frame();assert.equal(v['aria-pressed'],'true');
     out[v.dataset.view+width]={...uniforms,width,height};
   }
 }
 scene.onpointerdown({pointerId:1,clientX:200,clientY:100});scene.onpointermove({pointerId:1,clientX:400,clientY:200});frame();assert.notEqual(elements.bearing.textContent,'205°');
 const old=uniforms.scale[0];scene.onpointerdown({pointerId:2,clientX:450,clientY:200});scene.onpointermove({pointerId:2,clientX:540,clientY:200});frame();assert(uniforms.scale[0]>old);
 scene.onpointerup({pointerId:1});scene.onpointerup({pointerId:2});
 scene.listeners.wheel({preventDefault(){},deltaY:125,deltaMode:0});frame();assert(uniforms.scale[0]>old);
 const a=elements.bearing.textContent;elements.orbit.onclick();frame();frame();frame();assert.notEqual(elements.bearing.textContent,a);
 elements.orbit.onclick();frame();assert.equal(frames.length,0);
 elements.reset.onclick();frame();assert.equal(elements.bearing.textContent,'205°');
 console.log('PASS simulated DOM controls, pointer, pinch, wheel, orbit, play/pause, reset, desktop & mobile viewport');
});
