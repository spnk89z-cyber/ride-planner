"""v12 (replaces v11): keep alternative routes visible while riding and switch to one when the rider follows it;
snap the rider marker to the road; ignore poor GPS fixes for rerouting."""
s = open('/home/claude/rp/www/app.src.html').read()


def R(a, b, cnt=1):
    global s
    assert s.count(a) >= 1, ('MISSING', a[:90])
    s = s.replace(a, b, cnt)


# helpers
R("function nextSteps(){", r"""function routeOff(A,c){const C=A.coords;let best=1e9;const k=Math.cos(c.lat*Math.PI/180)*111.32,ky=110.57;for(let i=0;i<C.length-1;i++){const a=C[i],b=C[i+1];if(Math.abs(a[0]-c.lat)>0.05&&Math.abs(b[0]-c.lat)>0.05)continue;if(Math.abs(a[1]-c.lng)>0.05&&Math.abs(b[1]-c.lng)>0.05)continue;const bx=(b[1]-a[1])*k,by=(b[0]-a[0])*ky,px=(c.lng-a[1])*k,py=(c.lat-a[0])*ky,l2=bx*bx+by*by,t=l2?Math.min(1,Math.max(0,(px*bx+py*by)/l2)):0;const d=Math.hypot(px-t*bx,py-t*by);if(d<best)best=d}return best}
function altCheck(c,s,acc){if(!RIDE||s.off<0.05||ALTS.length<2||acc>50)return false;const j=ALTS.findIndex((A,k)=>k!==altIdx&&A&&A.coords&&routeOff(A,c)<0.035);
 if(j<0){RIDE.ah=null;return false}RIDE.ah=RIDE.ah&&RIDE.ah.j===j?{j,n:RIDE.ah.n+1}:{j,n:1};if(RIDE.ah.n<2)return false;RIDE.ah=null;
 const b0=estBat();altIdx=j;R=ALTS[j];STN=STN.map(x=>Object.assign(x,projectOnRoute(x.lat,x.lng)));const s2=projectOnRoute(c.lat,c.lng);RIDE.idx=s2.i;RIDE.along=s2.along;RIDE.off=0;RIDE.said={};
 replan();if(b0!=null){RIDE.adj=0;RIDE.adj=b0-estBat()}cacheSave();toast('You took another route. Following it now.');vib(60);if(voiceLang()==='en')speak('Following the route you took.');return true}
function dispPos(c,acc){if(!R||R.coords.length<2||!RIDE)return{c,hd:RIDE&&RIDE.hd};const s=snap(c);if(s.off<0.03&&acc<60){const a=R.coords[s.i],b=R.coords[s.i+1]||a,t=s.t||0;const p={lat:a[0]+(b[0]-a[0])*t,lng:a[1]+(b[1]-a[1])*t};const hd=a!==b?bearingOf({lat:a[0],lng:a[1]},{lat:b[0],lng:b[1]}):RIDE.hd;return{c:p,hd:(RIDE.spd||0)>3?hd:RIDE.hd}}return{c,hd:RIDE.hd}}
function nextSteps(){""")
# marker + camera use the road-snapped position
R("mapMe(c,RIDE.hd);if(S.follow&&Date.now()-RIDE.free>12000){$('recenter').hidden=true;mapFollow(c,RIDE.hd,spd)}",
  "{const dp=dispPos(c,acc);mapMe(dp.c,dp.hd);if(S.follow&&Date.now()-RIDE.free>12000){$('recenter').hidden=true;mapFollow(dp.c,dp.hd,spd)}}")
# alt-route switching before reroute; GPS accuracy-aware off-route counting
R("if(R&&R.coords.length>1){const s=snap(c);RIDE.idx=s.i;RIDE.along=s.along;RIDE.offd=s.off;RIDE.off=s.off>0.15?RIDE.off+1:0;",
  "if(R&&R.coords.length>1){let s=snap(c);if(altCheck(c,s,acc))s=snap(c);RIDE.idx=s.i;RIDE.along=s.along;RIDE.offd=s.off;RIDE.off=acc>80?RIDE.off:(s.off>Math.max(0.15,acc*0.0015)?RIDE.off+1:0);")
# route line begins exactly at the snapped marker
R("mapDone((s.off<0.04?[[c.lat,c.lng]]:[pt]).concat(R.coords.slice(s.i+1)))", "mapDone([pt].concat(R.coords.slice(s.i+1)))")
# weak GPS hint
R("RIDE.acc=acc;", "RIDE.acc=acc;{const gc=$('hGps');if(gc&&acc>80)gc.textContent=`Weak GPS signal (±${Math.round(acc)} m). Keep the phone where it can see the sky.`}")
R("const CHANGES={10:['", "const CHANGES={10:['If you ride along one of the other suggested routes, Ride Planner now switches to it automatically','Your position now sits on the road, and weak GPS no longer causes false reroutes','")
open('/home/claude/rp/www/app.src.html', 'w').write(s)
print('v12 patched')
