"""v10: Google-style navigation line: travelled part disappears, route starts at the rider, no straight connector when off route."""
s = open('/home/claude/rp/www/app.src.html').read()


def R(a, b, cnt=1):
    global s
    assert s.count(a) >= 1, ('MISSING', a[:90])
    s = s.replace(a, b, cnt)


R("return{off:Math.hypot(px-t*bx,py-t*by),along:R.cum[i]+t*(R.cum[i+1]-R.cum[i]),i}}",
  "return{off:Math.hypot(px-t*bx,py-t*by),along:R.cum[i]+t*(R.cum[i+1]-R.cum[i]),i,t}}")
# route ahead of the rider replaces the grey 'done' line
R("mapDone(R.coords.slice(0,s.i+1).concat([[c.lat,c.lng]]));",
  "{const a=R.coords[s.i],b=R.coords[s.i+1]||a,tt=s.t||0,pt=[a[0]+(b[0]-a[0])*tt,a[1]+(b[1]-a[1])*tt];MA.data.off=s.off>0.15;mapDone((s.off<0.04?[[c.lat,c.lng]]:[pt]).concat(R.coords.slice(s.i+1)))}")
# GL: draw 'done' (now = route ahead) instead of full route while riding
R("m.getSource('route').setData(d.route?ls(d.route):EMP);", "m.getSource('route').setData(d.done&&d.done.length>1?ls(d.done):d.route?ls(d.route):EMP);")
R("m.getSource('done').setData(d.done&&d.done.length>1?ls(d.done):EMP);", "m.getSource('done').setData(EMP);")
R("add('route-case','route',{'line-color':'#0a2f7a','line-width':12,'line-opacity':.35});add('route','route',{'line-color':'#2f6bff','line-width':7});",
  "add('route-case','route',{'line-color':'#1236a3','line-width':['interpolate',['linear'],['zoom'],10,7,15,12,18,20],'line-opacity':.95});add('route','route',{'line-color':'#3b78ff','line-width':['interpolate',['linear'],['zoom'],10,4,15,8,18,14]});")
R("try{m.setPaintProperty('route','line-color',d.off?'#7f93c9':'#2f6bff')}catch(e){}", "try{m.setPaintProperty('route','line-color',d.off?'#7f93c9':'#3b78ff')}catch(e){}")
# Leaflet fallback, same behaviour
R("if(d.route){MA.lines.push(L.polyline(d.route,{color:'#0a2f7a',weight:12,opacity:.3}).addTo(m),L.polyline(d.route,{color:d.off?'#7f93c9':'#2f6bff',weight:7}).addTo(m))}if(d.done&&d.done.length>1)MA.lines.push(L.polyline(d.done,{color:'#9aa4b8',weight:7}).addTo(m))}",
  "const rr=d.done&&d.done.length>1?d.done:d.route;if(rr){MA.lines.push(L.polyline(rr,{color:'#1236a3',weight:12,opacity:.95}).addTo(m),L.polyline(rr,{color:d.off?'#7f93c9':'#3b78ff',weight:8}).addTo(m))}}")
R("mapDone(null);", "MA.data.off=false;mapDone(null);")
R("const CHANGES={9:[", "const CHANGES={10:['Navigation line now looks like Google Maps: the road you have covered disappears and the blue line starts at you'],9:[")
open('/home/claude/rp/www/app.src.html', 'w').write(s)
print('v10 patched')
