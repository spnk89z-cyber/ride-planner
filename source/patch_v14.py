"""v14: more traffic cameras: red-light and traffic enforcement cameras from OpenStreetMap, rider-reported cameras, spoken alerts."""
s = open('/home/claude/rp/www/app.src.html').read()


def R(a, b, cnt=1):
    global s
    assert s.count(a) >= 1, ('MISSING', a[:90])
    s = s.replace(a, b, cnt)


# 1. wider OSM query: enforcement relations (speed, red light, average speed) and traffic surveillance cameras
R("""const els=await overpass(`[out:json][timeout:60];(node["highway"="speed_camera"](around:80,${ch});node["railway"="level_crossing"](around:40,${ch}););out;`);if(tok!==planTok)return;
  for(const el of els){if(seen[el.id])continue;seen[el.id]=1;const pr=projectOnRoute(el.lat,el.lon);if(pr.off>0.1)continue;out.push({id:el.id,lat:el.lat,lng:el.lon,kind:el.tags&&el.tags.highway==='speed_camera'?'camera':'rail',along:pr.along,max:el.tags&&parseInt(el.tags.maxspeed)||null})}}""",
  """const els=await overpass(`[out:json][timeout:60];(node["highway"="speed_camera"](around:80,${ch});node["railway"="level_crossing"](around:40,${ch});node["man_made"="surveillance"]["surveillance:zone"="traffic"](around:60,${ch});node["man_made"="surveillance"]["surveillance"="traffic"](around:60,${ch});node["highway"="traffic_signals"]["enforcement"](around:40,${ch});rel["type"="enforcement"](around:80,${ch}););out center tags;`);if(tok!==planTok)return;
  for(const el of els){const key=el.type+el.id;if(seen[key])continue;seen[key]=1;const lat=el.lat!=null?el.lat:el.center&&el.center.lat,lon=el.lon!=null?el.lon:el.center&&el.center.lon;if(lat==null)continue;const pr=projectOnRoute(lat,lon);if(pr.off>0.1)continue;out.push({id:key,lat,lng:lon,kind:camKind(el.tags||{}),along:pr.along,max:el.tags&&parseInt(el.tags.maxspeed)||null})}}
 for(const m of myCams().concat(COMM.filter(x=>x.kind==='camera'||x.kind==='redcam'||x.kind==='tcam'))){const pr=projectOnRoute(+m.lat,+m.lng);if(pr.off<=0.1&&!out.some(h=>hav(h,m)<0.05))out.push({id:'u'+(+m.lat).toFixed(5)+(+m.lng).toFixed(5),lat:+m.lat,lng:+m.lng,kind:m.kind==='redcam'||m.kind==='tcam'?m.kind:'camera',along:pr.along,max:m.max||null,rider:true})}
 for(let i=out.length-1;i>=0;i--){const h=out[i];if(out.some((o,j)=>j!==i&&o.kind!=='rail'&&h.kind!=='rail'&&hav(o,h)<0.03&&(o.kind!=='tcam'||h.kind==='tcam')&&j<i))out.splice(i,1)}""")
R("async function loadHazards(tok){", r"""function camKind(t){if(t.railway==='level_crossing')return'rail';const e=t.enforcement||'';if(t.highway==='speed_camera'||/maxspeed|average_speed|mindistance/.test(e))return'camera';if(/traffic_signals/.test(e)||t.highway==='traffic_signals')return'redcam';return'tcam'}
const CAMN={camera:'Speed camera',redcam:'Red light camera',tcam:'Traffic camera',rail:'Railway level crossing'};
function myCams(){return LS.get('rp.mycams',[])}
async function loadHazards(tok){""")
# 2. map icons and labels per kind
R("""style:`background:${h.kind==='camera'?'#e5484d':'#f5a524'};width:22px;height:22px`,html:h.kind==='camera'?""",
  """style:`background:${h.kind==='rail'?'#f5a524':h.kind==='redcam'?'#c2185b':h.kind==='tcam'?'#7b5cff':'#e5484d'};width:22px;height:22px`,html:h.kind!=='rail'?""")
R("""pop:`<div class="pop"><b>${h.kind==='camera'?'Speed camera':'Railway level crossing'}</b>Route km ${Math.round(h.along)}${h.max?' · limit '+h.max:''}</div>`""",
  """pop:`<div class="pop"><b>${CAMN[h.kind]||'Camera'}</b>Route km ${Math.round(h.along)}${h.max?' · limit '+h.max:''}${h.rider?'<br>Reported by a rider':''}</div>`""")
# 3. spoken alert per kind; earlier warning at speed
R("const h=HAZ.find(x=>x.along>RIDE.along&&x.along-RIDE.along<0.45);if(h&&!said['h'+h.id]){said['h'+h.id]=1;speak(vt(h.kind==='camera'?'camera':'rail'));vib(60)}",
  "const h=HAZ.find(x=>x.along>RIDE.along&&x.along-RIDE.along<((RIDE.spd||0)>60?0.7:0.45));if(h&&!said['h'+h.id]){said['h'+h.id]=1;speak(vt(h.kind==='rail'?'rail':h.kind));vib(h.kind==='rail'?60:[80,60,80])}")
for a, red, tc in [("camera:'Speed camera ahead'", 'Red light camera ahead', 'Traffic camera ahead'),
                   ("camera:'आगे स्पीड कैमरा है'", 'आगे रेड लाइट कैमरा है', 'आगे ट्रैफ़िक कैमरा है'),
                   ("camera:'முன்னால் வேக கேமரா உள்ளது'", 'முன்னால் சிக்னல் கேமரா உள்ளது', 'முன்னால் போக்குவரத்து கேமரா உள்ளது'),
                   ("camera:'ಮುಂದೆ ವೇಗ ಕ್ಯಾಮೆರಾ ಇದೆ'", 'ಮುಂದೆ ಸಿಗ್ನಲ್ ಕ್ಯಾಮೆರಾ ಇದೆ', 'ಮುಂದೆ ಸಂಚಾರ ಕ್ಯಾಮೆರಾ ಇದೆ'),
                   ("camera:'ముందు స్పీడ్ కెమెరా ఉంది'", 'ముందు సిగ్నల్ కెమెరా ఉంది', 'ముందు ట్రాఫిక్ కెమెరా ఉంది')]:
    R(a, a + f",redcam:'{red}',tcam:'{tc}'")
# 4. riders report a camera from the map
R("""<button class="btn w" data-act="lpst" data-lat="${lat}" data-lng="${lng}">""",
  """<button class="btn w" data-act="camrep" data-lat="${lat}" data-lng="${lng}">Report a camera here</button><button class="btn w" data-act="lpst" data-lat="${lat}" data-lng="${lng}">""")
R(" case'places':placesModal();break;", """ case'places':placesModal();break;
 case'camrep':openModal(`<div class="mh"><h2>Report a camera</h2><button class="ib" data-act="close">${IC.x}</button></div><div class="mb" style="display:grid;gap:8px"><p class="mut" style="font-size:13px">It shows on your map and you get a spoken alert. Share it so every rider gets it too.</p>${['camera','redcam','tcam'].map(k=>`<button class="btn w" data-act="camsave" data-k="${k}" data-lat="${d.lat}" data-lng="${d.lng}">${CAMN[k]}</button>`).join('')}</div>`);break;
 case'camsave':{const L2=myCams().filter(x=>hav(x,{lat:+d.lat,lng:+d.lng})>0.03);L2.unshift({kind:d.k,lat:+d.lat,lng:+d.lng,t:Date.now()});LS.set('rp.mycams',L2.slice(0,500));
  openModal(`<div class="mh"><h2>${CAMN[d.k]} saved</h2><button class="ib" data-act="close">${IC.x}</button></div><div class="mb"><p>You'll be alerted when a route passes it.</p><button class="btn p w" style="margin-top:10px" data-act="ext" data-u="${esc(REPO+'/issues/new?title='+encodeURIComponent('Camera report: '+CAMN[d.k])+'&body='+encodeURIComponent('Type: '+d.k+'\\nLocation: '+(+d.lat).toFixed(5)+', '+(+d.lng).toFixed(5)+'\\nRoad or landmark: \\nSpeed limit shown (if any): \\n'))}">Share with all riders (GitHub)</button></div>`);if(R)loadHazards(planTok);break}""")
R("const CHANGES={10:['", "const CHANGES={10:['Red light and traffic cameras now show on the map with spoken alerts, not just speed cameras','Report a camera: long-press the map, and share it with all riders','")
open('/home/claude/rp/www/app.src.html', 'w').write(s)
print('v14 patched')
