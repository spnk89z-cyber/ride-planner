"""Deterministic browser regression tests (all third-party requests mocked)."""
import contextlib, hashlib, http.server, json, threading
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
def browser_test():
    source = (ROOT / 'app.html').read_text(encoding='utf-8')
    # Test-only access to the app's lexical core without adding production globals.
    hook = """window.__test={
        startRide,onFix,stopRide,renderSpeedometer,speedReading,speedEnergy,validPoint,cleanStops,cleanCommunity,cleanReviews,compat,simulate,liveBatteryAt,estBat,parseGpx,gmLink,verifyUpdate,localAnswer,localBrief,aiCall,pick,planRide,grpCode,
        setup({route,stations,bike,settings,elevation=null,loaded=true}){R=route;STN=stations||[];COMM=[];mine=[];S.bike=BIKES.find(x=>x.md===bike)||BIKES[0];Object.assign(S,settings||{});STN.forEach(c=>{c.off=c.off||0});ELE=elevation;WX=[];SIG=[];HAZ=[];stLoaded=loaded;PLAN=simulate();renderPlan();return{trust:PLAN.trust,missing:PLAN.missing,conditional:PLAN.conditional,final:PLAN.final,charges:PLAN.charges.map(c=>({km:c.km,ch:c.ch?.id||null,arrive:c.arrive,leave:c.leave}))};},
        live(x,adj=0){RIDE={along:x,adj};const result=estBat();RIDE=null;return result},
        setNote(id,state){notes[id]={s:state,t:Date.now()}},
        route(){return R},getPlan(){return PLAN},
        seedLearning(){LEARN[bikeLabel()]={f:1.1,n:2};renderLearnStatus()},learned(){return learnRec()},getCloud(){return S.cloudAI},freeRide(){R=null;PLAN=null;S.start=80;S.limits=false;S.voice=false;S.group='';startRide()},rideState(){return {energy:RIDE.energyPct,dist:RIDE.dist,speed:RIDE.spd}},stale(){RIDE.speedAt=Date.now()-20000;renderSpeedometer()}
    };"""
    document = source.replace('window.__rpBooted=true;',hook+'\nwindow.__rpBooted=true;')
    class Handler(http.server.SimpleHTTPRequestHandler):
        def __init__(self,*a,**kw):super().__init__(*a,directory=str(ROOT),**kw)
        def log_message(self,*a): pass
        def do_GET(self):
            if self.path.startswith('/test.html'):
                b=document.encode();self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
            else:super().do_GET()
    server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=server.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(headless=True, executable_path=__import__('os').environ.get('CHROMIUM_PATH'), args=['--no-sandbox'])
            context=browser.new_context(viewport={'width':390,'height':844},service_workers='block')
            page=context.new_page();errors=[];external=[]
            page.on('pageerror',lambda err:errors.append(str(err)))
            def intercept(route):
                url=route.request.url
                if url.startswith('http://127.0.0.1:'): return route.continue_()
                external.append(url)
                if 'config.json' in url:return route.fulfill(json=json.loads((ROOT/'config.json').read_text()))
                if 'community.json' in url:return route.fulfill(json=[])
                if 'reviews.json' in url:return route.fulfill(json={})
                return route.abort()
            page.route('**/*',intercept)
            page.add_init_script("""navigator.geolocation.watchPosition=()=>1;navigator.geolocation.clearWatch=()=>{};localStorage.setItem('rp.s', JSON.stringify({bike:{mk:'Raptee',md:'T30',t:'ev',kwh:5.4,kg:177,modes:[['Comfort',150,65],['Power',100,100],['Sprint',78,135]],con:[['ccs2',6.5],['socket',3.2]]},mode:'Comfort',voice:false,theme:'light'}));localStorage.setItem('rp.trip',JSON.stringify({stops:[{name:'',lat:null,lng:null},{name:'',lat:null,lng:null}]}))""")
            page.goto(f'http://127.0.0.1:{server.server_port}/test.html')
            page.wait_for_function('window.__rpBooted===true')
            assert page.title()=='Ride Planner'
            assert page.evaluate('window.__test.getCloud()') is False
            assert page.evaluate("""async()=>{try{await __test.aiCall([{role:'user',content:'test'}]);return false}catch(e){return true}}""")
            assert not any('pollinations' in url or 'generativelanguage' in url for url in external)
            assert page.evaluate("""()=>!__test.validPoint({lat:91,lng:10})&&!__test.cleanStops([{name:'X',lat:12,lng:80},{name:'Y',lat:0,lng:999}])""")
            assert page.evaluate("""()=>__test.cleanCommunity([{name:'x',lat:10,lng:80,kind:'ev',types:['ccs2','bad'],kw:'<img onerror=x>'},{lat:100,lng:0}]).length===1""")
            assert page.evaluate("""()=>__test.cleanReviews({x:[{r:999,ph:['javascript:alert(1)','https://example.com/a.jpg']}]}).x[0].r===5""")
            assert page.evaluate("""()=>__test.parseGpx('<gpx><trk><trkseg><trkpt lat="12" lon="80"/><trkpt lat="13" lon="81"/></trkseg></trk></gpx>').length===2""")
            assert page.evaluate("""()=>__test.parseGpx('<gpx><trkpt/><trkpt lat="13" lon="999"/></gpx>')===null""")
            assert page.evaluate("()=>/^[A-Z0-9]{12}$/.test(__test.grpCode())")
            # 250km route, 100km calibrated range, two correctly compatible stations
            data=dict(route=dict(D=250,dur=240,coords=[[12,80],[13,81],[14,82]],cum=[0,125,250],legs=[dict(km=250,min=240)],steps=[],pts=[dict(name='Start',lat=12,lng=80),dict(name='End',lat=14,lng=82)],offline=False,summary='Fixture'),
                      stations=[dict(id='bad',name='Marked bad',kind='ev',types=['ccs2'],lat=12.7,lng=80.7,along=85,off=0),dict(id='a',name='Station A',kind='ev',types=['ccs2'],kw=3,lat=12.6,lng=80.6,along=65,off=0),dict(id='b',name='Station B',kind='ev',types=['ccs2'],lat=13.1,lng=81.1,along=130,off=0),dict(id='c',name='Station C',kind='ev',types=['ccs2'],lat=13.6,lng=81.6,along=195,off=0)],
                      settings=dict(start=100,reserve=15,target=90,range=100,cruise=49,mode='Comfort',rest=0,unknown=False,learn=False,load='solo'))
            page.evaluate("()=>__test.setNote('bad','bad')")
            result=page.evaluate("d=>__test.setup(d)",data)
            print('Known station plan',result)
            assert all(c['ch']!='bad' for c in result['charges'])
            assert result['missing']==0 and result['trust']=='warn'
            ch=result['charges'][0]
            b1=page.evaluate("x=>__test.live(x)",ch['km']-0.1)
            b2=page.evaluate("x=>__test.live(x)",ch['km']+0.1)
            assert b2<=b1+0.01, (b1,b2)
            assert page.evaluate("()=>__test.compat({kind:'ev',comm:true,types:['type2']})") is False
            assert page.evaluate("()=>__test.compat({kind:'ev',comm:true,types:['ccs2']})") is True
            assert page.evaluate("()=>__test.compat({kind:'ev',comm:true,types:[]})") is False
            data['stations']=[]
            result=page.evaluate("d=>__test.setup(d)",data)
            assert result['missing']>0 and result['conditional'] and result['trust']=='bad'
            expect(page.locator('#planTrust')).to_contain_text('Action needed')
            assert 'conditional' in page.evaluate("()=>__test.localAnswer('is my battery enough?')").lower()
            assert 'no mapped station' in page.evaluate("()=>__test.localBrief()").lower()
            # Road cache and offline estimate must be visibly distinct
            data['route']['offline']=True
            result=page.evaluate("d=>__test.setup(d)",data)
            assert result['conditional']
            # Clean route view: no oversized panels, but hills and speed still change estimates.
            short=dict(route=dict(D=8,dur=15,coords=[[12,80],[12.05,80.05]],cum=[0,8],legs=[dict(km=8,min=15)],steps=[],pts=[dict(name='Start',lat=12,lng=80),dict(name='End',lat=12.05,lng=80.05)],offline=False,summary='Short route'),
                       stations=[],settings=dict(start=55,reserve=15,target=80,range=128,cruise=49,mode='Comfort',rest=0,unknown=False,learn=False,load='solo'))
            flat=page.evaluate("d=>__test.setup(d)",short)
            expect(page.locator('#pEnd')).to_contain_text('%')
            assert page.locator('#spdCard,#chartH,#chart,#eleInfo').count()==0
            assert page.get_by_text('Speed and range',exact=True).count()==0
            assert page.get_by_text('Battery and hills',exact=True).count()==0
            short['elevation']=dict(km=[0,8],h=[0,400])
            uphill=page.evaluate("d=>__test.setup(d)",short)
            assert uphill['final']<flat['final'],(uphill,flat)
            short['elevation']=None
            short['settings']['cruise']=65
            faster=page.evaluate("d=>__test.setup(d)",short)
            assert faster['final']<flat['final'],(faster,flat)
            # Actual OTA hash + wrong build/hash rejection
            cfg=json.loads((ROOT/'config.json').read_text()); assert cfg['sha256']==hashlib.sha256((ROOT/'app.html').read_bytes()).hexdigest()
            assert page.evaluate("async ([html,c])=>__test.verifyUpdate(html,c)",[source,cfg])
            assert not page.evaluate("async ([html,c])=>__test.verifyUpdate(html+'changed',c)",[source,cfg])
            assert not page.evaluate("async ([html,c])=>__test.verifyUpdate(html,{...c,build:c.build+1})",[source,cfg])
            page.evaluate("()=>__test.freeRide()")
            expect(page.locator('#speedo')).to_be_visible()
            page.evaluate("()=>{const t=Date.now();__test.onFix({timestamp:t-2000,coords:{latitude:12,longitude:80,accuracy:5,speed:15,heading:0}});__test.onFix({timestamp:t,coords:{latitude:12.00025,longitude:80,accuracy:5,speed:15,heading:0}})}")
            expect(page.locator('#spd')).to_have_text('54')
            state=page.evaluate("()=>__test.rideState()")
            assert state['energy']<80 and state['dist']>0, state
            expect(page.locator('#mapEnergy')).to_contain_text('%')
            page.evaluate("()=>__test.stale()")
            expect(page.locator('#spd')).to_have_text('–')
            page.evaluate("()=>__test.stopRide()")
            expect(page.locator('#speedo')).not_to_be_visible()
            page.locator('[data-tab=settings]').click();expect(page.locator('#setForm')).to_be_visible();expect(page.locator('#set_cloudAI')).not_to_be_checked()
            expect(page.locator('#set_geminiKey')).to_have_attribute('type','password')
            page.evaluate("()=>__test.seedLearning()")
            expect(page.locator('#learnStatus')).to_contain_text('Calibrated')
            page.get_by_role('button',name='Reset range learning').click()
            assert page.evaluate("()=>__test.learned()") is None
            expect(page.locator('#learnStatus')).to_contain_text('dashboard')
            assert not errors, errors
            browser.close()
    finally:server.shutdown();server.server_close()
if __name__=='__main__':browser_test();print('Browser regression tests passed.')
