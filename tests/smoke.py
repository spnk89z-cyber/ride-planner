"""Deterministic browser regression tests (all third-party requests mocked)."""
import contextlib, hashlib, http.server, json, threading, time, zipfile
from urllib.parse import urlparse, parse_qs
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
BIKE={'mk':'Raptee','md':'T30','t':'ev','kwh':5.4,'kg':177,'modes':[['Comfort',150,65]],'con':[['ccs2',6.5]]}
RIDES=[{'id':1766900000000+i,'date':1766900000000+i*86400000,'bike':'Raptee T30','from':'Home <b>','to':'Chennai','km':12.5+i,'min':30,'moving':28,'max':80,'ev':True,'avg':27,'energy':.6,'estimated':True} for i in range(3)]

def backup_test(browser,intercept,port):
    """Old app export -> new app restore, with both native bridges mocked."""
    def app(init):
        ctx=browser.new_context(viewport={'width':390,'height':844},service_workers='block');p=ctx.new_page();p.route('**/*',intercept)
        errs=[];p.on('pageerror',lambda e:errs.append(str(e)))
        p.add_init_script("navigator.geolocation.watchPosition=()=>1;navigator.geolocation.clearWatch=()=>{};navigator.geolocation.getCurrentPosition=()=>{};"+init)
        p.goto(f'http://127.0.0.1:{port}/test.html');p.wait_for_function('window.__rpBooted===true');return ctx,p,errs
    seed={'rp.s':{'bike':BIKE,'mode':'Comfort','voice':False,'rider':83,'dashOffset':3,'geminiKey':'secret-key','sos':'+911234567890'},'rp.rides':RIDES,
          'rp.saved':[{'name':'Home → Chennai','km':40,'stops':[{'name':'Home','lat':12.9,'lng':80.1},{'name':'Chennai','lat':13.08,'lng':80.27}]}],
          'rp.places':[{'name':'Home','lat':12.9,'lng':80.1}],'rp.fav':{'n1':1}}
    ctx,old,errs=app("window.NATIVE_VC=5;window.__shared=[];window.T30={share(t){__shared.push(t)}};if(!localStorage.getItem('rp.s'))for(const[k,v]of Object.entries("+json.dumps(seed)+"))localStorage.setItem(k,JSON.stringify(v));")
    old.evaluate("document.querySelector('#apkUpdBtn').click()")
    expect(old.locator('#modal')).to_contain_text('You have 3 rides')
    old.get_by_role('button',name='Send my rides').click()
    sent=old.evaluate("__shared[0]");data=json.loads(sent)
    assert len(data['rides'])==3 and data['settings']['rider']==83
    assert 'secret-key' not in sent and '+911234567890' not in sent
    assert not errs,errs
    ctx.close()
    # The export already live in build 20 has version 1 and no settings.
    v1=json.dumps({'format':'ride-planner-export','version':1,'exportedAt':'2026-12-28T00:00:00Z','rides':RIDES,'savedTrips':seed['rp.saved'],'places':seed['rp.places'],'stations':[],'bike':BIKE,'learned':{}},indent=2)
    for text,rider in ((sent,83),(v1,80)):
        ctx,new,errs=app("window.NATIVE_VC=6;window.T30={openBluetooth(){}};window.T30Backup={takeIncoming(){if(sessionStorage.t)return '';sessionStorage.t=1;return "+json.dumps(text)+"},pick(){},save(t){window.__saved=t}};")
        expect(new.locator('#bkList')).to_contain_text('3 rides')
        assert new.evaluate("localStorage.getItem('rp.rides')") is None,'Restored before the rider agreed'
        with new.expect_navigation():new.get_by_role('button',name='Restore',exact=True).click()
        new.wait_for_function('window.__rpBooted===true')
        expect(new.locator('#rideList .li')).to_have_count(3)
        expect(new.locator('#rideList')).to_contain_text('Home <b>')
        assert new.evaluate("JSON.parse(localStorage.getItem('rp.s')).rider||80")==rider
        assert new.evaluate("JSON.parse(localStorage.getItem('rp.s')).bike.md")=='T30'
        # Restoring twice must not duplicate anything.
        new.evaluate("t=>{window.T30Backup.takeIncoming=()=>t;rpIncoming()}",text)
        expect(new.locator('#modal')).to_contain_text('0 new rides')
        with new.expect_navigation():new.get_by_role('button',name='Restore',exact=True).click()
        new.wait_for_function('window.__rpBooted===true')
        assert len(new.evaluate("JSON.parse(localStorage.getItem('rp.rides'))"))==3 and len(new.evaluate("JSON.parse(localStorage.getItem('rp.saved'))"))==1
        new.evaluate("document.querySelector('[data-act=backupmenu]').click()");new.get_by_role('button',name='Save backup file').click()
        assert len(json.loads(new.evaluate('__saved'))['rides'])==3
        for bad in (text[:200],'{"format":"other"}'):
            new.evaluate("t=>{window.T30Backup.takeIncoming=()=>t;rpIncoming()}",bad)
            expect(new.locator('#toast')).to_contain_text('ackup')
        assert not errs,errs
        ctx.close()

def browser_test():
    source = (ROOT / 'app.html').read_text(encoding='utf-8')
    # Test-only access to the app's lexical core without adding production globals.
    hook = """window.__test={
        loadWeather,routeWeatherReport,async loadChargers(){planTok++;await loadStations(planTok);replan();return{all:STN.length,pool:pool().length,grey:routeStations().filter(c=>!compat(c)&&unverified(c)).length,tata:STN.filter(c=>netOf(c)==='tata').length,shell:STN.filter(c=>netOf(c)==='shell').length,marks:mapStations(new Set()).length,missing:PLAN.missing,stops:PLAN.charges.map(c=>c.ch&&c.ch.name)}},hidden(){return S.netOff},poolNets(){return[...new Set(pool().map(netOf))]},weatherSamples,renderRouteWeather,staleWeather(){WX_META.lastGood=Date.now()-91*60e3;renderRouteWeather()},startRide,onFix,stopRide,renderSpeedometer,speedReading,speedEnergy,validPoint,cleanStops,cleanCommunity,cleanReviews,compat,simulate,liveBatteryAt,estBat,parseGpx,gmLink,verifyUpdate,localAnswer,localBrief,aiCall,pick,planRide,grpCode,
        setup({route,stations,bike,settings,elevation=null,loaded=true}){R=route;STN=stations||[];COMM=[];mine=[];S.bike=BIKES.find(x=>x.md===bike)||BIKES[0];Object.assign(S,settings||{});STN.forEach(c=>{c.off=c.off||0});ELE=elevation;WX=[];SIG=[];HAZ=[];stLoaded=loaded;PLAN=simulate();renderPlan();return{trust:PLAN.trust,missing:PLAN.missing,conditional:PLAN.conditional,final:PLAN.final,charges:PLAN.charges.map(c=>({km:c.km,ch:c.ch?.id||null,arrive:c.arrive,leave:c.leave}))};},
        live(x,adj=0){RIDE={along:x,adj};const result=estBat();RIDE=null;return result},
        setNote(id,state){notes[id]={s:state,t:Date.now()}},
        route(){return R},getPlan(){return PLAN},
        seedTrip(){T.stops=R.pts.slice();cacheSave()},seedLearning(){LEARN[bikeLabel()]={f:1.1,n:2};renderLearnStatus()},learned(){return learnRec()},getCloud(){return S.cloudAI},getCrash(){return S.crash},setKey(v){S.geminiKey=v;renderSettings()},setOffset(v){S.dashOffset=v;renderSpeedometer()},panel(){return SH.snap},trafficStatus,trafficTest(){const old=MA.m,ready=MA.ready,kind=MA.kind,tu=MA.tU;let before=null;MA.m={getSource:()=>null,getLayer:id=>id==="me-halo"?{}:null,addSource(){},addLayer(l,b){before=b}};MA.ready=true;MA.kind="gl";S.tkey="mock-key";trafficApply();trafficStatus("live");const label=$("trafficState").textContent;S.tkey="";MA.m=old;MA.ready=ready;MA.kind=kind;MA.tU=tu;trafficStatus("loading");return{before,label}},freeRide(){R=null;PLAN=null;S.start=80;S.limits=false;S.voice=false;S.group='';startRide()},rideState(){return {energy:RIDE.energyPct,dist:RIDE.dist,speed:RIDE.spd}},stale(){RIDE.speedAt=Date.now()-20000;renderSpeedometer()}
    };"""
    document = source.replace('window.__rpBooted=true;',hook+'\nwindow.__rpBooted=true;')
    with zipfile.ZipFile(ROOT/'downloads'/'RidePlanner-v5.apk') as apk:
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
                if '/ride-planner/stations/' in url:return route.fulfill(headers={'access-control-allow-origin':'*'},body=(ROOT/'stations'/urlparse(url).path.rsplit('/',1)[1]).read_text(encoding='utf-8'),content_type='application/json')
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
            expect(page.locator('#trafficState')).to_have_text('Live traffic is not available yet')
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
            page.evaluate("()=>__test.staleWeather()")
            expect(page.locator('#wxSummaryText')).to_contain_text('out of date')
            # Ending navigation removes the route from the screen, the map and the saved copies.
            page.evaluate("()=>__test.seedTrip()")
            page.evaluate("()=>__test.stopRide()")
            assert page.evaluate("()=>__test.route()===null&&__test.getPlan()===null&&JSON.parse(localStorage.getItem('rp.cache'))===null&&JSON.parse(localStorage.getItem('rp.trip')).stops.every(x=>x.lat===null)")
            expect(page.locator('#result')).to_be_hidden()
            assert page.locator('#lastRoute').text_content()=='Open last route: Start → End'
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
            page.locator('[data-tab=settings]').click();expect(page.locator('#setForm')).to_be_visible();assert page.locator('#set_cloudAI,#set_geminiKey,#set_tkey,#set_localAIUrl,#set_proxyToken').count()==0;expect(page.locator('#set_b_kwh')).to_be_hidden()
            page.locator('#setAdv > summary').click();expect(page.locator('#set_b_kwh')).to_have_value('5.4')
            page.evaluate("()=>__test.setKey('mock')");expect(page.locator('#set_geminiKey')).to_have_attribute('type','password');page.evaluate("()=>__test.setKey('')")
            page.get_by_role('button',name='Bluetooth diagnostics').click()
            expect(page.locator('#modal')).to_contain_text('Requires a Bluetooth-enabled signed Android APK')
            page.locator('#modal [data-act=close]').first.click()
            page.evaluate("()=>__test.seedLearning()")
            expect(page.locator('#learnStatus')).to_contain_text('Calibrated')
            page.get_by_role('button',name='Reset range learning').click()
            assert page.evaluate("()=>__test.learned()") is None
            expect(page.locator('#learnStatus')).to_contain_text('dashboard')
            # Browser Bluetooth diagnostics (website fallback when there is no native scanner), mocked bike.
            assert 'writeValue' not in source and '726170300000' not in source, 'Bluetooth diagnostics must never write to the bike'
            page.evaluate("""()=>{const T='5261a470-7465-4e48-b56f-726170100000';window.__ble={req:null,writes:0,reads:0,subs:0};
              const mk=(u,props,vals)=>{let i=0,cb=null;const c={uuid:u,properties:props,
                readValue:async()=>{__ble.reads++;if(props.denied)throw Object.assign(new Error('GATT operation not permitted.'),{name:'SecurityError'});const v=vals[Math.min(i++,vals.length-1)];return new DataView(new Uint8Array(v).buffer)},
                addEventListener:(t,f)=>{cb=f},startNotifications:async()=>{__ble.subs++;setTimeout(()=>cb&&cb({target:{value:new DataView(new Uint8Array([9,8,7]).buffer)}}),50);return c},
                writeValue:()=>{__ble.writes++},writeValueWithResponse:()=>{__ble.writes++},writeValueWithoutResponse:()=>{__ble.writes++}};return c};
              const chars=()=>[mk('5261a470-7465-4e48-b56f-726170100001',{read:true},[[1,2,3,4],[1,2,3,5]]),mk('5261a470-7465-4e48-b56f-726170100002',{read:true},[[]]),
                mk('5261a470-7465-4e48-b56f-726170100005',{read:true,notify:true},[[0]]),mk('5261a470-7465-4e48-b56f-726170100003',{read:true,denied:true},[[0]])];
              const gatt={connected:true,connect:async()=>{gatt.connected=true;return gatt},disconnect(){gatt.connected=false},getPrimaryService:async u=>{if(u!==T)throw new Error('no');return{getCharacteristics:async()=>chars()}}};
              navigator.bluetooth={requestDevice:async o=>{__ble.req=o;return{name:'Raptee-SECRET123',id:'AA:BB',gatt,addEventListener(){}}}}}""")
            page.locator('[data-act=bleDiag]').click()
            expect(page.locator('#bleLive')).not_to_be_checked()
            # Default: each readable value once, no subscriptions, then disconnect.
            page.locator('#bleConnBtn').click()
            expect(page.locator('#bleState')).to_contain_text('Read once')
            assert page.evaluate("()=>__ble.subs")==0 and page.evaluate("()=>__ble.reads")==4
            assert 'single read' in page.locator('#bleOut').inner_text()
            # Live listening: subscriptions plus repeated reads.
            page.locator('#bleLive').check()
            page.locator('#bleConnBtn').click()
            expect(page.locator('#bleState')).to_contain_text('Live listening')
            page.wait_for_timeout(2600)
            report=page.locator('#bleOut').inner_text()
            assert page.evaluate("()=>__ble.subs")==1, report
            assert '726170100001 [read]' in report and '2 non-empty' in report and '1 changes' in report and 'length 4 bytes' in report, report
            assert '0 non-empty · ' in report and 'SecurityError' in report and 'pairing' in report and 'live listening' in report, report
            assert 'length 1/3 bytes' in report, report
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
            # Closing the screen while live listening disconnects.
            page.locator('#bleConnBtn').click();expect(page.locator('#bleState')).to_contain_text('Live listening')
            page.locator('#modal [data-act=close]').first.click()
            reads=page.evaluate("()=>__ble.reads");page.wait_for_timeout(2300)
            assert page.evaluate("()=>__ble.reads")==reads, 'Kept listening after the screen closed'
            # Charging networks load from the open dataset while the map data server is down.
            page.locator('[data-tab=plan]').click()
            blr=[[12.97,77.59],[12.74,77.83],[12.53,78.21],[12.68,78.62],[12.92,79.13],[12.93,79.33],[12.83,79.70],[12.97,79.94],[13.08,80.27]]
            cum=[0]
            for a,b in zip(blr,blr[1:]):cum.append(cum[-1]+111.0*((b[0]-a[0])**2+((b[1]-a[1])*0.975)**2)**.5)
            page.evaluate("d=>__test.setup(d)",dict(route=dict(D=cum[-1],dur=400,coords=blr,cum=cum,legs=[dict(km=cum[-1],min=400)],steps=[],pts=[dict(name='Bengaluru',lat=blr[0][0],lng=blr[0][1]),dict(name='Chennai',lat=blr[-1][0],lng=blr[-1][1])],offline=False,summary='Fixture'),stations=[],loaded=False,settings=dict(start=100,reserve=15,target=80,range=128,cruise=49,mode='Comfort',rest=0,unknown=False,learn=False,load='solo',netOff=[])))
            found=page.evaluate("()=>__test.loadChargers()");print('Charging networks',found)
            assert found['tata']>10 and found['shell']>0 and found['pool']>100 and found['grey']>50 and found['marks']<=300,found
            assert found['missing']==0 and found['stops'] and all(found['stops']),found
            page.evaluate("()=>document.querySelector('#chList').closest('details').open=true")
            page.locator('#chList [data-act=nets]').click()
            page.locator('#netBox [data-act=netall]').nth(1).click()
            page.locator('[data-net=tata]').check()
            assert page.evaluate("()=>__test.poolNets()")==['tata']
            page.locator('#netBox [data-act=netall]').first.click()
            assert page.evaluate("()=>__test.hidden()")==[]
            page.locator('#modal [data-act=close]').first.click()
            assert not errors, errors
            # Test the native launcher in a separate fixture where the bridge is
            # present before the web bundle boots, just like in the APK.
            dp=context.new_page()
            dp.route('**/*',intercept)
            dp.add_init_script("""window.__bleOpened=0;window.T30={openBluetooth(){window.__bleOpened++}};navigator.geolocation.watchPosition=()=>1;navigator.geolocation.clearWatch=()=>{};navigator.geolocation.getCurrentPosition=()=>{}""")
            dp.goto(f'http://127.0.0.1:{server.server_port}/test.html')
            dp.wait_for_function('window.__rpBooted===true')
            dp.locator('[data-tab=settings]').click()
            dp.get_by_role('button',name='Bluetooth diagnostics').click()
            assert dp.evaluate("window.__bleOpened")==1, 'Native diagnostic launcher did not run'
            dp.evaluate("()=>__test.freeRide()")
            dp.evaluate("document.querySelector('[data-act=bleDiag]').click()")
            assert dp.evaluate("window.__bleOpened")==1, 'Bluetooth diagnostic launched during ride'
            expect(dp.locator('#toast')).to_contain_text('Stop the ride')
            dp.close()
            backup_test(browser,intercept,server.server_port)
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
