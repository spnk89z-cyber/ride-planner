"""v5: manufacturer-calibrated speed vs range, mode speed caps, Raptee 30-min CCS2, speed-drain alerts, sunset warning."""
s = open('/home/claude/rp/www/app.src.html').read()


def R(a, b, cnt=1):
    global s
    assert s.count(a) >= 1, ('MISSING', a[:90])
    s = s.replace(a, b, cnt)


# 1. catalog: [mode, real-world range km, mode top speed km/h] from manufacturer figures and Indian road tests
OLD_EV = s[s.index(" E('Raptee','T30'"):s.index(" P('Royal Enfield','Classic 350'")]
NEW_EV = """ E('Raptee','T30',5.4,177,[['Comfort',150,65],['Power',100,100],['Sprint',78,135]],[['ccs2',6.5],['socket',3.2]]),
 E('Ultraviolette','F77 Mach 2 Recon',10.3,207,[['Glide',266,90],['Combat',209,135],['Ballistic',186,155]],[['socket',3.0]]),
 E('Ola','S1 Pro (4 kWh)',4,116,[['Eco',180,45],['Normal',143,70],['Sports',115,85],['Hyper',100,115]],[['ola',8],['socket',0.75]]),
 E('Ola','Roadster X (4.5 kWh)',4.5,125,[['Eco',165,42],['Normal',130,80],['Sports',110,118]],[['socket',0.75]]),
 E('Ather','450X (3.7 kWh)',3.7,111,[['SmartEco',130,50],['Sport',90,90],['Warp',85,90]],[['ather',3.3],['socket',0.7]]),
 E('Ather','Rizta Z (3.7 kWh)',3.7,119,[['SmartEco',125,50],['Zip',105,80]],[['ather',3.3],['socket',0.7]]),
 E('TVS','iQube S (3.4 kWh)',3.4,118,[['Eco',105,45],['Power',75,78]],[['socket',0.95]]),
 E('Bajaj','Chetak 3501',3.5,134,[['Eco',125,45],['Sport',105,73]],[['socket',0.95]]),
 E('Hero Vida','V2 Pro',3.94,124,[['Eco',125,40],['Ride',94,65],['Sport',75,90]],[['socket',0.65]]),
 E('Revolt','RV400',3.24,108,[['Eco',150,45],['Normal',100,65],['Sport',80,85]],[['socket',0.9]]),
 E('Oben','Rorr',4.4,147,[['Eco',120,50],['City',90,70],['Havoc',70,100]],[['socket',1.0]]),
 E('Simple Energy','One (5 kWh)',5,134,[['Eco',180,45],['Ride',150,65],['Air',100,85],['Sonic',65,105]],[['socket',0.75]]),
"""
s = s.replace(OLD_EV, NEW_EV)
R("const CON={ccs2:'CCS2',", "const EST={'Ola S1 Pro (4 kWh)':'Sports and Hyper ranges estimated','Ola Roadster X (4.5 kWh)':'Eco and Sports ranges estimated','Bajaj Chetak 3501':'mode ranges estimated from road tests','Hero Vida V2 Pro':'Ride and Sport ranges estimated'};\nconst CON={ccs2:'CCS2',")

# 2. speed model calibrated per bike from its own mode figures
R("function baseRange(){", """function evFit(p){p=p||prof();const key=p.mk+p.md+p.kwh+JSON.stringify(p.modes);if(evFit.k===key)return evFit.v;
 const pts=(p.modes||[]).map(m=>({x:(Math.min(m[2]||60,130)*0.75)**2,w:num(p.kwh,4,0.5,40)*1000/Math.max(10,m[1])}));let a,b;
 if(pts.length>=2){const n=pts.length,mx=pts.reduce((s,q)=>s+q.x,0)/n,mw=pts.reduce((s,q)=>s+q.w,0)/n;const sxx=pts.reduce((s,q)=>s+(q.x-mx)**2,0),sxw=pts.reduce((s,q)=>s+(q.x-mx)*(q.w-mw),0);b=sxx>0?sxw/sxx:0;a=mw-b*mx}
 if(!(b>0.0008)){b=0.006;const q=pts[0]||{x:2025,w:30};a=q.w-b*q.x}a=Math.max(8,a);evFit.k=key;evFit.v={a,b};return evFit.v}
function whAt(v){const f=evFit();return f.a+f.b*Math.max(15,v)**2}
function modeCap(){const p=prof();if(p.t!=='ev')return 999;const m=p.modes.find(x=>x[0]===S.mode)||p.modes[0];return m[2]||999}
function cruiseV(){const auto=isEV()?Math.round(Math.min(modeCap(),130)*0.75):65;const v=parseFloat(S.cruise)>0?num(S.cruise,65,15,150):auto;return Math.max(10,Math.min(v,modeCap()))}
function timeV(){let v=cruiseV();if(R&&!R.offline&&R.dur>0)v=Math.min(v,R.D/(R.dur/60));return Math.max(10,v)}
function iceFactor(v){const d=x=>0.015*massKg()*9.81+0.5*1.2*0.42*(x/3.6)**2;return Math.min(1.1,Math.pow(d(60)/d(Math.max(20,v)),0.55))}
function rangeAt(v){const p=prof();if(p.t==='ev'){let r=num(p.kwh,4,0.5,40)*1000/whAt(v);if(parseFloat(S.range)>0){const m=p.modes.find(x=>x[0]===S.mode)||p.modes[0];r*=num(S.range,100,20,2000)/(num(p.kwh,4,0.5,40)*1000/whAt(Math.min(m[2]||60,130)*0.75))}return r}
 if(parseFloat(S.range)>0)return num(S.range,100,20,2000)*iceFactor(v);return p.tank*p.kmpl*({gentle:1.1,normal:1,spirited:0.85}[S.style]||1)*iceFactor(v)}
function baseRange(){return rangeAt(cruiseV())}
function baseRangeOld(){""")

# 3. simulate uses capped speed
R("const v=Math.max(10,Math.min(R.offline?99:(R.D/(R.dur/60)),num(S.cruise,65,15,150)));", "const v=timeV();")
R("return{D,per,start,reserve,target,charges,rests,events,final,dep,arrive,v,", "return{vE:cruiseV(),D,per,start,reserve,target,charges,rests,events,final,dep,arrive,v,")
R("cruise:65,rest:60,", "cruise:'',rest:60,")
R("['cruise','Cruising speed (km/h)','num'],", "['cruise','Cruising speed (km/h)','num','','Blank = typical for your riding mode'],")
R("const charges=[],segs=[{p0:0,b0:start}],warns=[];let pos=0,b=start;",
  "const charges=[],segs=[{p0:0,b0:start}],warns=[];let pos=0,b=start;\n if(isEV()&&parseFloat(S.cruise)>modeCap()+2)warns.push(`${S.mode||'This'} mode limits speed to about ${modeCap()} km/h, so times and range use ${modeCap()} km/h. Switch mode to ride faster (it uses more battery).`);\n {const vv=cruiseV(),slow=Math.min(55,vv);if(vv>=65){const extra=Math.round(rangeAt(slow)-rangeAt(vv));if(extra>=8)warns.push(isEV()?`At about ${Math.round(vv)} km/h the battery drains faster: about ${Math.round(rangeAt(vv)/(1+({solo:0,pillion:.12,luggage:.05,both:.17}[S.load]||0)))} km per charge. Riding at ${slow} km/h would add about ${extra} km of range.`:`At about ${Math.round(vv)} km/h your bike uses more fuel; riding near ${slow} km/h would add about ${extra} km per tank.`)}}")

# 4. Raptee migration + catalog refresh for stored bikes
R("applyLang();bikeUI();readHash();", "if(+S.cruise===65&&!LS.get('rp.cruiseSet',false)){S.cruise='';saveS()}\n{const cb=S.bike&&BIKES.find(x=>x.mk===S.bike.mk&&x.md===S.bike.md&&x.t==='ev');if(cb){S.bike.modes=JSON.parse(JSON.stringify(cb.modes));if(S.bike.mk==='Raptee'){const c=(S.bike.con||[]).find(x=>x[0]==='ccs2');if(c&&c[1]<6.5)c[1]=6.5}if(!S.bike.modes.find(m=>m[0]===S.mode))S.mode=S.bike.modes[0][0];saveS()}}\napplyLang();bikeUI();readHash();")

# 5. speed vs range card
R("  <div class=\"brief\" id=\"brief\" hidden></div>", "  <div class=\"card\" id=\"spdCard\" style=\"margin-top:12px\"></div>\n  <div class=\"brief\" id=\"brief\" hidden></div>")
R("function drawChart(){", """function renderSpeedCard(){const el=$('spdCard');if(!el||!PLAN)return;const p=prof(),ev=isEV();const lf={solo:1,pillion:ev?1.12:1.08,luggage:ev?1.05:1.04,both:ev?1.17:1.12}[S.load]||1;
 const top=ev?Math.max(...p.modes.map(m=>m[2]||60)):130;const sp=[40,50,60,70,80,90,100,110,120,130].filter(x=>x<=top+5);const vv=Math.round(cruiseV());const mx=Math.max(...sp.map(x=>rangeAt(x)))/lf;
 el.innerHTML=`<b>Speed and ${ev?'range':'mileage'}</b><p class="mut" style="font-size:13px;margin:4px 0 10px">${ev?`Faster riding drains the battery quicker because air resistance grows with the square of speed. Figures are calibrated from ${esc(p.mk)}'s range for each riding mode${EST[bikeLabel(p)]?' ('+esc(EST[bikeLabel(p)])+')':''}.`:'Fuel use also rises at high speed. This is a physics-based estimate.'}</p>`+sp.map(x=>{const r=rangeAt(x)/lf;const on=Math.abs(x-vv)<5;return`<div style="display:grid;grid-template-columns:64px minmax(0,1fr) 64px;gap:8px;align-items:center;margin:4px 0;font-size:13.5px;${on?'font-weight:800':''}"><span>${x} km/h</span><span style="height:10px;border-radius:5px;background:var(--line);overflow:hidden"><i style="display:block;height:100%;width:${Math.round(r/mx*100)}%;background:${on?'var(--acc)':'var(--brand)'}"></i></span><span style="text-align:right">${Math.round(r)} km</span></div>`}).join('')+`<p class="mut" style="font-size:12.5px;margin-top:6px">Your plan uses about ${vv} km/h${ev&&modeCap()<999?` (${esc(S.mode)} mode tops out near ${modeCap()} km/h)`:''}. Change cruising speed in Settings.</p>`}
function drawChart(){""")
R("$('itTitle').textContent=t('stopByStop');", "$('itTitle').textContent=t('stopByStop');renderSpeedCard();")

# 6. live speed-aware battery estimate and alerts
R("function safetyTick(c,spd){if(!RIDE)return;const said=RIDE.said;", """function speedDrainTick(spd){if(!RIDE||!PLAN||!RIDE.last)return;const now=Date.now();
 RIDE.vs=RIDE.vs==null?spd:RIDE.vs*0.85+spd*0.15;const vs=RIDE.vs;
 if(RIDE.lastAlong!=null&&R){const dk=RIDE.along-RIDE.lastAlong;if(dk>0&&dk<2&&spd>5&&spd<170){const p=prof();if(isEV()){RIDE.adj-=dk*(whAt(vs)-whAt(PLAN.vE||PLAN.v))/(num(p.kwh,4,0.5,40)*10)}else{const k=1/iceFactor(vs)-1/iceFactor(PLAN.vE||PLAN.v);RIDE.adj-=dk/PLAN.per*k}}}
 RIDE.lastAlong=RIDE.along;
 if(!S.speedTips||vs<(PLAN.vE||PLAN.v)+12||now-(RIDE.sdAt||0)<240000)return;
 const nextC=PLAN.charges.find(x=>x.km>RIDE.along);const est=estBat();const perNow=rangeAt(vs)/100;
 if(nextC&&est!=null){const need=(nextC.km-RIDE.along)/perNow;if(est-need<PLAN.reserve){RIDE.sdAt=now;speak(isEV()?vt('speedReach',{v:Math.round(Math.min(55,PLAN.vE||PLAN.v))}):'At this speed you may not reach the next fuel stop comfortably. Slow down a little.');toast('Slow down to reach the next stop');vib([150,80,150]);return}}
 if(isEV()&&vs>(PLAN.vE||PLAN.v)+20){RIDE.sdAt=now;speak(vt('speedDrain',{n:Math.round(est*perNow)}));toast(`High speed: about ${Math.round(est*perNow)} km left at this pace`)}}
function safetyTick(c,spd){if(!RIDE)return;const said=RIDE.said;speedDrainTick(spd);""")
R("<small>match your dashboard</small>", "<small id=\"liveRange\">match your dashboard</small>")
R("const b=estBat();$('hBat').textContent=Math.round(b)+'%';", "const b=estBat();{const lr=$('liveRange');if(lr){const v=RIDE.vs||PLAN.vE||PLAN.v;lr.textContent=`≈${Math.round(b*rangeAt(Math.max(20,v))/100)} km left at ${Math.round(v)} km/h`}}$('hBat').textContent=Math.round(b)+'%';")
# tap battery value to type exact %
R("<b id=\"hBat\">–</b><span id=\"hBatL\">battery</span></div>", "<b id=\"hBat\" data-act=\"setbat\">–</b><span id=\"hBatL\">battery</span></div>")
R(" case'restart':restartApp();break;", " case'restart':restartApp();break;\n case'setbat':if(RIDE&&PLAN){openModal(`<div class=\"mh\"><h2>Battery or fuel on your dashboard</h2><button class=\"ib\" data-act=\"close\">${IC.x}</button></div><div class=\"mb\"><input id=\"batIn\" type=\"number\" inputmode=\"numeric\" min=\"0\" max=\"100\" value=\"${Math.round(estBat())}\" style=\"font-size:28px;text-align:center\"><button class=\"btn p w\" style=\"margin-top:12px\" data-act=\"batok\">Update estimate</button></div>`)}break;\n case'batok':if(RIDE&&PLAN){const v=num($('batIn').value,estBat(),0,100);RIDE.adj+=v-estBat();closeModal();renderHud();toast('Estimate updated')}break;")
R("ferry:false,odoBase:0,", "ferry:false,speedTips:true,odoBase:0,")
R("['limits','Road speed limit alerts','tog'],", "['limits','Road speed limit alerts','tog'],['speedTips','Warn when speed drains battery or fuel','tog'],")

# 7. voice keys
for lang, d, r in [('en', 'High speed is draining the battery fast. About {n} kilometres left at this pace.', 'At this speed you may not reach the next charger. Slow down to about {v} kilometres per hour.'),
                   ('hi', 'तेज़ रफ़्तार से बैटरी जल्दी खत्म हो रही है। इस रफ़्तार पर लगभग {n} किलोमीटर बाकी है।', 'इस रफ़्तार पर आप अगले चार्जर तक शायद न पहुँचें। रफ़्तार लगभग {v} तक कम करें।'),
                   ('ta', 'அதிக வேகத்தால் பேட்டரி விரைவாகக் குறைகிறது. இந்த வேகத்தில் சுமார் {n} கிலோமீட்டர் மீதம்.', 'இந்த வேகத்தில் அடுத்த சார்ஜரை அடைய முடியாமல் போகலாம். வேகத்தை சுமார் {v} ஆகக் குறைக்கவும்.'),
                   ('kn', 'ಹೆಚ್ಚಿನ ವೇಗದಿಂದ ಬ್ಯಾಟರಿ ಬೇಗ ಖಾಲಿಯಾಗುತ್ತಿದೆ. ಈ ವೇಗದಲ್ಲಿ ಸುಮಾರು {n} ಕಿಲೋಮೀಟರ್ ಬಾಕಿ.', 'ಈ ವೇಗದಲ್ಲಿ ನೀವು ಮುಂದಿನ ಚಾರ್ಜರ್ ತಲುಪದಿರಬಹುದು. ವೇಗವನ್ನು ಸುಮಾರು {v} ಕ್ಕೆ ಇಳಿಸಿ.'),
                   ('te', 'ఎక్కువ వేగం వల్ల బ్యాటరీ త్వరగా తగ్గుతోంది. ఈ వేగంతో సుమారు {n} కిలోమీటర్లు మిగిలాయి.', 'ఈ వేగంతో మీరు తదుపరి ఛార్జర్‌ను చేరకపోవచ్చు. వేగాన్ని సుమారు {v}కి తగ్గించండి.')]:
    anchor = {'en': "charged:'Charging done. Time to ride.'}", 'hi': "charged:'चार्जिंग पूरी हुई। अब चल सकते हैं।'}", 'ta': "charged:'சார்ஜிங் முடிந்தது. புறப்படலாம்.'}", 'kn': "charged:'ಚಾರ್ಜಿಂಗ್ ಮುಗಿಯಿತು. ಹೊರಡಬಹುದು.'}", 'te': "charged:'ఛార్జింగ్ పూర్తయింది. బయలుదేరవచ్చు.'}"}[lang]
    R(anchor, anchor[:-1] + f",speedDrain:'{d}',speedReach:'{r}'}}")

# 8. sunset warning
R("&hourly=temperature_2m,precipitation_probability,wind_speed_10m,weather_code&timezone=auto&forecast_days=7", "&hourly=temperature_2m,precipitation_probability,wind_speed_10m,weather_code&daily=sunset&timezone=auto&forecast_days=7")
R("WX=arr.map((w,i)=>({lat:pts[i].p.lat,lng:pts[i].p.lng,h:w.hourly}))", "WX=arr.map((w,i)=>({lat:pts[i].p.lat,lng:pts[i].p.lng,h:w.hourly,d:w.daily}))")
R("if([w0,w1].some(w=>w&&w.t>=40))warns.push('Very hot weather on this ride. Carry water and rest in shade.');",
  "if([w0,w1].some(w=>w&&w.t>=40))warns.push('Very hot weather on this ride. Carry water and rest in shade.');\n {const wd=WX[WX.length-1]&&WX[WX.length-1].d;if(wd&&wd.sunset){const arr=new Date(Pn.arrive);const key=`${arr.getFullYear()}-${String(arr.getMonth()+1).padStart(2,'0')}-${String(arr.getDate()).padStart(2,'0')}`;const ss=wd.sunset.find(x=>x.startsWith(key));if(ss){const st=new Date(ss);if(Pn.arrive>st.getTime()+10*6e4)warns.push(`You'll be riding after sunset (about ${String(st.getHours()).padStart(2,'0')}:${String(st.getMinutes()).padStart(2,'0')}). Use high-visibility gear and slow down on unlit roads.`)}}}")

# 9. charge time wording + what's new
R("return Math.round((a/kw+b/(kw*0.5))*60+5)}","return Math.round((a/kw+b/(kw*0.5))*60+2)}")
R("const CHANGES={4:[", "const CHANGES={5:['Battery range now changes with your speed, calibrated from each manufacturer\\'s figures','Live alerts when fast riding drains the battery or risks the next charger','Riding modes now apply their speed limits to the plan','Raptee T30: 20–80% in about 30 min on CCS2 fast chargers','Sunset warning for rides that end after dark','Tap the battery figure while riding to type your dashboard value'],4:[")
R("if(k==='odoBase')S.odoSince=Date.now();","if(k==='odoBase')S.odoSince=Date.now();if(k==='cruise')LS.set('rp.cruiseSet',true);")
open('/home/claude/rp/www/app.src.html', 'w').write(s)
print('v5 patched')
