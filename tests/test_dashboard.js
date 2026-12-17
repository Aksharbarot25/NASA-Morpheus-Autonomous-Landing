// Dependency-free smoke test of dashboard handlers using a minimal mock DOM.
// This checks JS behavior, not real browser appearance.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const html=fs.readFileSync(path.join(__dirname,'..','Morpheus_Landing_Lab.html'),'utf8');
const data=html.match(/<script id="data" type="application\/json">([\s\S]*?)<\/script>/)[1];
const code=html.match(/<script>\s*([\s\S]*?)<\/script>/)[1];
const noop=()=>{}, context=new Proxy({}, {get:(obj,p)=>obj[p]??noop,set:(obj,p,v)=>(obj[p]=v,true)});
const elements={};
function elem(id){
  if(!elements[id]){
    elements[id]={id,value:'',textContent:'',innerHTML:'',checked:id==='overlay',style:{},
      add(o){if(!this.value)this.value=o.value},getBoundingClientRect(){return {width:600,height:380}},
      getContext(){return context}};
  }return elements[id]
}
elem('data').textContent=data;elem('speed').value='1';
let animate;
const sandbox={document:{getElementById:elem},Option:function(t,v){this.text=t;this.value=v},
 devicePixelRatio:1,window:{addEventListener:noop},requestAnimationFrame:f=>animate=f,console,Math,JSON};
vm.runInNewContext(code,sandbox,{filename:'dashboard.js'});
assert.equal(elem('controller').value,'RL shaped');
assert.equal(elem('status').textContent,'PAUSED');
assert.match(elem('metricCards').innerHTML,/396\/400/);
elem('play').onclick();animate(10);animate(70);assert.equal(elem('status').textContent,'IN FLIGHT');
elem('controller').value='RL fixed target';elem('controller').onchange();
elem('scenario').value='combined';elem('scenario').onchange();
elem('scrub').oninput({target:{value:elem('scrub').max}});
assert.equal(elem('status').textContent,'HAZARD CONTACT');
elem('reset').onclick();assert.equal(elem('time').textContent,'0.0 model s');
console.log('Dashboard mock-DOM smoke test passed; live browser not exercised.');
