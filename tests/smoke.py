"""Deterministic browser regression tests (all third-party requests mocked)."""
import contextlib, hashlib, http.server, json, threading, time, zipfile
from urllib.parse import urlparse, parse_qs
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
def browser_test():
    source = (ROOT / 'app.html').read_text(encoding='utf-8')
    # Test-only access to the app's lexical core without adding production globals.
    hook = """window.__test={
        loadWeather,routeWeatherReport,weatherSamples,renderRouteWeather,staleWeather(){WX_META.lastGood=Date.now()-91*60e3;renderRouteWeather()},startRide,onFix,stopRide,renderSpeedometer,speedReading,speedEnergy,validPoint,cleanStops,cleanCommunity,cleanReviews,compat,simulate,liveBatteryAt,estBat,parseGpx,gmLink,verifyUpdate,localAnswer,localBrief,aiCall,pick,planRide,grpCode,
        setup({route,stations,bike,settings,elevation=null,loaded=true}){R=route;STN=stations||[];COMM=[];mine=[];S.bike=BIKES.find(x=>x.md===bike)||BIKES[0];Object.assign(S,settings||{});STN.forEach(c=>{c.off=c.off||0});ELE=elevation;WX=[];SIG=[];HAZ=[];stLoaded=loaded;PLAN=simulate();renderPlan();return{trust:PLAN.trust,missing:PLAN.missing,conditional:PLAN.conditional,final:PLAN.final,charges:PLAN.charges.map(c=>({km:c.km,ch:c.ch?.id||null,arrive:c.arrive,leave:c.leave}))};},
        live(x,adj=0){RIDE={along:x,adj};const result=estBat();RIDE=null;return result},
        setNote(id,state){notes[id]={s:state,t:Date.now()}},
        route(){return R},getPlan(){return PLAN},
        seedLearning(){LEARN[bikeLabel()]={f:1.1,n:2};renderLearnStatus()},learned(){return learnRec()},getCloud(){return S.cloudAI},getCrash(){return S.crash},setOffset(v){S.dashOffset=v;renderSpeedometer()},panel(){return SH.snap},trafficStatus,trafficTest(){const old=MA.m,ready=MA.ready,kind=MA.kind,tu=MA.tU;let before=null;MA.m={getSource:()=>null,getLayer:id=>id==="me-halo"?{}:null,addSource(){},addLayer(l,b){before=b}};MA.ready=true;MA.kind="gl";S.tkey="mock-key";trafficApply();trafficStatus("live");const label=$("trafficState").textContent;S.tkey="";MA.m=old;MA.ready=ready;MA.kind=kind;MA.tU=tu;trafficStatus("loading");return{before,label}},freeRide(){R=null;PLAN=null;S.start=80;S.limits=false;S.voice=false;S.group='';startRide()},rideState(){return {energy:RIDE.energyPct,dist:RIDE.dist,speed:RIDE.spd}},stale(){RIDE.speedAt=Date.now()-20000;renderSpeedometer()}
    };"""
    document = source.replace('window.__rpBooted=true;',hook+'\nwindow.__rpBooted=true;')
    with zipfile.ZipFile(ROOT/'downloads'/'RidePlanner.apk') as apk:
        legacy=apk.read('assets/index.html')
    class Handler(http.server.SimpleHTTPRequestHandler):
        def __init__(self,*a,**kw):super().__init__(*a,directory=str(ROOT),**kw)
        def log_message(self,*a): pass
        def do_GET(self):
            if self.path.startswith('/test.html'):
                b=document.encode();self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
            elif self.path.startswith('/legacy.html'):
                self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(legacy)));self.end_headers();self.wfile.write(legacy)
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
                if 'config.json' in url:return route.fulfill(headers={'access-control-allow-origin':'*'},json=json.loads((ROOT/'config.json').read_text()))
                if 'community.json' in url:return route.fulfill(headers={'access-control-allow-origin':'*'},json=[])
                if 'reviews.json' in url:return route.fulfill(headers={'access-control-allow-origin':'*'},json={})
                if 'api.open-meteo.com/v1/forecast?' in url:
                    q=parse_qs(urlparse(url).query)
                    assert q['timezone']==['GMT'] and q['timeformat']==['unixtime']
                    n=len(q['latitude'][0].split(','))
                    assert 3<=n<=24
                    day=int(time.time()//86400)*86400
                    forecast=[]
                    for i in range(n):
                        wet=i==n//2
                        forecast.append({'hourly':{'time':[day+j*3600 for j in range(168)],'temperature_2m':[26]*168,'precipitation_probability':[80 if wet else 5]*168,'wind_speed_10m':[10]*168,'wind_direction_10m':[0]*168,'wind_gusts_10m':[18]*168,'visibility':[10000]*168,'weather_code':[61 if wet else 0]*168},'daily':{'time':[day+j*86400 for j in range(7)],'sunset':[day+j*86400+18*3600 for j in range(7)]}})
                    return route.fulfill(headers={'access-control-allow-origin':'*'},json=forecast)
                return route.abort()
            page.route('**/*',intercept)
            page.add_init_script("""navigator.geolocation.watchPosition=()=>1;navigator.geolocation.clearWatch=()=>{};localStorage.setItem('rp.s', JSON.stringify({bike:{mk:'Raptee',md:'T30',t:'ev',kwh:5.4,kg:177,modes:[['Comfort',150,65],['Power',100,100],['Sprint',78,135]],con:[['ccs2',6.5],['socket',3.2]]},mode:'Comfort',voice:false,theme:'light',crash:true}));localStorage.setItem('rp.trip',JSON.stringify({stops:[{name:'',lat:null,lng:null},{name:'',lat:null,lng:null}]}))""")
            page.goto(f'http://127.0.0.1:{server.server_port}/test.html')
            page.wait_for_function('window.__rpBooted===true')
            assert page.title()=='Ride Planner'
            assert page.evaluate('window.__test.getCloud()') is False
            assert page.evaluate('window.__test.getCrash()') is False
            page.locator('[data-act=sheetclose]').click()
            expect(page.locator('#sheetOpen')).to_be_visible()
            assert page.evaluate("()=>__test.panel()==='closed'&&document.querySelector('#sheet').inert&&getComputedStyle(document.documentElement).getPropertyValue('--vis').trim()==='0px'")
            page.locator('#sheetOpen').click()
            assert page.evaluate("()=>!document.querySelector('#sheet').inert&&__test.panel()==='half'")
            assert page.evaluate("()=>__test.trafficTest()")['before']=='me-halo'
            expect(page.locator('#trafficState')).to_have_text('No live traffic · free key required')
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
            short['settings']['cruise']=49
            page.evaluate("d=>__test.setup(d)",short)
            page.evaluate("async()=>await __test.loadWeather()")
            report=page.evaluate("()=>__test.routeWeatherReport()")
            assert report['available']==3 and report['risks'][0]['km']==4,report
            expect(page.locator('#wxSummaryText')).to_contain_text('Rain forecast')
            assert page.locator('#wxDetail').get_attribute('open') is None
            assert 'Rain forecast' in page.evaluate("()=>__test.localAnswer('Weather on my route?')")
            page.evaluate("()=>__test.startRide()")
            page.evaluate("()=>__test.onFix({timestamp:Date.now(),coords:{latitude:12,longitude:80,accuracy:5,speed:10,heading:0}})")
            expect(page.locator('#nav .navWx')).to_contain_text('Rain forecast')
            page.evaluate("()=>__test.stopRide()")
            page.evaluate("()=>__test.staleWeather()")
            expect(page.locator('#wxSummaryText')).to_contain_text('out of date')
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
            page.evaluate("()=>__test.setOffset(3)")
            expect(page.locator('#dashSpeed')).to_contain_text('57')
            page.evaluate("()=>__test.onFix({timestamp:Date.now()+1000,coords:{latitude:12.00045,longitude:80,accuracy:5,speed:0,heading:0}})")
            expect(page.locator('#spd')).to_have_text('0')
            stopped=page.evaluate("()=>__test.rideState()")
            assert stopped['dist']==state['dist'] and stopped['energy']==state['energy'], stopped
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
            # Bike link: read-only Bluetooth diagnostics with a mocked bike.
            assert 'writeValue' not in source and '726170300000' not in source, 'Bike link must never write to the bike'
            page.evaluate("""()=>{const T='5261a470-7465-4e48-b56f-726170100000';window.__ble={req:null,writes:0,reads:0};
              const mk=(u,props,vals)=>{let i=0,cb=null;const c={uuid:u,properties:props,
                readValue:async()=>{__ble.reads++;if(props.denied)throw Object.assign(new Error('GATT operation not permitted.'),{name:'SecurityError'});const v=vals[Math.min(i++,vals.length-1)];return new DataView(new Uint8Array(v).buffer)},
                addEventListener:(t,f)=>{cb=f},startNotifications:async()=>{setTimeout(()=>cb&&cb({target:{value:new DataView(new Uint8Array([9,8,7]).buffer)}}),50);return c},
                writeValue:()=>{__ble.writes++},writeValueWithResponse:()=>{__ble.writes++},writeValueWithoutResponse:()=>{__ble.writes++}};return c};
              const chars=[mk('5261a470-7465-4e48-b56f-726170100001',{read:true},[[1,2,3,4],[1,2,3,5]]),mk('5261a470-7465-4e48-b56f-726170100002',{read:true},[[]]),
                mk('5261a470-7465-4e48-b56f-726170100005',{read:true,notify:true},[[0]]),mk('5261a470-7465-4e48-b56f-726170100003',{read:true,denied:true},[[0]])];
              const gatt={connected:true,connect:async()=>gatt,disconnect(){gatt.connected=false},getPrimaryService:async u=>{if(u!==T)throw new Error('no');return{getCharacteristics:async()=>chars}}};
              navigator.bluetooth={requestDevice:async o=>{__ble.req=o;return{name:'Raptee-SECRET123',id:'AA:BB',gatt,addEventListener(){}}}}}""")
            page.locator('#bleConnBtn').click()
            expect(page.locator('#bleState')).to_contain_text('Listening')
            page.wait_for_timeout(2600)
            report=page.locator('#bleOut').inner_text()
            assert '726170100001 [read]' in report and '2 non-empty' in report and '1 changes' in report and 'length 4 bytes' in report, report
            assert '0 non-empty · ' in report and 'empty' in report and 'SecurityError' in report and 'pairing' in report, report
            assert 'length 3 bytes' in report or 'length 1/3 bytes' in report, report
            assert 'SECRET123' not in report and 'AA:BB' not in report and '01 02 03 04' not in report, report
            page.locator('#bleRaw').check()
            assert '01 02 03 04' in page.locator('#bleOut').inner_text()
            req=page.evaluate("()=>__ble.req")
            assert req['optionalServices']==['5261a470-7465-4e48-b56f-726170100000'], req
            page.locator('#bleStopBtn').click()
            expect(page.locator('#bleState')).to_contain_text('Disconnected')
            assert page.evaluate("()=>__ble.writes")==0
            reads=page.evaluate("()=>__ble.reads");page.wait_for_timeout(2300)
            assert page.evaluate("()=>__ble.reads")==reads, 'Polling continued after disconnect'
            assert not errors, errors
            # Real legacy embedded HTML from the existing signed APK, with a mocked native bridge.
            native=browser.new_context(viewport={'width':390,'height':844},service_workers='block')
            np=native.new_page();target={'cfg':cfg,'html':source}
            def native_intercept(route):
                url=route.request.url
                if url.startswith('http://127.0.0.1:'):return route.continue_()
                if 'config.json' in url:
                    # Once the next build is offered, primary Pages deliberately lags behind GitHub raw.
                    if 'github.io' in url and target['cfg']['build']>cfg['build']:return route.fulfill(headers={'access-control-allow-origin':'*'},json=cfg)
                    return route.fulfill(headers={'access-control-allow-origin':'*'},json=target['cfg'])
                if 'app.html' in url:return route.fulfill(headers={'access-control-allow-origin':'*'},body=target['html'],content_type='text/html')
                if 'community.json' in url:return route.fulfill(headers={'access-control-allow-origin':'*'},json=[])
                if 'reviews.json' in url:return route.fulfill(headers={'access-control-allow-origin':'*'},json={})
                return route.abort()
            np.route('**/*',native_intercept)
            np.add_init_script("""window.T30={};navigator.geolocation.watchPosition=()=>1;navigator.geolocation.clearWatch=()=>{};navigator.geolocation.getCurrentPosition=()=>{};if(!localStorage.getItem('rp.s'))localStorage.setItem('rp.s',JSON.stringify({bike:{mk:'Raptee',md:'T30',t:'ev',kwh:5.4,kg:177,modes:[['Comfort',150,65]],con:[['ccs2',6.5]]},mode:'Comfort',voice:false,rider:83}));localStorage.setItem('rp.test-saved','preserve')""")
            np.goto(f'http://127.0.0.1:{server.server_port}/legacy.html')
            np.wait_for_function("()=>JSON.parse(localStorage.getItem('rp.ota')||'null')?.build==="+str(cfg['build']),timeout=40000)
            np.reload()
            np.wait_for_function("()=>document.querySelector('meta[name=rp-build]')?.content==='"+str(cfg['build'])+"'&&window.__rpBooted===true",timeout=40000)
            assert np.evaluate("JSON.parse(localStorage.getItem('rp.ota')).ok") is True
            assert np.evaluate("JSON.parse(localStorage.getItem('rp.s')).rider")==83
            np.wait_for_timeout(1600)
            if np.locator('#modal').is_visible():
                np.locator('#modal [data-act=close]').first.click()
            # A future build is detected via raw GitHub when Pages still serves the previous manifest.
            next_build=cfg['build']+1
            next_html=source.replace(f'<meta name="rp-build" content="{cfg["build"]}">',f'<meta name="rp-build" content="{next_build}">',1)
            target.update(cfg={**cfg,'build':next_build,'sha256':hashlib.sha256(next_html.encode()).hexdigest()},html=next_html)
            np.evaluate("document.querySelector('#rideIdle [data-act=ride]').click()")
            np.wait_for_function("document.body.classList.contains('riding')")
            np.evaluate("document.querySelector('[data-act=checkupd]').click()")
            np.wait_for_function("()=>JSON.parse(localStorage.getItem('rp.ota')||'null')?.build==="+str(next_build),timeout=40000)
            np.wait_for_timeout(9500)
            assert np.locator('meta[name=rp-build]').get_attribute('content')==str(cfg['build']), 'Updated during active ride!'
            np.evaluate("document.querySelector('[data-act=stopride]').click()")
            np.wait_for_function("()=>document.querySelector('meta[name=rp-build]')?.content==='"+str(next_build)+"'&&window.__rpBooted===true",timeout=35000)
            assert np.evaluate("JSON.parse(localStorage.getItem('rp.s')).rider")==83
            assert np.evaluate("JSON.parse(localStorage.getItem('rp.ota')).ok") is True
            native.close()
            browser.close()
    finally:server.shutdown();server.server_close()
if __name__=='__main__':browser_test();print('Browser regression tests passed.')
