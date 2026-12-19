"""v15: traffic signals from OpenStreetMap: map icons, count in summary, signal waits in arrival time, optional voice."""
s = open('/home/claude/rp/www/app.src.html').read()


def R(a, b, cnt=1):
    global s
    assert s.count(a) >= 1, ('MISSING', a[:90])
    s = s.replace(a, b, cnt)


R("function camKind(t){", "let SIG=[];const SIGWAIT=20;\nfunction sigBetween(a,b){let n=0;for(const x of SIG)if(x.along>a&&x.along<=b)n++;return n}\nfunction camKind(t){")
# query + split signals from cameras
R("const pts=[];for(let k=0;k<=D;k+=step)pts.push(pointAt(k));const out=[],seen={};",
  "const pts=[];for(let k=0;k<=D;k+=step)pts.push(pointAt(k));const out=[],seen={},sig=[];")
R('node["highway"="traffic_signals"]["enforcement"](around:40,${ch});', 'node["highway"="traffic_signals"](around:25,${ch});')
R("out.push({id:key,lat,lng:lon,kind:camKind(el.tags||{}),",
  "if((el.tags||{}).highway==='traffic_signals'&&!(el.tags||{}).enforcement){if(pr.off<=0.03)sig.push({id:key,lat,lng:lon,along:pr.along});continue}out.push({id:key,lat,lng:lon,kind:camKind(el.tags||{}),")
R("HAZ=out.sort((a,b)=>a.along-b.along);drawHaz();renderPlan()}",
  "HAZ=out.sort((a,b)=>a.along-b.along);sig.sort((a,b)=>a.along-b.along);SIG=[];for(const x of sig){const l=SIG[SIG.length-1];if(l&&x.along-l.along<0.06)continue;SIG.push(x)}SIG=SIG.slice(0,600);drawHaz();replan()}")
R("HAZ=[];Promise.allSettled(", "HAZ=[];SIG=[];Promise.allSettled(")
# arrival times include signal waits
R("for(const e of events){t+=(e.km-p)/v*36e5;", "for(const e of events){t+=(e.km-p)/v*36e5+sigBetween(p,e.km)*SIGWAIT*1e3;")
R("const arrive=t+(D-p)/v*36e5;", "const arrive=t+(D-p)/v*36e5+sigBetween(p,D)*SIGWAIT*1e3;")
R("ride:D/v*60}", "ride:D/v*60+SIG.length*SIGWAIT/60,signals:SIG.length}")
# summary line
R("${R.tollKm>1?` · tolls ~", "${SIG.length?` · ${SIG.length} traffic signal${SIG.length>1?'s':''}`:''}${R.tollKm>1?` · tolls ~")
# map icons
R("function drawHaz(){if(!MA.ready)return;", """function drawHaz(){if(!MA.ready)return;mapMarkers('sig',S.showSig!==false?SIG.map(x=>({lat:x.lat,lng:x.lng,cls:'st',style:'background:#1d2433;width:14px;height:22px;border-radius:5px;border:1.5px solid #fff',html:'<svg viewBox="0 0 10 24" width="8" height="18"><circle cx="5" cy="5" r="2.6" fill="#ff4d4f"/><circle cx="5" cy="12" r="2.6" fill="#ffc53d"/><circle cx="5" cy="19" r="2.6" fill="#52c41a"/></svg>',pop:`<div class="pop"><b>Traffic signal</b>Route km ${x.along.toFixed(1)}</div>`})):[]);""")
# optional voice
R("if(R&&HAZ.length&&S.hazards)", "if(R&&SIG.length&&S.sigVoice){const g=SIG.find(x=>x.along>RIDE.along&&x.along-RIDE.along<0.2);if(g&&!said['s'+g.id]){said['s'+g.id]=1;speak(vt('sig'))}}\n if(R&&HAZ.length&&S.hazards)")
for a, v in [("tcam:'Traffic camera ahead'", 'Traffic signal ahead'), ("tcam:'आगे ट्रैफ़िक कैमरा है'", 'आगे ट्रैफ़िक सिग्नल है'),
             ("tcam:'முன்னால் போக்குவரத்து கேமரா உள்ளது'", 'முன்னால் போக்குவரத்து சிக்னல் உள்ளது'),
             ("tcam:'ಮುಂದೆ ಸಂಚಾರ ಕ್ಯಾಮೆರಾ ಇದೆ'", 'ಮುಂದೆ ಟ್ರಾಫಿಕ್ ಸಿಗ್ನಲ್ ಇದೆ'), ("tcam:'ముందు ట్రాఫిక్ కెమెరా ఉంది'", 'ముందు ట్రాఫిక్ సిగ్నల్ ఉంది')]:
    R(a, a + f",sig:'{v}'")
# settings
R("ferry:false,speedTips:true,learn:true,wind:true,", "ferry:false,speedTips:true,learn:true,wind:true,showSig:true,sigVoice:false,")
R("['wind','Allow for wind in the plan','tog'],", "['wind','Allow for wind in the plan','tog'],['showSig','Show traffic signals on the map','tog'],['sigVoice','Announce traffic signals','tog'],")
R("const CHANGES={10:['", "const CHANGES={10:['Traffic signals on your route: icons on the map, the count in your ride summary, and arrival times that allow for signal waits. Turn on spoken signal alerts in Settings','")
open('/home/claude/rp/www/app.src.html', 'w').write(s)
print('v15 patched')
