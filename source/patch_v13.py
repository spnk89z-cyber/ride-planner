"""v13: rider marker can never go missing: re-attach if the map was rebuilt, plus an in-map blue dot underneath."""
s = open('/home/claude/rp/www/app.src.html').read()
def R(a, b, cnt=1):
    global s
    assert s.count(a) >= 1, ('MISSING', a[:90])
    s = s.replace(a, b, cnt)
# re-create the DOM marker if it belongs to an old map or the other engine; also feed the in-map dot
R("function mapMe(c,hd){if(!MA.ready)return;", """function mapMe(c,hd){if(!MA.ready||!c||!isFinite(c.lat)||!isFinite(c.lng))return;MA.meC=c;
 if(MA.meM&&(MA.meK!==MA.kind||MA.meMap!==MA.m)){try{MA.meM.remove()}catch(e){}MA.meM=null}MA.meK=MA.kind;if(!MA.meM)MA.meMap=MA.m;
 try{if(MA.kind==='gl'){const src=MA.m.getSource&&MA.m.getSource('me');if(src)src.setData({type:'Feature',geometry:{type:'Point',coordinates:[c.lng,c.lat]},properties:{}})}
  else{if(!MA.meDot||MA.meDotMap!==MA.m){MA.meDotMap=MA.m;MA.meDot=L.circleMarker([c.lat,c.lng],{radius:10,color:'#fff',weight:3,fillColor:'#1f4fd8',fillOpacity:1,interactive:false}).addTo(MA.m)}else MA.meDot.setLatLng([c.lat,c.lng])}}catch(e){}""")
# in-map dot layers (survive DOM/marker problems), re-added with the other overlays after every style load
R("add('done','done',{'line-color':'#9aa4b8','line-width':7});glApply()}catch(e){}}",
  """add('done','done',{'line-color':'#9aa4b8','line-width':7});
  if(!m.getSource('me'))m.addSource('me',{type:'geojson',data:MA.meC?{type:'Feature',geometry:{type:'Point',coordinates:[MA.meC.lng,MA.meC.lat]},properties:{}}:EMP});
  if(!m.getLayer('me-halo'))m.addLayer({id:'me-halo',type:'circle',source:'me',paint:{'circle-radius':20,'circle-color':'#1f4fd8','circle-opacity':.22,'circle-pitch-alignment':'map'}});
  if(!m.getLayer('me-dot'))m.addLayer({id:'me-dot',type:'circle',source:'me',paint:{'circle-radius':10,'circle-color':'#1f4fd8','circle-stroke-color':'#fff','circle-stroke-width':3.5,'circle-pitch-alignment':'map'}});
  glApply()}catch(e){}}""")
R(".me{width:26px;", ".maplibregl-marker:has(.me),.lf-wrap{z-index:5!important}.me{width:26px;")
R("const CHANGES={10:['", "const CHANGES={10:['Your position marker always shows during a ride','")
open('/home/claude/rp/www/app.src.html', 'w').write(s)
print('v13 patched')
