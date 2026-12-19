"""v7: My places (named saved spots), Photon as second search engine, Google Maps link / coordinate paste, report missing place to OpenStreetMap."""
s = open('/home/claude/rp/www/app.src.html').read()


def R(a, b, cnt=1):
    global s
    assert s.count(a) >= 1, ('MISSING', a[:90])
    s = s.replace(a, b, cnt)


# coordinates from Google Maps links (!3d..!4d.., @lat,lng, q=lat,lng) and plain pairs
R("function coordsOf(s){", """function coordsOf(s){s=String(s);const g=s.match(/!3d(-?\\d+\\.\\d+)!4d(-?\\d+\\.\\d+)/);if(g)return{lat:+g[1],lng:+g[2]};return coordsOf0(s)}
function coordsOf0(s){""")

# saved places store
R("function renderRecent(){", """let PLACES=LS.get('rp.places',[]);
function savePlaces(){LS.set('rp.places',PLACES);renderRecent()}
function addPlace(name,lat,lng){name=String(name||'').trim().slice(0,40);if(!name)return;PLACES=PLACES.filter(p=>p.name.toLowerCase()!==name.toLowerCase());PLACES.unshift({name,lat:+lat,lng:+lng});savePlaces();toast(`Saved "${name}". It now shows first when you search.`)}
function placeNameModal(lat,lng,def){openModal(`<div class="mh"><h2>Save this place</h2><button class="ib" data-act="close">${IC.x}</button></div><div class="mb"><p class="mut" style="font-size:13px">Give it the name you search for, like your apartment, office or favourite tea stop.</p><input id="plName" maxlength="40" value="${esc(def||'')}" placeholder="e.g. Viva City" style="margin-top:8px"><button class="btn p w" style="margin-top:12px" data-act="plsave" data-lat="${lat}" data-lng="${lng}">Save</button><button class="btn w" style="margin-top:8px" data-act="osmnote" data-lat="${lat}" data-lng="${lng}">Missing from the map? Tell OpenStreetMap</button></div>`);setTimeout(()=>{const e=$('plName');e&&e.focus()},200)}
function placesModal(){openModal(`<div class="mh"><h2>My places</h2><button class="ib" data-act="close">${IC.x}</button></div><div class="mb"><p class="mut" style="font-size:13px">Places the free map doesn't know, like your apartment. To add one, long-press the map, or save where you are now.</p><button class="btn p w" style="margin:10px 0" data-act="plhere">Save where I am now</button>${PLACES.length?PLACES.map((p,k)=>`<div class="row" style="justify-content:space-between;padding:8px 0;border-top:1px solid var(--line)"><span><b>${esc(p.name)}</b><br><small class="mut">${p.lat.toFixed(5)}, ${p.lng.toFixed(5)}</small></span><button class="btn" data-act="pldel" data-k="${k}">Delete</button></div>`).join(''):'<p class="mut">No saved places yet.</p>'}</div>`)}
function renderRecent(){""")
R("$('recent').innerHTML=r.map(", "$('recent').innerHTML=PLACES.map((p,k)=>`<button class=\"chip\" data-act=\"plgo\" data-k=\"${k}\">${IC.pin.replace('class=\"i\"','class=\"i\" style=\"width:15px;height:15px\"')}${esc(p.name)}</button>`).join('')+`<button class=\"chip\" data-act=\"places\">＋ My places</button>`+r.map(")

# search: saved places first, then Nominatim + Photon merged
R("const loc=q?recent.filter(", "const loc=q?PLACES.filter(p=>p.name.toLowerCase().includes(q)).slice(0,4).map(p=>Object.assign({sub:'My place'},p)).concat(recent.filter(")
R(".concat(CITIES.filter(x=>x[0].toLowerCase().includes(q)).slice(0,5).map(x=>({name:x[0],sub:'City',lat:x[1],lng:x[2]}))):[];",
  ".concat(CITIES.filter(x=>x[0].toLowerCase().includes(q)).slice(0,5).map(x=>({name:x[0],sub:'City',lat:x[1],lng:x[2]})))):[];\n if(/goo\\.gl|maps\\.app/i.test(v)&&!c)toast('Short Google links cannot be read here. In Google Maps, long-press the spot, copy the numbers shown at the top, and paste them here.');")
R("""geoT=setTimeout(async()=>{try{const j=await fetchJ(`https://nominatim.openstreetmap.org/search?format=jsonv2&limit=6&countrycodes=in&addressdetails=1&accept-language=en&q=${encodeURIComponent(v)}`,{},12000);if(!$('st'+i)||$('st'+i).value!==v)return;
  SUG[i]=loc.concat(j.map(r=>({name:shortName(r),sub:(r.display_name||'').split(',').slice(1,4).join(',').trim(),lat:+r.lat,lng:+r.lon}))).slice(0,9);showSug(i)}catch(e){}},500)""",
  """geoT=setTimeout(async()=>{const bias=(T.stops[0]&&T.stops[0].lat!=null)?T.stops[0]:null;
  const [a,b]=await Promise.allSettled([fetchJ(`https://nominatim.openstreetmap.org/search?format=jsonv2&limit=6&countrycodes=in&addressdetails=1&accept-language=en&q=${encodeURIComponent(v)}`,{},12000),
   fetchJ(`https://photon.komoot.io/api/?q=${encodeURIComponent(v)}&limit=6&lang=en&bbox=68,6,98,37${bias?`&lat=${bias.lat.toFixed(3)}&lon=${bias.lng.toFixed(3)}`:''}`,{},12000)]);
  if(!$('st'+i)||$('st'+i).value!==v)return;
  const n1=a.status==='fulfilled'&&Array.isArray(a.value)?a.value.map(r=>({name:shortName(r),sub:(r.display_name||'').split(',').slice(1,4).join(',').trim(),lat:+r.lat,lng:+r.lon})):[];
  const n2=b.status==='fulfilled'&&b.value&&b.value.features?b.value.features.map(f=>{const p=f.properties||{},g=f.geometry&&f.geometry.coordinates;return g?{name:p.name||p.street||p.district||p.city,sub:[p.district||p.locality,p.city,p.state].filter(Boolean).filter(x=>x!==p.name).join(', '),lat:+g[1],lng:+g[0]}:null}).filter(x=>x&&x.name):[];
  const all=[];for(const r of loc.concat(n1,n2))if(!all.some(x=>hav(x,r)<0.15&&x.name.toLowerCase()===r.name.toLowerCase()))all.push(r);
  SUG[i]=all.slice(0,10);if(SUG[i].length===loc.length&&!loc.length)SUG[i]=[{name:'Not found? Save it as My place',sub:'Long-press the spot on the map, or save where you are now',act:'places'}];showSug(i)},500)""")
R("""el.innerHTML=L2.map((s,j)=>`<button data-act="pick" data-i="${i}" data-j="${j}">${s.sub==='Recent'?IC.clock:IC.pin}""",
  """el.innerHTML=L2.map((s,j)=>`<button data-act="${s.act||'pick'}" data-i="${i}" data-j="${j}">${s.sub==='Recent'?IC.clock:s.sub==='My place'?IC.spark:IC.pin}""")

# long-press: save as my place
R("""<button class="btn w" data-act="lpst" data-lat="${lat}" data-lng="${lng}">""",
  """<button class="btn w" data-act="plname" data-lat="${lat}" data-lng="${lng}">Save as my place (home, apartment…)</button><button class="btn w" data-act="lpst" data-lat="${lat}" data-lng="${lng}">""")

# actions
R(" case'rec':{", """ case'places':placesModal();break;
 case'plname':placeNameModal(+d.lat,+d.lng,'');break;
 case'plsave':{const nm=$('plName')&&$('plName').value;if(!String(nm||'').trim()){toast('Type a name first');break}addPlace(nm,+d.lat,+d.lng);closeModal();break}
 case'pldel':PLACES.splice(+d.k,1);savePlaces();placesModal();break;
 case'plhere':status('Finding your location…',true);getPos().then(p=>{status('');placeNameModal(p.coords.latitude,p.coords.longitude,'')}).catch(()=>{status('');toast('Could not get your location. Turn on location and allow it for this app.')});break;
 case'plgo':{const p=PLACES[+d.k];if(!p)break;const i=T.stops.findIndex((s,k)=>k>0&&s.lat==null);T.stops[i<0?T.stops.length-1:i]={name:p.name,lat:p.lat,lng:p.lng};saveTrip();renderStops();autoPlan();break}
 case'osmnote':openExt(`https://www.openstreetmap.org/note/new?lat=${(+d.lat).toFixed(6)}&lon=${(+d.lng).toFixed(6)}#map=19/${(+d.lat).toFixed(6)}/${(+d.lng).toFixed(6)}`);break;
 case'rec':{""")

R("const CHANGES={6:[", "const CHANGES={7:['My places: save your apartment, office or any spot the map doesn\\'t know, with your own name for it. Long-press the map or save where you are now','Search now uses two free map engines, so more places turn up','Paste coordinates or a full Google Maps link as a stop'],6:[")
open('/home/claude/rp/www/app.src.html', 'w').write(s)
print('v7 patched')
