s=open('/home/claude/rp/www/app.src.v3.html').read()
def R(a,b,cnt=1):
    global s
    assert s.count(a)>=1,('MISSING',a[:90])
    s=s.replace(a,b,cnt)
mod=open('/home/claude/rp/v4mod.js').read()
R("/* ---------- boot ---------- */",mod+"\n/* ---------- boot ---------- */")
R("rider:80,sos:'',geminiKey:''};","rider:80,sos:'',geminiKey:'',lang:(['hi','ta','kn','te'].includes((navigator.language||'en').slice(0,2))?(navigator.language||'en').slice(0,2):'en'),limits:true,hazards:true,showHz:true,breakHrs:2,crash:false,group:'',riderName:'',ferry:false,odoBase:0,odoSince:0,svcEvery:0,svcLast:0};")
R("function speak(t){if(!S.voice||!t)return;try{if(NB&&NB.speak){NB.speak(String(t));return}}catch(e){}try{const u=new SpeechSynthesisUtterance(t);u.lang='en-IN';","function speak(t){if(!S.voice||!t)return;try{setTtsLang()}catch(e){}try{if(NB&&NB.speak){NB.speak(String(t));return}}catch(e){}try{const u=new SpeechSynthesisUtterance(t);u.lang=TTSL[voiceLang()]||'en-IN';")
R("rt.legs.forEach((l,li)=>(l.steps||[]).forEach(st=>{steps.push({km:acc/1000,text:stepText(st),type:st.maneuver.type,mod:st.maneuver.modifier||'',leg:li});acc+=st.distance}));\n return{coords,cum,D,dur:rt.duration/60,",
  "let toll=0;rt.legs.forEach((l,li)=>(l.steps||[]).forEach(st=>{steps.push({km:acc/1000,text:stepText(st),type:st.maneuver.type,mod:st.maneuver.modifier||'',leg:li,m:{type:st.maneuver.type,mod:st.maneuver.modifier||'',exit:st.maneuver.exit,name:st.name||st.ref||''}});if((st.intersections||[]).some(x=>(x.classes||[]).includes('toll')))toll+=st.distance;acc+=st.distance}));\n return{tollKm:toll/1000,coords,cum,D,dur:rt.duration/60,")
R("const ex=[S.tolls&&'toll',S.motorway&&'motorway'].filter(Boolean).join(',');","const ex=S.tolls?'toll':S.motorway?'motorway':S.ferry?'ferry':'';")
R("'|'+S.tolls+S.motorway+","'|'+S.tolls+S.motorway+S.ferry+")
R("speak(tv>=1000?`In 1 kilometre, ${n.s.text}`:tv>=300?`In ${Math.round(d/50)*50} metres, ${n.s.text}`:n.s.text)","speak(tv>=1000?vt('in1km',{x:navText(n.s,voiceLang())}):tv>=300?vt('inM',{n:Math.round(d/50)*50,x:navText(n.s,voiceLang())}):navText(n.s,voiceLang()))")
R("speak(`${e.kind==='charge'?TX().stop:'Rest stop'} in ${tv} kilometre${tv>1?'s':''}${e.ch?', '+e.ch.name:''}.`)","speak(vt('stopIn',{s:(voiceLang()==='en'?(e.kind==='charge'?TX().stop:'Rest stop'):t(e.kind==='charge'?(isEV()?'chargeStop':'fuelStopOne'):'restStop'))+(e.ch?', '+e.ch.name:''),n:tv}))")
R("speak(isEV()?'Battery is getting low. Head to the next charger.':'Fuel is getting low. Head to the next fuel station.')","speak(vt(isEV()?'lowBat':'lowFuel'))")
R("speak('You have arrived. Great ride.')","speak(vt('arrived'))")
R("async function reroute(c){speak('Re-routing');","async function reroute(c){speak(vt('reroute'));")
R("speak(R&&PLAN?`Let's ride. ${Math.round(PLAN.D)} kilometres to ${RIDE.to}.${PLAN.charges.length?' '+PLAN.charges.length+' '+(PLAN.charges.length>1?TX().stops:TX().stop.toLowerCase())+' planned.':''}`:'Ride started.')",
  "speak(R&&PLAN?vt('letsRide',{d:Math.round(PLAN.D),to:RIDE.to}):'Ride started.');crashListen(true);RIDE.breakMark=0;renderLimit();renderGroup()")
R("const r=RIDE;RIDE=null;document.body.classList.remove('riding');","const r=RIDE;RIDE=null;crashListen(false);LIM.v=null;renderLimit();document.body.classList.remove('riding');")
R("mapMe(c,RIDE.hd);if(S.follow&&","safetyTick(c,spd);grpPublish(c);mapMe(c,RIDE.hd);if(S.follow&&")
R("$('spd').textContent=Math.round(RIDE.spd);$('speedo').classList.toggle('over',num(S.speedAlert,0,0,250)>0&&RIDE.spd>S.speedAlert);","$('spd').textContent=Math.round(RIDE.spd);")
R("$('nav').innerHTML=`${stepIcon(n.s)}<div><b>${d>=1000?(d/1000).toFixed(1)+' km':Math.round(d/10)*10+' m'}</b><span>${esc(n.s.text)}</span></div>${ns[1]?`<em>Then: ${esc(ns[1].s.text)}</em>`:''}`",
  "$('nav').innerHTML=`${stepIcon(n.s)}<div><b>${d>=1000?(d/1000).toFixed(1)+' km':Math.round(d/10)*10+' m'}</b><span>${esc(navText(n.s))}</span></div>${ns[1]?`<em>→ ${esc(navText(ns[1].s))}</em>`:''}`")
R("<span>Follow the route${R.offline?' (offline estimate)':''}</span>","<span>${esc(t('followRoute'))}${R.offline?' (offline estimate)':''}</span>")
R("$('hNext').innerHTML=e?`<b>Next: ${e.kind==='charge'?(e.ch?esc(e.ch.name):TX().stop):'Rest pitstop'}</b>","const cl=chargeLeft();$('hNext').innerHTML=e?`<b>${esc(t('next'))}: ${e.kind==='charge'?(e.ch?esc(e.ch.name):esc(t(isEV()?'chargeStop':'fuelStopOne'))):esc(t('restStop'))}</b>")
R(">Navigate there</button><button class=\"btn s\" data-act=\"ext\" data-u=\"${esc(searchUrl(e.kind==='charge'?stSearch():'restaurant',e.p))}\">",
  ">${esc(t('navigateThere'))}</button>${e.kind==='charge'&&isEV()?`<button class=\"btn s\" data-act=\"chgtimer\" data-m=\"${e.min}\" data-p=\"${Math.round(e.leave)}\">${cl?'Charging: '+cl+' min left':'Charging timer'}</button>`:''}<button class=\"btn s\" data-act=\"ext\" data-u=\"${esc(searchUrl(e.kind==='charge'?stSearch():'restaurant',e.p))}\">")
R("$('muteBtn').textContent=S.voice?'Voice on':'Voice off';","$('muteBtn').textContent=t(S.voice?'voiceOn':'voiceOff');renderGroup();")
R("<b>Free ride</b>","<b>${esc(t('freeRide'))}</b>")
R("Promise.allSettled([loadWeather(tok),loadAmenities(tok)])","HAZ=[];Promise.allSettled([loadWeather(tok),loadAmenities(tok),loadHazards(tok)])")
R("$('fSub').innerHTML=`<b>${fmtDur(Pn.ride)}</b> riding · <b>${fmtDur((Pn.arrive-Pn.dep)/6e4)}</b> total · arrive <b>${fmtClock(Pn.arrive)}</b>`;",
  "$('fSub').innerHTML=`<b>${fmtDur(Pn.ride)}</b> ${esc(t('riding'))} · <b>${fmtDur((Pn.arrive-Pn.dep)/6e4)}</b> ${esc(t('total'))} · ${esc(t('arriveAt'))} <b>${fmtClock(Pn.arrive)}</b>${R.tollKm>1?` · tolls ~${Math.round(R.tollKm)} km`:''}${HAZ.length?` · ${HAZ.filter(h=>h.kind==='camera').length} cameras, ${HAZ.filter(h=>h.kind==='rail').length} rail crossings`:''}`;")
R("$('pStops').textContent=Pn.charges.length?`${Pn.charges.length} ${Pn.charges.length===1?tx.stop.toLowerCase():tx.stops}`:`No ${tx.stops} needed`;$('pEnd').textContent=`${Math.round(Pn.final)}% at end`;",
  "$('pStops').textContent=Pn.charges.length?(Pn.charges.length===1?t(isEV()?'chargingStop1':'fuelStop1'):t(isEV()?'chargingStops':'fuelStops',{n:Pn.charges.length})):t('noStops');$('pEnd').textContent=t('atEnd',{n:Math.round(Pn.final)});")
R("$('itTitle').textContent='Stop by stop';","$('itTitle').textContent=t('stopByStop');")
R("$('steps').innerHTML=R.steps.length?R.steps.map(s=>`<div class=\"li\"><span>${esc(s.text)}</span>","$('steps').innerHTML=R.steps.length?R.steps.map(s=>`<div class=\"li\"><span>${esc(navText(s))}</span>")
R("<details><summary>Export and share</summary><div class=\"row\" style=\"padding-bottom:14px\"><button class=\"btn s\" data-act=\"aibrief\">AI trip brief</button>",
  "<details open><summary>Offline map</summary><div class=\"card\" id=\"offBox\" style=\"margin-bottom:12px\"><b>Ride without signal</b><p class=\"mut\" style=\"font-size:13px;margin:4px 0 10px\">Save this route's map to your phone before you leave. Good for ghats and remote roads.</p><button class=\"btn p s\" data-act=\"offline\">Save map for offline</button></div></details>\n  <details><summary>Export and share</summary><div class=\"row\" style=\"padding-bottom:14px\"><button class=\"btn s\" data-act=\"sharelink\">Share route link</button><button class=\"btn s\" data-act=\"aibrief\">AI trip brief</button>")
R("  <p class=\"mut\" id=\"hGps\" style=\"font-size:12.5px;margin-top:10px\"></p>\n </div>\n</div>","  <p class=\"mut\" id=\"hGps\" style=\"font-size:12.5px;margin-top:10px\"></p>\n </div>\n <div class=\"card\" id=\"grpBox\" style=\"margin-top:12px\"></div>\n</div>")
R("#speedo.over{border-color:var(--bad);color:var(--bad)}","#speedo.over{border-color:var(--bad);color:var(--bad)}\n#limBadge{position:absolute;right:-10px;top:-10px;width:36px;height:36px;border-radius:50%;background:#fff;border:4px solid #e5484d;color:#0d1526;display:grid;place-items:center;font-weight:800;font-size:13px;box-shadow:0 2px 6px rgba(0,0,0,.25)}")
R("<label>Rest stops on map<input type=\"checkbox\" id=\"lyRs\"></label>","<label>Rest stops on map<input type=\"checkbox\" id=\"lyRs\"></label>\n <label>Cameras and crossings<input type=\"checkbox\" id=\"lyHz\"></label>")
R("$('lyCh').checked=S.showCh;$('lyRs').checked=S.showRs;$('lyTilt').checked=S.tilt}","$('lyCh').checked=S.showCh;$('lyRs').checked=S.showRs;$('lyTilt').checked=S.tilt;$('lyHz').checked=S.showHz}")
R("['lyCh','lyRs','lyTilt'].forEach(id=>$(id).addEventListener('change',e=>{S[{lyCh:'showCh',lyRs:'showRs',lyTilt:'tilt'}[id]]=e.target.checked;saveS();drawMap()}));","['lyCh','lyRs','lyTilt','lyHz'].forEach(id=>$(id).addEventListener('change',e=>{S[{lyCh:'showCh',lyRs:'showRs',lyTilt:'tilt',lyHz:'showHz'}[id]]=e.target.checked;saveS();drawMap();drawHaz()}));")
R("MA.busy=false;MA.ready=true;$('mapMsg').textContent='';drawMap();drawNear();","MA.busy=false;MA.ready=true;$('mapMsg').textContent='';drawMap();drawNear();drawHaz();drawGroup();")
R("let ok=false;for(const[j,c]of srcs){try{await loadScript(j);loadCss(c);ok=true;break}catch(e){}}if(!ok)throw new Error('gl script')}",
  "let ok=false;for(const[j,c]of srcs){try{await loadScript(j);loadCss(c);ok=true;cacheLib(j);cacheLib(c);break}catch(e){}}if(!ok){for(const[j,c]of srcs){if(await loadLibOffline(j)){const css=await IDB.get('lib:'+c).catch(()=>null);if(css){const st=document.createElement('style');st.textContent=css;document.head.appendChild(st)}ok=true;break}}}if(!ok)throw new Error('gl script')}")
R("try{const j=await fetchJ('https://tiles.openfreemap.org/styles/'+v,{},9000);if(j&&j.layers){STYLE_CACHE[v]=j;return j}}catch(e){}","try{const j=await cachedJSON('https://tiles.openfreemap.org/styles/'+v,9000);if(j&&j.layers){const p=await proxify(j);STYLE_CACHE[v]=p;return p}}catch(e){}")
R("function setSchema(){const ev=isEV();return[['Your bike'],","function setSchema(){const ev=isEV();return[['Language'],['lang','App and voice language','sel',LANGS],['Your bike'],")
R("['tolls','Avoid tolls','tog'],['motorway','Avoid expressways','tog'],","['tolls','Avoid tolls','tog'],['motorway','Avoid expressways','tog'],['ferry','Avoid ferries','tog'],")
R("['speedAlert','Speed alert (km/h)','num','','0 turns it off'],","['speedAlert','Personal speed alert (km/h)','num','','0 turns it off'],['limits','Road speed limit alerts','tog'],['hazards','Camera and rail crossing alerts','tog'],['breakHrs','Break reminder every (hours)','num','','0 turns it off'],['crash','Crash detection (beta)','tog'],['Service reminder'],['odoBase','Odometer now (km)','num','','Updates as you record rides'],['svcEvery','Service every (km)','num','','0 turns it off'],['svcLast','Last service at (km)','num'],")
R("if(!(k in DEF))return;S[k]=e.target.type==='checkbox'?e.target.checked:e.target.value;saveS();if(k==='theme'||k==='mapStyle')applyTheme();",
  "if(!(k in DEF))return;S[k]=e.target.type==='checkbox'?e.target.checked:e.target.value;if(k==='odoBase')S.odoSince=Date.now();saveS();if(k==='lang'){applyLang();bikeUI();renderStops();renderSettings();renderTrips();if(RIDE)renderHud()}if(k==='crash'&&RIDE)crashListen(true);if(k==='theme'||k==='mapStyle')applyTheme();")
R("if(['tolls','motorway','corridor','unknown'].includes(k))","if(['tolls','motorway','ferry','corridor','unknown'].includes(k))")
R(" <h2>App</h2>\n"," <h2>Help us improve</h2>\n <div class=\"card\" style=\"font-size:14px\"><b>Tell us what riders need</b><p class=\"mut\" style=\"margin:4px 0 10px\">Ideas and problems go straight to the developer. Popular requests get built first.</p><div class=\"row\"><button class=\"btn p s\" data-act=\"fbidea\">Request a feature</button><button class=\"btn s\" data-act=\"fbbug\">Report a problem</button><button class=\"btn s\" data-act=\"ext\" data-u=\"https://github.com/spnk89z-cyber/ride-planner/issues\">See all requests</button></div></div>\n <h2>App</h2>\n")
R("<button class=\"btn s\" data-act=\"voicetest\">Test voice</button>","<button class=\"btn s\" data-act=\"voicetest\">Test voice</button><button class=\"btn s\" data-act=\"clearoff\">Clear offline maps</button>")
R(" <h2>Saved trips</h2><div id=\"savedList\"></div>"," <div class=\"card\" id=\"svcBox\" style=\"margin-top:12px\" hidden></div>\n <h2>Saved trips</h2><div class=\"row\" style=\"margin-bottom:6px\"><button class=\"btn s\" data-act=\"gpx_in\">Import route (GPX or link)</button></div><div id=\"savedList\"></div>")
R("function renderTrips(){const km=rides.reduce((s,r)=>s+r.km,0);","function renderTrips(){const sv=serviceInfo();$('svcBox').hidden=!sv;if(sv)$('svcBox').innerHTML=`<b>${sv.left>0?'Next service in '+sv.left.toLocaleString()+' km':'Service is due now'}</b><p class=\"mut\" style=\"font-size:13px;margin-top:4px\">Odometer about ${Math.round(odometer()).toLocaleString()} km · due at ${sv.due.toLocaleString()} km</p><button class=\"btn s\" style=\"margin-top:8px\" data-act=\"svcdone\">I just serviced it</button>`;const km=rides.reduce((s,r)=>s+r.km,0);")
R("const AISYS='You are Ride Planner","const AISYS0='You are Ride Planner")
R("async function aiCall(messages,opt){opt=opt||{};const sys=(opt.system||AISYS);","const AISYS_get=()=>AISYS0+(S.lang!=='en'?` Reply in ${(LANGS.find(l=>l[0]===S.lang)||[0,'English'])[1]}.`:'');\nasync function aiCall(messages,opt){opt=opt||{};const sys=(opt.system||AISYS_get());")
R("<path d=\"M12 5v14M5 12h14\"/></svg>Add stop</button>","<path d=\"M12 5v14M5 12h14\"/></svg><span data-t=\"addStop\">Add stop</span></button>")
R("M17 4l3 3\"/></svg>Swap</button>","M17 4l3 3\"/></svg><span data-t=\"swap\">Swap</span></button>")
R("data-act=\"plan\" style=\"margin-left:auto\">Plan ride</button>","data-act=\"plan\" style=\"margin-left:auto\"><span data-t=\"planRide\">Plan ride</span></button>")
R("<path d=\"M12 2 4 21l8-4 8 4z\"/></svg>Start ride</button>","<path d=\"M12 2 4 21l8-4 8 4z\"/></svg><span data-t=\"startRide\">Start ride</span></button>")
R("<span id=\"sumR\"></span><small>Edit</small>","<span id=\"sumR\"></span><small data-t=\"edit\">Edit</small>")
R("<label>Load<select id=\"q_load\">","<label><span data-t=\"load\">Load</span><select id=\"q_load\">")
R("<label>Leave at<input id=\"q_dep\" type=\"time\"></label>","<label><span data-t=\"leaveAt\">Leave at</span><input id=\"q_dep\" type=\"time\"></label>")
R("<h2 style=\"margin:0\">Ready to ride</h2>","<h2 style=\"margin:0\" data-t=\"readyToRide\">Ready to ride</h2>")
R("<button class=\"btn o w\" data-act=\"ride\">Start ride</button></div>","<button class=\"btn o w\" data-act=\"ride\" data-t=\"startRide\">Start ride</button></div>")
R("<span>arrive</span></div><div><b id=\"hLeft\">–</b><span>km left</span>","<span data-t=\"arrive\">arrive</span></div><div><b id=\"hLeft\">–</b><span data-t=\"kmLeft\">km left</span>")
R("data-act=\"stopride\">End</button>","data-act=\"stopride\" data-t=\"end\">End</button>")
R("data-act=\"replan\">Re-plan from here</button>","data-act=\"replan\" data-t=\"replan\">Re-plan from here</button>")
R("data-act=\"ai\">Ask AI</button>","data-act=\"ai\" data-t=\"askAI\">Ask AI</button>")
R("</svg></span>Plan</button>","</svg></span><em style=\"font-style:normal\" data-t=\"plan\">Plan</em></button>")
R("</svg></span>Ride</button>","</svg></span><em style=\"font-style:normal\" data-t=\"ride\">Ride</em></button>")
R("</svg></span>Trips</button>","</svg></span><em style=\"font-style:normal\" data-t=\"trips\">Trips</em></button>")
R("</svg></span>Settings</button>","</svg></span><em style=\"font-style:normal\" data-t=\"settings\">Settings</em></button>")
R("$('tabStL').textContent=isEV()?'Chargers':'Fuel';","$('tabStL').textContent=t(isEV()?'chargers':'fuel');")
R("$('q_startL').textContent=isEV()?'Battery now':'Fuel now';","$('q_startL').textContent=t(isEV()?'batteryNow':'fuelNow');")
R("$('modeL').firstChild.textContent=isEV()?'Riding mode':'Riding style'}","$('modeL').firstChild.textContent=t(isEV()?'ridingMode':'ridingStyle')}")
R("$('planH').textContent=on?'Where to?':'Your ride';","$('planH').textContent=t(on?'whereTo':'yourRide');")
R("placeholder=\"${i===0?'Starting point':i===n-1?'Where to?':'Stop on the way'}\"","placeholder=\"${esc(t(i===0?'start':i===n-1?'dest':'via'))}\"")
R(" case'checkupd':checkUpdates(true);break;",""" case'checkupd':checkUpdates(true);break;
 case'fbidea':feedbackModal('idea');break;
 case'fbbug':feedbackModal('bug');break;
 case'fbgh':openExt(issueUrl(d.k,$('fbText').value));closeModal();toast('Thanks! Finish sending it on GitHub');break;
 case'fbshare':share(`Ride Planner ${d.k==='bug'?'problem':'idea'}: ${$('fbText').value}${diag()}`);closeModal();break;
 case'sharelink':share(`My ride: ${R?R.pts.map(p=>p.name).join(' → '):''}\\n${routeLink()}`);break;
 case'offline':saveOffline();break;
 case'clearoff':await IDB.clear().catch(()=>{});LS.set('rp.offline',[]);toast('Offline maps cleared');break;
 case'gpx_in':gpxModal();break;
 case'gpxgo':gpxGo();break;
 case'chgtimer':if(chargeLeft()){LS.set('rp.chg',null);clearTimeout(chgTimer);toast('Timer stopped');renderHud()}else startChargeTimer(+d.m,+d.p);break;
 case'svcdone':S.svcLast=Math.round(odometer());saveS();renderSettings();renderTrips();toast('Service logged');break;
 case'crok':clearInterval(crash.timer);closeModal();speak('Glad you are OK');break;
 case'grpnew':S.riderName=($('grpName').value||'').trim()||'Rider';joinGroup(grpCode());break;
 case'grpjoin':{const nm=$('grpName');if(nm&&nm.value.trim())S.riderName=nm.value.trim();const c=($('grpCode').value||'').trim().toUpperCase();if(c.length>=4)joinGroup(c);else toast('Enter the code your friend shared');break}
 case'grpleave':leaveGroup();break;
 case'grpinv':share(`Join my ride on Ride Planner. Group code: ${S.group}\\n${BASE}#g=${S.group}${R?'\\nRoute: '+routeLink():''}`);break;""")
R("setTimeout(()=>checkUpdates(false),3000);","setTimeout(()=>checkUpdates(false),3000);\napplyLang();bikeUI();readHash();grpConnect();renderGroup();setTimeout(whatsNew,1200);{const sv=serviceInfo();if(sv&&sv.left<200)setTimeout(()=>toast(sv.left>0?`Service due in ${sv.left} km`:'Your bike service is due'),2500)}{const cl=LS.get('rp.chg',null);if(cl&&cl.end>Date.now())chgTimer=setTimeout(()=>{speak(vt('charged'));LS.set('rp.chg',null)},cl.end-Date.now())}")
R("$('hBatL').textContent=isEV()?'battery':'fuel';","$('hBatL').textContent=t(isEV()?'batteryNow':'fuelNow');")
R("<button class=\"btn p s\" data-act=\"ext\" data-u=\"${esc(cfg.apk.url)}\">Get it</button>","<button class=\"btn p s\" data-act=\"apkupd\" data-u=\"${esc(cfg.apk.url)}\">Update app</button>")
R("showBanner(`<div style=\"flex:1\"><b>Update ready</b>${esc(cfg.notes||'New features and fixes.')}</div><button class=\"btn p s\" data-act=\"restart\">Restart</button>`)","showBanner(`<div style=\"flex:1\"><b>Update downloaded</b>${esc(cfg.notes||'New features and fixes.')} It also applies next time you open the app.</div><button class=\"btn p s\" data-act=\"restart\">Restart now</button>`)")
R(" case'restart':restartApp();break;"," case'restart':restartApp();break;\n case'apkupd':if(NB&&NB.update){try{NB.update(d.u)}catch(x){}b.disabled=true;b.textContent='Downloading…';toast('Downloading the update. The install screen opens when it is ready.')}else{openExt(d.u);toast('Downloading. Open the file from Downloads to install.')}break;")
R("function verUI(){$('verTxt').textContent=`Ride Planner · web build ${APP_BUILD} · app ${window.NATIVE_VC||'browser'}`;","function verUI(){$('verTxt').textContent=`Ride Planner · web build ${APP_BUILD} · app ${window.NATIVE_VC||'browser'}`;const ab=$('apkUpdBtn');if(ab){const nu=window.NATIVE_VC&&CFG.apk&&CFG.apk.versionCode>window.NATIVE_VC;ab.hidden=!nu;if(nu)ab.dataset.u=CFG.apk.url}")
R("<button class=\"btn s\" data-act=\"checkupd\">Check for updates</button>","<button class=\"btn p s\" id=\"apkUpdBtn\" data-act=\"apkupd\" hidden>Update app</button><button class=\"btn s\" data-act=\"checkupd\">Check for updates</button>")
R("&&!cfg.build>APP_BUILD)","&&!(cfg.build>APP_BUILD))")
open('/home/claude/rp/www/app.src.html','w').write(s)
print('patched OK')
