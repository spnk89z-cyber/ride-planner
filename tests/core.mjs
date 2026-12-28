// Pure regression tests use production code, with network and UI dependencies mocked.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import {webcrypto} from 'node:crypto';

const html=fs.readFileSync(new URL('../app.html',import.meta.url),'utf8');
const cfg=JSON.parse(fs.readFileSync(new URL('../config.json',import.meta.url),'utf8'));
const sections=[
 ['const validPoint=','/* ---------- bike catalog'],
 ['const cleanNum=','function backupData()'],
 ['function readBackup(text)','const nowData='],
 ['function compat(c)','const stSearch='],
 ['function serverPrice(k)','function replan()'],
 ['function liveBatteryAt(x)','function passedStops()'],
 ['function sha256Fallback(bytes)','function updateCanApply()'],
 ['function grpCode()','function joinGroup(code)'],
 ['function speedReading(','function startRide()'],
 ['function hazardTrace(','async function loadHazards('],
 ['function crashImpactCandidate(','function crashGpsTick('],
 ['function browserAI(messages','async function aiCall(messages'],
 ['const WX_INTERVAL=','async function loadAmenities'],
 ['const WCODE=','function amenNear'] // asynchronous declaration fixed below
];
sections[0][1]='/* ---------- bike catalog'; // includes city declaration; harmless in VM
sections.find(x=>x[0]==='function browserAI(messages')[0]='async function browserAI(messages';
const extract=(a,b)=>{const i=html.indexOf(a),j=html.indexOf(b,i+a.length);assert(i>=0&&j>i,`Cannot find ${a}`);return html.slice(i,j)};
const base=vm.createContext({console,Date,Math,Number,TextEncoder,URL,Map,Uint8Array,crypto:webcrypto,setTimeout,clearTimeout,AbortController,
 BASE:'https://spnk89z-cyber.github.io/ride-planner/',R:null,PLAN:null,RIDE:null,STN:[],COMM:[],mine:[],notes:{},fav:{},stLoaded:true,SIG:[],SIGWAIT:20,
 CFG:{},DEF:{dcPrice:22,acPrice:12,fuelPrice:105},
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
assert(await call('verifyUpdate(html,cfg)'));
assert.equal(call("sha256Fallback(new TextEncoder().encode('abc'))"),'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad');
assert.equal(call("sha256Fallback(new TextEncoder().encode(''))"),'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855');
base.crypto={};assert(await call('verifyUpdate(html,cfg)'));base.crypto=webcrypto;
assert.equal(call("weatherSamples(8,pointAt).length"),3);
assert.equal(call("weatherSamples(1500,pointAt).length"),24);
assert.equal(call("weatherEta(60,0,0,60,[{km:30,min:20}],0)"),80*60e3);
assert.equal(call("weatherEta(60,40,0,60,[{km:30,min:20}],0)"),20*60e3);
assert.equal(call("wxFor({h:{time:[3600],temperature_2m:[null],precipitation_probability:[80],weather_code:[61]}},3600000).t"),null);
assert.equal(call("wxFor({h:{time:[3600],precipitation_probability:[80]}},7200000)"),null);
assert.equal(call("wxHazard({pp:80,c:61}).kind"),'rain');
assert.equal(call("wxHazard({pp:20,c:95}).kind"),'storm');
assert.equal(call("wxHazard({g:55,c:1}).kind"),'wind');
assert.equal(call("wxHazard({vis:400,c:1}).kind"),'visibility');
assert.equal(call("wxHazard({pp:null,c:null,t:null,w:null,g:null,vis:null})"),null);
assert.equal(await call('verifyUpdate(html+"x",cfg)'),false);assert.equal(await call('verifyUpdate(html,{...cfg,build:99})'),false);
assert.equal(await call('browserAI([], "", {})'),null);
assert.equal(call("speedReading({lat:12,lng:80,acc:5,t:10000},null,15,10000).speed"),54);
assert.equal(call("speedReading({lat:12,lng:80,acc:80,t:10000},null,15,10000).speed"),null);
assert.equal(call("speedReading({lat:12,lng:80,acc:5,t:10000},null,15,30000).speed"),null);
assert.equal(call("speedReading({lat:12,lng:80,acc:5,t:10000},null,0,10000).speed"),0);
assert.equal(call("speedReading({lat:12.0002,lng:80,acc:5,t:10000},{lat:12,lng:80,acc:5,t:8000},0,10000).km"),0);
assert.equal(call("speedReading({lat:12.0002,lng:80,acc:5,t:10000},{lat:12,lng:80,acc:5,t:8000},0,10000).speed"),0);
assert.equal(call("dashboardComparison(7,3)"),7);
assert.equal(call("dashboardComparison(54,3)"),57);
assert.equal(call("dashboardComparison(0,3)"),0);
assert.equal(call("dashboardComparison(null,3)"),null);
assert.equal(call("hazardTrace([[12,80],[12.001,80],[12.001,80.001],[12.002,80.001]]).coords.length"),4);
assert.equal(call("hazardTrace([[12,80],[12.001,80],[12.002,80]]).coords.length"),2);
assert.equal(call("signalCandidate({type:'node',id:12,tags:{highway:'traffic_signals'}},{off:.04},new Set([12]))"),true);
assert.equal(call("signalCandidate({type:'node',id:12,tags:{highway:'traffic_signals'}},{off:.04},new Set())"),false);
assert.equal(call("signalCandidate({type:'node',id:12,tags:{highway:'crossing',crossing:'traffic_signals'}},{off:.01},new Set())"),false);
assert.equal(call("mergeSignals([{lat:12,lng:80,along:1},{lat:12.0001,lng:80,along:1.01,exact:true},{lat:12.0006,lng:80,along:1.07}]).length"),2);
assert.equal(call("crashImpactCandidate(2,10000,0,35,100,5000)"),null);
assert.equal(call("crashImpactCandidate(9,10000,0,0,100,5000)"),null);
assert.equal(call("crashImpactCandidate(9,10000,0,35,5000,5000)"),null);
assert.equal(call("(()=>{let c=crashImpactCandidate(9,10000,0,35,100,5000);let x;for(let now=11000;now<=21000;now+=2000){x=crashConfirmFix(c,0,now,5,now);c=x.candidate}return x.alert})()"),true);
assert.equal(call("(()=>{let c=crashImpactCandidate(9,10000,0,35,100,5000);return crashConfirmFix(c,35,16000,5,16000).candidate})()"),null);

assert(call("speedReading({lat:12.0001,lng:80,acc:5,t:10000},{lat:12,lng:80,acc:5,t:8000},null,10000).speed")>0);
assert(call("speedEnergy(10,90)>speedEnergy(10,45)"));
assert.equal(call("speedEnergy(0,100)"),0);
// Prices: rider's own figure, then the station's listed price, then the server figure.
base.CFG={prices:{dcPrice:21,acPrice:'x'}};base.S.dcPrice=22;
assert.equal(call("priceFor('dcPrice',{price:'₹18.99-23/kWh'})"),23);assert.equal(call("priceFor('dcPrice',{price:'₹1/kWh'})"),21);
assert.equal(call("priceFor('dcPrice',null)"),21);assert.equal(call("priceFor('acPrice')"),12);
base.S.dcPrice=30;assert.equal(call("priceFor('dcPrice',{price:'₹14/kWh'})"),30);base.S.dcPrice=22;
// Charging networks: open dataset tiles, plug rules, network filter and duplicate sites.
base.RIDE=null;base.S.netOff=[];
base.tile={ops:['Tata Power','Ather','Shell Recharge'],s:[[12.1,80.1,'Tata <b>Hub</b>',0,1,60,'₹21/kWh',2],[12.2,80.2,'Grey',0,0,0,'',1],[12.3,80.3,'Ather point',1,8,0,'',1],[12.4,80.4,'Shell',2,32,50,'',1],[99,80,'Bad',0,1,0,'',1],null]};
assert.equal(call("cleanTile(tile).length"),4);assert.equal(call("cleanTile({}).length"),0);
assert.equal(call("cleanTile(tile).map(c=>compat(c)).join()"),'true,false,false,false');
assert.equal(call("cleanTile(tile).map(c=>(compat(c),unverified(c))).join()"),'false,true,false,false');
assert.equal(call("cleanTile(tile).map(netOf).join()"),'tata,tata,ather,shell');
assert.equal(call("netOf({op:'eDrive BPCL',name:'Shell colony pump'})"),'bpcl');assert.equal(call("netOf({op:'',name:'Bharath stores'})"),'other');
base.S.netOff=['tata'];assert.equal(call("cleanTile(tile).some(c=>compat(c)||unverified(c))"),false);
assert.equal(call("compat({kind:'ev',mine:true,op:'Tata Power',types:['ccs2']})"),true);base.S.netOff=[];
base.osm=[{id:'n1',kind:'ev',name:'Charging station',op:'',types:[],unk:true,lat:12.1003,lng:80.1}];
base.merged=call("mergeStations(osm,cleanTile(tile))");assert.equal(base.merged.length,4);
assert.equal(base.merged[0].id,'n1');assert.equal(base.merged[0].unk,false);assert.equal(base.merged[0].types.join(),'ccs2');assert.equal(base.merged[0].op,'Tata Power');
const index=JSON.parse(fs.readFileSync(new URL('../stations/index.json',import.meta.url),'utf8'));let rows=0;
for(const k of index.tiles){base.tile=JSON.parse(fs.readFileSync(new URL(`../stations/${k}.json`,import.meta.url),'utf8'));const n=call('cleanTile(tile).length');assert.equal(n,base.tile.s.length,k);rows+=n}
assert.equal(rows,index.count);
base.RIDE={energyPct:42,along:1000,adj:0};assert.equal(call('estBat()'),42);
// Backups come from files and other apps, so every field is untrusted.
base.DEF={range:'',lang:'en',voice:true,rider:80,geminiKey:'',localAIUrl:'',sos:'',crash:false,bike:null};
base.IN=JSON.stringify({format:'ride-planner-export',version:2,rides:[{date:1766900000000,km:'<img src=x onerror=1>'},{date:1766900000000,km:12.5,max:'<b>',from:5},null],
 bike:{mk:'<b>Raptee',md:'T30',t:'ev',kwh:5.4,kg:177,modes:[['Comfort',150,65]],con:[['bad',1],['ccs2',6.5]]},settings:{lang:'"><script>',voice:'yes',rider:83,geminiKey:'k',localAIUrl:'https://evil.example',sos:'1',crash:true},favourites:JSON.parse('{"__proto__":{"x":1},"n1":1}')});
const back=JSON.parse(call("JSON.stringify(readBackup(IN))"));
assert.equal(back.rides.length,1);assert.equal(back.skipped,2);assert.equal(back.rides[0].max,0);assert.equal(back.rides[0].from,'');
assert.equal(back.bike.mk,'bRaptee');assert.deepEqual(back.bike.con,[['ccs2',6.5]]);
assert.deepEqual(back.settings,{rider:83});assert.deepEqual(back.fav,{n1:1});
for(const bad of ["'{}'","'x'","'{\"format\":\"ride-planner-export\",\"version\":3}'"])assert.throws(()=>call(`readBackup(${bad})`));
assert.equal(call("(()=>{const b=readBackup(IN),n={rides:[{date:1,km:1}],saved:[],places:[],mine:[],recent:[],cams:[],fav:{},notes:{},learned:{}};const m=mergeBackup(n,b);return mergeBackup({...n,rides:m.rides},b).rides.length})()"),2);
console.log('Production planning, backup, data validation, safe links, group code, OTA integrity, and AI fallback checks passed.');
