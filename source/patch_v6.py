"""v6: learns your bike from dashboard readings; headwind/tailwind-aware battery and fuel planning."""
s = open('/home/claude/rp/www/app.src.html').read()


def R(a, b, cnt=1):
    global s
    assert s.count(a) >= 1, ('MISSING', a[:90])
    s = s.replace(a, b, cnt)


# 1. learned correction factor, applied to every range figure
R("function rangeAt(v){", """let LEARN=LS.get('rp.learn',{});
function learnRec(){return LEARN[bikeLabel()]||null}
function learnF(){const l=learnRec();return S.learn!==false&&l&&l.n>0?Math.max(0.6,Math.min(1.8,l.f)):1}
function rangeAt(v){return rangeAt0(v)/learnF()}
function rangeAt0(v){""")

# 2. wind along the route
R("&hourly=temperature_2m,precipitation_probability,wind_speed_10m,weather_code&daily=sunset",
  "&hourly=temperature_2m,precipitation_probability,wind_speed_10m,wind_direction_10m,weather_code&daily=sunset")
R("function depTime(){", """function windNear(p,at){if(!WX.length)return null;let best=null,bd=1e9;for(const w of WX){const d=hav(p,w);if(d<bd){bd=d;best=w}}if(!best||bd>150||!best.h||!best.h.wind_direction_10m)return null;const d=new Date(at);const key=`${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}T${String(d.getHours()).padStart(2,'0')}:00`;const i=best.h.time.indexOf(key);if(i<0)return null;return{w:+best.h.wind_speed_10m[i]||0,dir:+best.h.wind_direction_10m[i]||0}}
function windFn(per){if(!WX.length||!R||R.offline||S.wind===false)return()=>0;const vv=cruiseV(),vt=timeV(),dep=depTime(),D=R.D,st=Math.max(2,Math.min(5,D/60));const f=isEV()?evFit():null;
 const base=f?f.a+f.b*vv*vv:1;const km=[0],ex=[0];let acc=0;
 for(let k=0;k<D;k+=st){const k2=Math.min(D,k+st),a=pointAt(k),b=pointAt(k2);const w=windNear(a,dep+k/vt*36e5);let fac=1;
  if(w){const hw=0.6*w.w*Math.cos((w.dir-bearingOf(a,b))*Math.PI/180),u=vv+hw;fac=f?(f.a+f.b*u*Math.abs(u))/base:1+0.35*(u*Math.abs(u)/(vv*vv)-1);fac=Math.max(0.75,Math.min(1.6,fac))}
  acc+=(k2-k)*(fac-1)/per;km.push(k2);ex.push(acc)}
 return x=>interp(km,ex,x)}
function depTime(){""")
R("function simulate(){if(!R)return null;const D=R.D,per=effRange()/100,ext=extFn();",
  "function simulate(){if(!R)return null;const D=R.D,per=effRange()/100,ext0=extFn(),wnd=windFn(per),ext=x=>ext0(x)+wnd(x);")
R(" if(start<=reserve)warns.push(isEV()?",
  """ {const wp=wnd(D)/(D/per)*100;if(wp>=3)warns.push(`Headwinds on this route add about ${Math.round(wp)}% to ${isEV()?'battery':'fuel'} use. The plan already allows for it.`);else if(wp<=-3)warns.push(`Tailwinds help on this route: about ${Math.round(-wp)}% less ${isEV()?'battery':'fuel'} use, already in the plan.`)}
 if(start<=reserve)warns.push(isEV()?""")
R("Promise.allSettled([loadWeather(tok),loadAmenities(tok),loadHazards(tok)]).then(()=>{if(tok===planTok)renderPlan()})",
  "Promise.allSettled([loadWeather(tok),loadAmenities(tok),loadHazards(tok)]).then(()=>{if(tok===planTok)replan()})")

# 3. learning from dashboard readings during a ride
R("case'batok':if(RIDE&&PLAN){const v=num($('batIn').value,estBat(),0,100);RIDE.adj+=v-estBat();closeModal();renderHud();toast('Estimate updated')}break;",
  """case'batok':if(RIDE&&PLAN){const v=num($('batIn').value,estBat(),0,100);const est=estBat();let msg='Estimate updated';
  const rf=RIDE.ref,chg=rf&&PLAN.charges.some(c=>c.km>rf.along-0.5&&c.km<RIDE.along+0.5);
  if(S.learn!==false&&rf&&!chg&&RIDE.along-rf.along>=15){const pred=rf.b-est,act=rf.b-v;if(pred>=4&&act>0){const ratio=Math.max(0.5,Math.min(2,act/pred)),l=learnRec()||{f:1,n:0},al=Math.min(0.6,(RIDE.along-rf.along)/80)*(l.n<3?1:0.6);
   l.f=Math.max(0.6,Math.min(1.8,l.f*(1+(ratio-1)*al)));l.n++;l.t=Date.now();LEARN[bikeLabel()]=l;LS.set('rp.learn',LEARN);msg=`Learned from your bike: ${learnMsg()}`;replan();RIDE.adj=0;RIDE.adj=v-estBat()}else RIDE.adj+=v-est}
  else RIDE.adj+=v-est;
  RIDE.ref={along:RIDE.along,b:v};closeModal();renderHud();toast(msg)}break;
 case'learnreset':delete LEARN[bikeLabel()];LS.set('rp.learn',LEARN);replan();toast('Back to manufacturer figures');break;""")
R("function renderSpeedCard(){", """function learnMsg(){const l=learnRec();if(!l||!l.n)return'';const d=Math.round((l.f-1)*100);return Math.abs(d)<2?'it matches the manufacturer figures':`it uses about ${Math.abs(d)}% ${d>0?'more':'less'} than the manufacturer figures`}
function renderSpeedCard(){""")
R("Change cruising speed in Settings.</p>`}",
  """Change cruising speed in Settings.</p>`+(()=>{const l=learnRec();if(!l||!l.n)return`<p class="mut" style="font-size:12.5px;margin-top:6px">${ev?'While riding, tap the battery figure to type your dashboard reading.':'While riding, tap the fuel figure to type your fuel gauge reading.'} Two readings at least 15 km apart teach Ride Planner how your bike really performs.</p>`;return`<p style="font-size:13px;margin-top:8px"><b>Tuned to your bike:</b> ${learnMsg()} (${l.n} reading${l.n>1?'s':''}).${S.learn===false?' Turned off in Settings.':''} <button class="btn" style="padding:4px 10px;font-size:12px" data-act="learnreset">Reset</button></p>`})()}""")
R("""style="font-size:28px;text-align:center"><button class="btn p w" style="margin-top:12px" data-act="batok">Update estimate</button>""",
  """style="font-size:28px;text-align:center"><p class="mut" style="font-size:13px;margin:10px 0 0">Enter it again after 15 km or more and Ride Planner learns how your bike really performs.</p><button class="btn p w" style="margin-top:12px" data-act="batok">Update estimate</button>""")
R("RIDE={t0:Date.now(),dist:0,", "RIDE={ref:null,t0:Date.now(),dist:0,")
R("ferry:false,speedTips:true,", "ferry:false,speedTips:true,learn:true,wind:true,")
R("['speedTips','Warn when speed drains battery or fuel','tog'],",
  "['speedTips','Warn when speed drains battery or fuel','tog'],['learn','Learn from my dashboard readings','tog'],['wind','Allow for wind in the plan','tog'],")

# 4. what's new
R("const CHANGES={5:[", "const CHANGES={6:['Learns your bike: type your dashboard battery or fuel twice on a ride and every estimate adjusts to how your bike really performs','Headwinds and tailwinds along the route now change battery and fuel estimates'],5:[")
open('/home/claude/rp/www/app.src.html', 'w').write(s)
print('v6 patched')
