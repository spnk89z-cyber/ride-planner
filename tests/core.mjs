// Pure regression tests use production code, with network and UI dependencies mocked.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import {webcrypto} from 'node:crypto';

const html=fs.readFileSync(new URL('../app.html',import.meta.url),'utf8');
const cfg=JSON.parse(fs.readFileSync(new URL('../config.json',import.meta.url),'utf8'));
const sections=[
 ['const validPoint=','/* ---------- bike catalog'],
 ['function compat(c)','const stSearch='],
 ['function simulate()','function replan()'],
 ['function liveBatteryAt(x)','function passedStops()'],
 ['async function verifyUpdate(html,cfg)','async function checkUpdates(manual)'],
 ['function grpCode()','function joinGroup(code)'],
 ['function speedReading(','function startRide()'],
 ['function browserAI(messages','async function aiCall(messages'] // asynchronous declaration fixed below
];
sections[0][1]='/* ---------- bike catalog'; // includes city declaration; harmless in VM
sections[7][0]='async function browserAI(messages';
const extract=(a,b)=>{const i=html.indexOf(a),j=html.indexOf(b,i+a.length);assert(i>=0&&j>i,`Cannot find ${a}`);return html.slice(i,j)};
const base=vm.createContext({console,Date,Math,Number,TextEncoder,URL,Map,Uint8Array,crypto:webcrypto,setTimeout,clearTimeout,AbortController,
 BASE:'https://spnk89z-cyber.github.io/ride-planner/',R:null,PLAN:null,RIDE:null,STN:[],COMM:[],mine:[],notes:{},fav:{},stLoaded:true,SIG:[],SIGWAIT:20,
 S:{start:100,reserve:15,target:90,rest:0,unknown:false,dcPrice:22,acPrice:12,deviceAI:false},globalThis:null,
 prof:()=>({kwh:5.4,tank:12,kg:177}),isEV:()=>true,bikeCons:()=>[['ccs2',6.5],['socket',3.2]],
 num:(v,d,lo,hi)=>Number.isFinite(parseFloat(v))?Math.min(hi,Math.max(lo,parseFloat(v))):d,
 hav:(a,b)=>111.32*Math.hypot(b.lat-a.lat,b.lng-a.lng),effRange:()=>100,extFn:()=>()=>0,windFn:()=>()=>0,cruiseV:()=>49,modeCap:()=>65,rangeAt:v=>v<=50?100:60,
 pointAt:km=>({lat:12+km/250,lng:80+km/250}),stopMin:()=>25,depTime:()=>0,timeV:()=>50,sigBetween:()=>0,TX:()=>({stop:'Charging stop'}),
 projectOnRoute:(lat,lng)=>({along:(lat-12)*250,off:0}),esc:s=>String(s)
});base.globalThis=base;
vm.runInContext(sections.map(x=>extract(...x)).join('\n'),base);
const call=(code)=>vm.runInContext(code,base);
assert.equal(call("validPoint({lat:91,lng:12})"),false);
assert.equal(call("cleanStops([{lat:12,lng:80,name:'x'},{lat:13,lng:181,name:'y'}])"),null);
assert.equal(call("cleanCommunity([{lat:12,lng:80,kind:'ev',kw:'<img>'},{lat:100,lng:1}]).length"),1);
assert.equal(call("cleanCommunity([{lat:12,lng:80,kind:'ev',kw:'<img>'}])[0].kw"),null);
assert.equal(call("cleanReviews({a:[{r:1000,ph:['javascript:x','https://example.com/a.png']}]}).a[0].r"),5);
assert.equal(call("safeExternal('javascript:alert(1)')"),null);
assert.equal(call("safeExternal('https://example.com/')"),'https://example.com/');
assert.match(call("grpCode()"),/^[A-Z0-9]{12}$/);
assert.equal(call("compat({kind:'ev',comm:true,types:['type2']})"),false);
assert.equal(call("compat({kind:'ev',comm:true,types:[]})"),false);
assert.equal(call("(()=>{const a={kind:'ev',comm:true,types:['ccs2'],kw:2};compat(a);return a.use.kw})()"),2);
base.R={D:250,offline:false};
base.STN=[{id:'a',kind:'ev',name:'Station A',types:['ccs2'],lat:12.26,lng:80.26,along:65,off:0},{id:'bad',kind:'ev',types:['ccs2'],lat:12.3,lng:80.3,along:80,off:0},{id:'b',kind:'ev',types:['ccs2'],lat:12.52,lng:80.52,along:130,off:0},{id:'c',kind:'ev',types:['ccs2'],lat:12.78,lng:80.78,along:195,off:0}];base.notes.bad={s:'bad',t:Date.now()};
call('PLAN=simulate()');
assert.equal(base.PLAN.missing,0);assert.equal(base.PLAN.trust,'warn');assert.equal(base.PLAN.charges.some(c=>c.ch?.id==='bad'),false);
const first=base.PLAN.charges[0];base.RIDE={adj:0,along:first.km-0.01};const before=call('estBat()');base.RIDE.along=first.km+0.01;assert(call('estBat()')<=before);
base.STN=[];call('PLAN=simulate()');assert(base.PLAN.missing>0&&base.PLAN.conditional&&base.PLAN.trust==='bad');
base.S.start=12;call('PLAN=simulate()');assert.equal(base.PLAN.trust,'bad');
base.html=html;base.cfg=cfg;
assert(await call('verifyUpdate(html,cfg)'));assert.equal(await call('verifyUpdate(html+"x",cfg)'),false);assert.equal(await call('verifyUpdate(html,{...cfg,build:99})'),false);
assert.equal(await call('browserAI([], "", {})'),null);
assert.equal(call("speedReading({lat:12,lng:80,acc:5,t:10000},null,15,10000).speed"),54);
assert.equal(call("speedReading({lat:12,lng:80,acc:80,t:10000},null,15,10000).speed"),null);
assert.equal(call("speedReading({lat:12,lng:80,acc:5,t:10000},null,15,30000).speed"),null);
assert.equal(call("speedReading({lat:12,lng:80,acc:5,t:10000},null,0,10000).speed"),0);
assert(call("speedReading({lat:12.0001,lng:80,acc:5,t:10000},{lat:12,lng:80,acc:5,t:8000},null,10000).speed")>0);
assert(call("speedEnergy(10,90)>speedEnergy(10,45)"));
assert.equal(call("speedEnergy(0,100)"),0);
base.RIDE={energyPct:42,along:1000,adj:0};assert.equal(call('estBat()'),42);
console.log('Production planning, data validation, safe links, group code, OTA integrity, and AI fallback checks passed.');
