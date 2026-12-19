"""v16: live traffic colours (green/orange/red) from TomTom's free tier; owner key via config.json or rider's own key."""
s = open('/home/claude/rp/www/app.src.html').read()
def R(a, b, cnt=1):
    global s
    assert s.count(a) >= 1, ('MISSING', a[:90])
    s = s.replace(a, b, cnt)
R("function drawMap(){if(!MA.ready)return;", r"""function tKey(){return String(S.tkey||'').trim()||(CFG&&CFG.trafficKey)||''}
function tUrl(k){return `https://api.tomtom.com/traffic/map/4/tile/flow/${styleName()==='dark'?'relative0-dark':'relative0'}/{z}/{x}/{y}.png?key=${encodeURIComponent(k)}&tileSize=256`}
function trafficApply(){if(!MA.ready||!MA.m)return;const k=tKey(),on=S.traffic!==false&&!!k,url=on?tUrl(k):'';
 if(MA.kind==='gl'){const m=MA.m;try{if(!m.getSource)return;if(m.getSource('traffic')&&(!on||MA.tU!==url)){if(m.getLayer('traffic'))m.removeLayer('traffic');m.removeSource('traffic')}
  if(on&&!m.getSource('traffic')){m.addSource('traffic',{type:'raster',tiles:[url],tileSize:256,minzoom:5,maxzoom:20,attribution:'Live traffic © TomTom'});m.addLayer({id:'traffic',type:'raster',source:'traffic',minzoom:9,paint:{'raster-opacity':.9}},m.getLayer('alts')?'alts':undefined)}}catch(e){}}
 else{if(MA.tL&&(!on||MA.tU!==url||MA.tLMap!==MA.m)){try{MA.m.removeLayer(MA.tL)}catch(e){}MA.tL=null}if(on&&!MA.tL){MA.tL=L.tileLayer(url,{opacity:.9,minZoom:9,maxZoom:20,zIndex:5,attribution:'Live traffic © TomTom'}).addTo(MA.m);MA.tLMap=MA.m}}
 MA.tU=url}
function drawMap(){if(!MA.ready)return;trafficApply();""")
# re-add after every style load (setStyle wipes sources)
R("add('done','done',{'line-color':'#9aa4b8','line-width':7});", "add('done','done',{'line-color':'#9aa4b8','line-width':7});MA.tU='';trafficApply();")
# layers menu toggle
R('<label>Cameras and crossings<input type="checkbox" id="lyHz"></label>', '<label>Cameras and crossings<input type="checkbox" id="lyHz"></label><label>Live traffic<input type="checkbox" id="lyTr"></label>')
R("$('lyHz').checked=S.showHz}", "$('lyHz').checked=S.showHz;$('lyTr').checked=S.traffic!==false&&!!tKey()}")
R("['lyCh','lyRs','lyTilt','lyHz'].forEach(id=>$(id).addEventListener('change',e=>{S[{lyCh:'showCh',lyRs:'showRs',lyTilt:'tilt',lyHz:'showHz'}[id]]=e.target.checked;saveS();drawMap();drawHaz()}));",
  "['lyCh','lyRs','lyTilt','lyHz','lyTr'].forEach(id=>$(id).addEventListener('change',e=>{S[{lyCh:'showCh',lyRs:'showRs',lyTilt:'tilt',lyHz:'showHz',lyTr:'traffic'}[id]]=e.target.checked;saveS();if(id==='lyTr'&&e.target.checked&&!tKey()){e.target.checked=false;toast('Live traffic needs a free TomTom key. Add one in Settings, under Live traffic.')}drawMap();drawHaz()}));")
# settings
R("ferry:false,speedTips:true,learn:true,wind:true,showSig:true,sigVoice:false,", "ferry:false,speedTips:true,learn:true,wind:true,showSig:true,sigVoice:false,traffic:true,tkey:'',")
R("['sigVoice','Announce traffic signals','tog'],", "['sigVoice','Announce traffic signals','tog'],['traffic','Show live traffic (green, orange, red roads)','tog'],['tkey','Your own TomTom traffic key (optional)','text','','Free from developer.tomtom.com. Leave blank to use the app\\'s shared key.'],")
R("if(k==='cruise')LS.set('rp.cruiseSet',true);","if(k==='cruise')LS.set('rp.cruiseSet',true);if(k==='traffic'||k==='tkey'){trafficApply();renderLayersMenu()}")
R("CFG=Object.assign({},cfg,{checked:Date.now()})","CFG=Object.assign({},cfg,{checked:Date.now()});try{trafficApply()}catch(e){}")
R("const CHANGES={10:['", "const CHANGES={10:['Live traffic: roads turn green, orange or red by how busy they are (Layers button)','")
open('/home/claude/rp/www/app.src.html', 'w').write(s)
print('v16 patched')
