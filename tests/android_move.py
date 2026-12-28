"""Move rides from the old app to the release APK on a running Android emulator.

Usage: android_move.py <old-app-unsigned.apk> <release.apk>   (needs adb, and ANDROID_HOME)
The old app is the version 5 shell with the current web build and made-up rides, signed with a throwaway key.
"""
import json, os, re, subprocess, sys, tempfile, time, zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from smoke import BIKE, RIDES

OLD, NEW = 'com.t30.rideplanner', 'com.t30.rideplanner.app'
TOOLS = Path(os.environ['ANDROID_HOME']) / 'build-tools' / '35.0.0'
COUNT = 300  # The most rides the app keeps, so the largest history that has to fit through a share.

def run(*a, check=True):
    r = subprocess.run([str(x) for x in a], capture_output=True, text=True, timeout=180)
    if check and r.returncode: raise SystemExit(f'{a} failed: {r.stdout}{r.stderr}')
    return r.stdout

def adb(*a, check=True): return run('adb', *a, check=check)

def nodes():
    adb('shell', 'rm', '-f', '/sdcard/ui.xml', check=False)
    adb('shell', 'uiautomator', 'dump', '/sdcard/ui.xml', check=False)
    try: root = ET.fromstring(adb('exec-out', 'cat', '/sdcard/ui.xml', check=False))
    except ET.ParseError: return []
    found = []
    for n in root.iter('node'):
        x1, y1, x2, y2 = map(int, re.findall(r'-?\d+', n.get('bounds')))
        found.append((n.get('text') or n.get('content-desc') or '', (x1 + x2) // 2, (y1 + y2) // 2, x2 > x1 and y2 > y1))
    return found

def wait(pattern, seconds=60, tap=False, scroll=False, above=9999):
    end = time.time() + seconds; seen = []
    while time.time() < end:
        seen = nodes()
        for text, x, y, shown in seen:
            if shown and y < above and re.search(pattern, text):
                if tap and scroll and (text, x, y, shown) not in nodes(): break  # still moving
                if tap: adb('shell', 'input', 'tap', x, y)
                print('ok:', 'tapped' if tap else 'saw', repr(text[:80]), (x, y), flush=True)
                return text
        if any(re.search(r"isn't responding", s[0]) for s in seen): wait(r'^Wait$', 5, tap=True)
        if scroll: adb('shell', 'input', 'swipe', 360, 1000, 360, 500, 300)
        time.sleep(1)
    log = adb('logcat', '-d', check=False).splitlines()
    print('\n'.join(l[:300] for l in log if re.search(r'rideplanner|AndroidRuntime: (FATAL|\s+at|java)|TransactionTooLarge|Background activity', l))[-12000:])
    raise SystemExit(f'Not found: {pattern}\nOn screen: {[s[0][:80] for s in seen if s[0]]}')

def seeded_old_app(source, folder):
    rides = [dict(RIDES[0], id=1766900000000 + i, date=1766900000000 - i * 86400000, to='Kanchipuram bus stand') for i in range(COUNT)]
    seed = {'rp.s': {'bike': BIKE, 'mode': 'Comfort', 'voice': False}, 'rp.rides': rides, 'rp.places': [{'name': 'Home', 'lat': 12.9, 'lng': 80.1}]}
    script = '<script>if(!localStorage.getItem("rp.s"))for(const[k,v]of Object.entries(' + json.dumps(seed) + '''))localStorage.setItem(k,JSON.stringify(v));
      const wait=setInterval(()=>{if(!window.__rpBooted)return;clearInterval(wait);setTimeout(()=>{document.querySelector('[data-act=backupmenu]').click();document.querySelector('#modal [data-act=backup]').click()},3000)},500)</script>'''
    raw, aligned, signed, key = (folder / n for n in ('raw.apk', 'aligned.apk', 'old.apk', 'test.p12'))
    with zipfile.ZipFile(source) as i, zipfile.ZipFile(raw, 'w') as o:
        for n in i.infolist():
            data = i.read(n)
            if n.filename == 'assets/index.html': data = data.replace(b'<head>', b'<head>' + script.encode(), 1)
            o.writestr(n.filename, data, compress_type=n.compress_type)
    run(TOOLS / 'zipalign', '-f', '4', raw, aligned)
    run('keytool', '-genkeypair', '-keystore', key, '-storetype', 'PKCS12', '-alias', 'test', '-keyalg', 'RSA', '-keysize', '2048', '-dname', 'CN=test', '-storepass', 'android')
    run(TOOLS / 'apksigner', 'sign', '--ks', key, '--ks-pass', 'pass:android', '--out', signed, aligned)
    return signed

def main():
    old = seeded_old_app(sys.argv[1], Path(tempfile.mkdtemp()))
    for app in (OLD, NEW): adb('uninstall', app, check=False)
    adb('install', '-g', old); adb('install', '-g', sys.argv[2])
    packages = adb('shell', 'pm', 'list', 'packages')
    assert f'package:{OLD}\n' in packages and f'package:{NEW}\n' in packages, 'Both apps must be installed together'
    # Offline, so the live web update cannot replace the build under test halfway through.
    adb('shell', 'svc', 'wifi', 'disable'); adb('shell', 'svc', 'data', 'disable')
    adb('logcat', '-c')

    print('1. Old app shares its rides; the new app offers to restore them')
    adb('shell', 'am', 'start', '-n', f'{OLD}/{OLD}.MainActivity')
    wait('^Sharing text$|^Share$|^Copy$', 90)
    wait(r'^Ride Planner\+$', tap=True, scroll=True)  # below the suggested apps
    wait('Restore this backup'); wait(f'^{COUNT} new rides will be added'); wait('^Restore$', tap=True)
    wait('^Ride history$'); wait(f'^{COUNT}$')

    print('2. Rides survive a restart, and the old app still has its data')
    adb('shell', 'am', 'force-stop', NEW)
    launch = ('shell', 'am', 'start', '-a', 'android.intent.action.MAIN', '-c', 'android.intent.category.LAUNCHER', '-n', f'{NEW}/{OLD}.MainActivity')
    adb(*launch); wait('^Trips$', tap=True); wait(f'^{COUNT}$')
    assert f'package:{OLD}\n' in adb('shell', 'pm', 'list', 'packages')

    print('3. Bluetooth screen opens and scanning does not crash')
    wait('^Settings$', tap=True); wait('^Bluetooth diagnostics$', tap=True, scroll=True, above=1000)  # clear of the tab bar
    wait('^Connected vehicle$'); wait('^Scan nearby devices$', tap=True)
    wait('Scanning|Scan complete|No BLE devices|does not support BLE|Turn on Bluetooth|unavailable|could not start', 30)
    adb('shell', 'input', 'keyevent', 'BACK')

    print('4. Save a backup file, wipe the app, restore from the file')
    wait('^Backup and restore$', 90, tap=True, scroll=True, above=1000); wait('^Save backup file$', tap=True)
    wait('(?i)^save$', tap=True)
    saved = None
    for _ in range(20):  # Android creates an empty file first, then the app fills it
        path = adb('shell', 'find', '/sdcard/', '-name', 'ride-planner-backup-*.json', check=False).strip()
        try: saved = json.loads(adb('exec-out', 'cat', path)) if path else None
        except json.JSONDecodeError: pass
        if saved: break
        time.sleep(1)
    assert saved and len(saved['rides']) == COUNT, 'Backup file is missing or incomplete'
    print('ok: saved', path)
    adb('shell', 'pm', 'clear', NEW); [adb('shell', 'pm', 'grant', NEW, f'android.permission.ACCESS_{p}_LOCATION') for p in ('FINE', 'COARSE')]
    adb(*launch); wait('^Restore a backup instead$', tap=True); wait('^Restore from a file$', tap=True)
    wait(r'^ride-planner-backup-.*json', tap=True)
    wait(f'^{COUNT} new rides will be added'); wait('^Restore$', tap=True); wait('^Ride history$'); wait(f'^{COUNT}$')

    log = adb('logcat', '-d')
    crashes = [l for l in log.splitlines() if 'FATAL EXCEPTION' in l or ('AndroidRuntime' in l and OLD in l)]
    assert not crashes, crashes
    print('Android move test passed.')

if __name__ == '__main__': main()
