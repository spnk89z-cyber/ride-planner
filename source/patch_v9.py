"""v9: voice search, home-screen shortcut handling (#sc=), rider charger reviews & photos."""
s = open('/home/claude/rp/www/app.src.html').read()


def R(a, b, cnt=1):
    global s
    assert s.count(a) >= 1, ('MISSING', a[:90])
    s = s.replace(a, b, cnt)


MIC = '<svg class="i" viewBox="0 0 24 24"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/></svg>'

# voice button in the search editor
R('<button class="btn s" data-act="choose">', f'<button class="btn s" data-act="voice" aria-label="Voice search">{MIC}</button><button class="btn s" data-act="choose">')

R("function readHash(){", r"""const VLANG={en:'en-IN',hi:'hi-IN',ta:'ta-IN',kn:'kn-IN',te:'te-IN'};
function startVoice(){const tag=VLANG[S.lang]||'en-IN';
 if(NB&&NB.voice){try{NB.voice(tag);return}catch(e){}}
 const SR=window.SpeechRecognition||window.webkitSpeechRecognition;
 if(SR){try{const r=new SR();r.lang=tag;r.interimResults=false;r.onresult=e=>rpVoice(e.results[0][0].transcript);r.onerror=()=>toast('Could not hear that. Try again.');r.start();toast('Listening… say where to ride');return}catch(e){}}
 toast(NB?'Voice search needs the latest app version. Update the app from Settings.':'Voice search is not supported in this browser.')}
window.rpVoice=function(txt){txt=String(txt||'').trim();if(!txt)return;
 let q=txt.replace(/^(please\s+)?(take me to|navigate to|navigate|go to|ride to|directions to|route to|drive to|i want to go to|let'?s go to)\s+/i,'').replace(/[.!?]+$/,'').trim();
 const n=T.stops.length,di=T.stops.findIndex((x,k)=>k>0&&x.lat==null),i=di<0?n-1:di;
 const pl=PLACES.find(p=>p.name.toLowerCase()===q.toLowerCase())||PLACES.find(p=>q.toLowerCase().includes(p.name.toLowerCase())||p.name.toLowerCase().includes(q.toLowerCase()));
 if(/^(home|my home|ghar|veedu|mane|illu)$/i.test(q)){const h=homePlace();if(h){T.stops[i]={name:h.name,lat:h.lat,lng:h.lng};saveTrip();renderStops();if(T.stops[0].lat==null)useGPS(true);else autoPlan();toast(`Riding to ${h.name}`);return}}
 if(pl){T.stops[i]={name:pl.name,lat:pl.lat,lng:pl.lng};saveTrip();renderStops();if(T.stops[0].lat==null)useGPS(true);else autoPlan();toast(`Riding to ${pl.name}`);return}
 show('plan');editMode(true);setTimeout(()=>{const el=$('st'+i);if(el){el.value=q;el.focus();onStopInput(i,q)}if(T.stops[0].lat==null)useGPS(true)},350);toast(`Heard: "${txt}"`)};
function homePlace(){return PLACES.find(p=>/^(my\s+)?home$/i.test(p.name))||PLACES.find(p=>/home|house|flat|apartment/i.test(p.name))||PLACES[0]||null}
function whenMap(fn,n){n=n||0;if(MA.ready)return fn();if(n<40)setTimeout(()=>whenMap(fn,n+1),250)}
async function scNearest(){toast(isEV()?'Finding the nearest charger…':'Finding the nearest fuel station…');
 try{const g=await getPos();const c={lat:g.coords.latitude,lng:g.coords.longitude};let best=null;
  for(const r of [8,25,60]){const els=await overpass(`[out:json][timeout:60];${isEV()?'nwr["amenity"="charging_station"]':'nwr["amenity"="fuel"]'}(around:${r*1000},${c.lat.toFixed(5)},${c.lng.toFixed(5)});out center tags;`);
   const L2=els.map(parseStation).filter(x=>x&&compat(x)).map(x=>Object.assign(x,{d:hav(c,x)})).sort((a,b)=>(!!a.unk-!!b.unk)||a.d-b.d);if(L2.length){best=L2[0];break}}
  if(!best){toast(isEV()?'No compatible charger found within 60 km.':'No fuel station found within 60 km.');return}
  let nm='My location';try{nm=(await myPlace()).name}catch(e){}
  T.stops=[{name:nm,lat:c.lat,lng:c.lng},{name:best.name,lat:best.lat,lng:best.lng}];saveTrip();renderStops();show('plan');planRide();toast(`${best.name}, ${best.d.toFixed(1)} km away`)}
 catch(e){toast('Turn on location to find the nearest station.')}}
function runShortcut(k){if(k==='home'){const h=homePlace();if(!h){placesModal();toast('Save your home first: tap "Save where I am now" when you are home.');return}T.stops=[{name:'',lat:null,lng:null},{name:h.name,lat:h.lat,lng:h.lng}];saveTrip();renderStops();show('plan');useGPS(true);toast(`Riding to ${h.name}`)}
 else if(k==='charger')scNearest();
 else if(k==='choose'){show('plan');whenMap(()=>chooseStart(null))}
 else if(k==='voice')startVoice()}
function readHash(){{const sc=(location.hash||'').match(/[#&]sc=(\w+)/);if(sc)setTimeout(()=>runShortcut(sc[1]),900)}""")

# ---------- charger reviews & photos ----------
R("let PLACES=LS.get('rp.places',[]);", r"""let PLACES=LS.get('rp.places',[]);
let REV=LS.get('rp.rev',{});
function revOf(c){return c&&REV[c.id]||[]}
function revSum(c){const L2=revOf(c);if(!L2.length)return'';const rs=L2.filter(x=>x.r>0),av=rs.length?rs.reduce((a,x)=>a+x.r,0)/rs.length:0;return(av?`★ ${av.toFixed(1)} · `:'')+`${L2.length} rider review${L2.length>1?'s':''}`+(L2.some(x=>x.ph&&x.ph.length)?' · photos':'')}
function revModal(id,name,lat,lng){const c={id,name,lat:+lat,lng:+lng},L2=revOf(c);
 openModal(`<div class="mh"><h2>${esc(name)}</h2><button class="ib" data-act="close">${IC.x}</button></div><div class="mb"><p class="mut" style="font-size:13px">Reviews and photos from Ride Planner riders.</p>${L2.length?L2.map(x=>`<div style="border-top:1px solid var(--line);padding:10px 0"><b>${x.r>0?'★'.repeat(Math.round(x.r))+'☆'.repeat(5-Math.round(x.r))+' ':''}</b><small class="mut">${esc(x.by||'Rider')}${x.d?' · '+esc(x.d):''}</small>${x.t?`<p style="margin:4px 0">${esc(x.t)}</p>`:''}${(x.ph||[]).filter(u=>/^https:\/\//.test(u)).map(u=>`<img src="${esc(u)}" loading="lazy" alt="Photo of the station" data-act="ext" data-u="${esc(u)}" style="width:31%;aspect-ratio:1;object-fit:cover;border-radius:10px;margin:4px 2% 0 0">`).join('')}</div>`).join(''):'<p class="mut">No reviews yet. Be the first.</p>'}
 <button class="btn p w" style="margin-top:12px" data-act="addrev" data-id="${esc(id)}" data-n="${esc(name)}" data-lat="${lat}" data-lng="${lng}">Add a review or photo</button><p class="mut" style="font-size:12px;margin-top:6px">Opens a short form on GitHub (free account). Reviews appear for every rider after a quick check.</p></div>`)}
function addRevUrl(id,name,lat,lng){const body=`Station: ${name}\nStation ID: ${id}\nLocation: ${(+lat).toFixed(5)}, ${(+lng).toFixed(5)}\nBike: ${bikeLabel()}\n\nRating (1-5): \nWorking today? (yes / no): \nPlug types and power you saw: \nYour review: \n\nPhotos: drag photos into this box or tap the image button below.\n`;
 return `${REPO}/issues/new?title=${encodeURIComponent('Charger review: '+name)}&labels=charger-review&body=${encodeURIComponent(body)}`}
async function loadReviews(){try{const j=await fetchJ(BASE+((CFG&&CFG.reviews)||'reviews.json')+'?t='+Date.now(),{cache:'no-store'},12000);if(j&&typeof j==='object'&&!Array.isArray(j)){REV=j;LS.set('rp.rev',REV)}}catch(e){}}""")
R("""<div class="row"><button class="o" data-act="nav" data-lat="${c.lat}" data-lng="${c.lng}">Navigate</button>""",
  """<br><a href="#" data-act="revs" data-id="${esc(c.id)}" data-n="${esc(c.name)}" data-lat="${c.lat}" data-lng="${c.lng}">${revSum(c)||'Reviews and photos'}</a><div class="row"><button class="o" data-act="nav" data-lat="${c.lat}" data-lng="${c.lng}">Navigate</button>""")
R("""${n?' · you: '+(n.s==='ok'?'working':'not working'):''}</p></span>""",
  """${n?' · you: '+(n.s==='ok'?'working':'not working'):''}</p><a href="#" data-act="revs" data-id="${esc(c.id)}" data-n="${esc(c.name)}" data-lat="${c.lat}" data-lng="${c.lng}" style="font-size:12.5px">${revSum(c)||'Reviews and photos'}</a></span>""")
R("  if(cfg.community){", "  loadReviews();\n  if(cfg.community){")

# actions
R(" case'places':placesModal();break;", """ case'places':placesModal();break;
 case'voice':startVoice();break;
 case'revs':revModal(d.id,d.n,d.lat,d.lng);break;
 case'addrev':openExt(addRevUrl(d.id,d.n,d.lat,d.lng));break;""")

R("const CHANGES={8:[", "const CHANGES={9:['Voice search: tap the mic and say where to ride, in English, Hindi, Tamil, Kannada or Telugu','Home screen shortcuts: long-press the app icon for Ride home, Nearest charger, Choose on map and Voice search (needs app update)','Charger reviews and photos from other riders, and you can add your own'],8:[")
open('/home/claude/rp/www/app.src.html', 'w').write(s)
print('v9 patched')
