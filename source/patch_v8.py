"""v8: close/cancel search (button + Android back), Google-style 'Choose on map' pin picker."""
s = open('/home/claude/rp/www/app.src.html').read()


def R(a, b, cnt=1):
    global s
    assert s.count(a) >= 1, ('MISSING', a[:90])
    s = s.replace(a, b, cnt)


XSVG = '<svg class="i" viewBox="0 0 24 24"><path d="M6 6l12 12M18 6 6 18"/></svg>'
PINSVG = '<svg class="i" viewBox="0 0 24 24"><path d="M12 22s7-6.5 7-12a7 7 0 0 0-14 0c0 5.5 7 12 7 12z"/><circle cx="12" cy="10" r="2.5"/></svg>'

# close button in sheet header
R('<div class="vh"><h2 id="planH">Where to?</h2>',
  f'<div class="vh"><button class="ib" id="srchX" data-act="closesearch" hidden aria-label="Close search" style="margin-right:4px">{XSVG}</button><h2 id="planH">Where to?</h2>')
# "Choose on map" button in the editor row
R('<button class="btn s p" data-act="plan" style="margin-left:auto">',
  f'<button class="btn s" data-act="choose">{PINSVG}<span>Choose on map</span></button><button class="btn s p" data-act="plan" style="margin-left:auto">')
# chooser overlay + styles
R('<section id="sheet">',
  f'''<div id="chooser" hidden><div id="chTop"><b id="chTitle">Move the map to the spot</b><small id="chWhere"></small></div><div id="chPin"><svg viewBox="0 0 24 24" width="44" height="44"><path d="M12 22s7-6.5 7-12a7 7 0 0 0-14 0c0 5.5 7 12 7 12z" fill="#e5484d" stroke="#fff" stroke-width="1.5"/><circle cx="12" cy="10" r="2.6" fill="#fff"/></svg></div><div id="chBar"><button class="btn" data-act="chcancel">Cancel</button><button class="btn p" id="chOk" data-act="chok">Set destination</button></div></div>
<style>#chooser{{position:fixed;inset:0;z-index:60;pointer-events:none}}#chTop,#chBar{{pointer-events:auto;position:absolute;left:12px;right:12px;background:var(--card,#fff);color:var(--ink,#111);border-radius:16px;box-shadow:0 6px 24px rgba(0,0,0,.25);padding:12px 14px}}#chTop{{top:calc(12px + env(safe-area-inset-top));display:grid;gap:2px}}#chTop small{{opacity:.7;font-size:13px}}#chBar{{bottom:calc(16px + env(safe-area-inset-bottom));display:flex;gap:10px}}#chBar .btn{{flex:1}}#chPin{{position:fixed;transform:translate(-50%,-100%);filter:drop-shadow(0 3px 4px rgba(0,0,0,.35))}}#chPin:after{{content:"";position:absolute;left:50%;bottom:-3px;width:8px;height:4px;margin-left:-4px;border-radius:50%;background:rgba(0,0,0,.35)}}</style>
<section id="sheet">''')

# search open/close state, tied to history so Android back closes it
R("function setSheet(n,anim){", """let SEARCHOPEN=false,CHOOSE=null;
function srchSync(n){const open=n==='full'&&!$('editor').hidden&&!RIDE&&!CHOOSE;const x=$('srchX');if(x)x.hidden=!open;if(open&&!SEARCHOPEN){SEARCHOPEN=true;try{if(!(history.state&&history.state.search))history.pushState({search:1,tab:'plan'},'')}catch(e){}}else if(!open)SEARCHOPEN=false}
function doCloseSearch(){SEARCHOPEN=false;clearTimeout(geoT);try{document.activeElement&&document.activeElement.blur()}catch(e){}document.querySelectorAll('.sug').forEach(e=>e.hidden=true);if(R&&T.stops.every(s2=>s2.lat!=null))editMode(false);setSheet(R?'half':'peek')}
function closeSearch(){if(history.state&&history.state.search){try{history.back();return}catch(e){}}doCloseSearch()}
function mapCtr(){const c=MA.m.getCenter();return{lat:+c.lat,lng:+c.lng}}
function chooseStart(i){if(!MA.ready){toast('The map is still loading');return}if(i==null||i<0){const e=T.stops.findIndex((s2,k)=>k>0&&s2.lat==null);i=e<0?T.stops.length-1:e}
 clearTimeout(geoT);CHOOSE={i,last:'',name:'',t:0};SEARCHOPEN=false;try{document.activeElement&&document.activeElement.blur()}catch(e){}document.querySelectorAll('.sug').forEach(e=>e.hidden=true);
 const n=T.stops.length;$('chOk').textContent=i===0?'Set as start':i===n-1?'Set destination':'Set this stop';$('chooser').hidden=false;$('srchX').hidden=true;
 const s0=T.stops[i];if(s0&&s0.lat!=null)mapCenterOn(s0,16);else if(T.stops[0]&&T.stops[0].lat!=null&&i>0)mapCenterOn(T.stops[0],15);
 SH.snap='peek';applySheet(0,true);try{history.pushState({choose:1,tab:'plan'},'')}catch(e){}
 const rc=MA.m.getContainer().getBoundingClientRect(),pin=$('chPin');pin.style.left=(rc.left+rc.width/2)+'px';pin.style.top=(rc.top+rc.height/2)+'px';
 clearInterval(chooseStart.iv);chooseStart.iv=setInterval(chooseTick,400);chooseTick()}
function chooseTick(){if(!CHOOSE)return;const c=mapCtr(),k=c.lat.toFixed(5)+','+c.lng.toFixed(5);if(k!==CHOOSE.last){CHOOSE.last=k;CHOOSE.t=Date.now();CHOOSE.name='';$('chWhere').textContent=`${c.lat.toFixed(5)}, ${c.lng.toFixed(5)} · ${where(c)}`;return}
 if(!CHOOSE.name&&!CHOOSE.busy&&Date.now()-CHOOSE.t>900&&navigator.onLine!==false){CHOOSE.busy=1;const kk=k;fetchJ(`https://nominatim.openstreetmap.org/reverse?format=jsonv2&zoom=18&addressdetails=1&accept-language=en&lat=${c.lat}&lon=${c.lng}`,{},8000).then(j=>{if(CHOOSE&&CHOOSE.last===kk){const a=j.address||{};CHOOSE.name=j.name||[a.house_number,a.road].filter(Boolean).join(' ')||a.neighbourhood||a.suburb||shortName(j)||'';$('chWhere').textContent=(CHOOSE.name?CHOOSE.name+' · ':'')+(j.display_name||'').split(',').slice(1,3).join(',').trim()}}).catch(()=>{}).finally(()=>{if(CHOOSE)CHOOSE.busy=0})}}
function chooseEnd(ok){if(!CHOOSE)return;const ch=CHOOSE;CHOOSE=null;clearInterval(chooseStart.iv);$('chooser').hidden=true;
 if(ok){const c=mapCtr(),nm=ch.name||`Pin near ${near(c).name}`;T.stops[ch.i]={name:nm,lat:c.lat,lng:c.lng};addRecent(T.stops[ch.i]);saveTrip();renderStops();
  setSheet('half');if(T.stops.every(s2=>s2.lat!=null))autoPlan();else{editMode(true)}toast(`${nm} set. Long-press it on the map to save it as My place.`)}
 else setSheet(R?'half':'peek')}
function setSheet(n,anim){srchSync(n);""")

# back button handling: chooser first, then search
R("onWin('popstate',e=>{", "onWin('popstate',e=>{if(window.__rpSkipPop){window.__rpSkipPop=0;return}if(CHOOSE&&$('modal').hidden){chooseEnd(false);return}if(SEARCHOPEN&&$('modal').hidden){doCloseSearch();return}")

# 'Choose on map' as first suggestion while typing
R("SUG[i]=loc;showSug(i);clearTimeout(geoT);", "SUG[i]=q?[{name:'Choose on map',sub:'Drop a pin anywhere, like Google Maps',act:'choose'}].concat(loc):loc;showSug(i);clearTimeout(geoT);")
R("SUG[i]=all.slice(0,10);", "SUG[i]=[{name:'Choose on map',sub:'Drop a pin anywhere, like Google Maps',act:'choose'}].concat(all.filter(x=>x.act!=='choose')).slice(0,11);")
R("if(SUG[i].length===loc.length&&!loc.length)SUG[i]=", "if(SUG[i].length<=1&&!loc.filter(x=>x.act!=='choose').length)SUG[i]=")
R("""${s.sub==='Recent'?IC.clock:s.sub==='My place'?IC.spark:IC.pin}""", """${s.act==='choose'?IC.gps:s.sub==='Recent'?IC.clock:s.sub==='My place'?IC.spark:IC.pin}""")

R("if(!$('st'+i)||$('st'+i).value!==v)return;", "if(!$('st'+i)||$('st'+i).value!==v||document.activeElement!==$('st'+i))return;")
# actions
R(" case'places':placesModal();break;", """ case'places':placesModal();break;
 case'closesearch':closeSearch();break;
 case'choose':chooseStart(d.i!=null&&d.j!=null?+d.i:null);break;
 case'chok':chooseEnd(true);if(history.state&&history.state.choose){window.__rpSkipPop=1;history.back()}break;
 case'chcancel':if(history.state&&history.state.choose)history.back();else chooseEnd(false);break;""")

R("const CHANGES={7:[", "const CHANGES={8:['Close search with the ✕ or your phone\\'s Back button to return to the map','Choose on map: move the map under a pin to set your start, stop or destination, like Google Maps'],7:[")
open('/home/claude/rp/www/app.src.html', 'w').write(s)
print('v8 patched')
