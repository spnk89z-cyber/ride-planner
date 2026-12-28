"""Install a candidate over the released app on a running emulator and check that saved data survives.

Usage: android_upgrade.py <old-app-unsigned.apk> <released.apk> <candidate-unsigned.apk> <candidate version code>
Both Ride Planner+ files are signed again with one throwaway key, so the owner's key is never needed here.
Compare the real certificates separately with apksigner before handing a candidate over.
"""
import re, sys, tempfile
from pathlib import Path
from android_move import COUNT, NEW, OLD, TOOLS, adb, run, seeded_old_app, wait

def main():
    folder = Path(tempfile.mkdtemp()); version = sys.argv[4]
    old = seeded_old_app(sys.argv[1], folder)  # also creates the throwaway key
    signed = []
    for name, source in (('released.apk', sys.argv[2]), ('candidate.apk', sys.argv[3])):
        run(TOOLS / 'apksigner', 'sign', '--ks', folder / 'test.p12', '--ks-pass', 'pass:android', '--out', folder / name, source)
        signed.append(folder / name)
    for app in (OLD, NEW): adb('uninstall', app, check=False)
    adb('install', '-g', old); adb('install', '-g', signed[0])
    adb('shell', 'svc', 'wifi', 'disable'); adb('shell', 'svc', 'data', 'disable'); adb('logcat', '-c')
    info = lambda key: re.search(key + r'=(.+)', adb('shell', 'dumpsys', 'package', NEW)).group(1).strip()

    print('1. Put rides and a bike into the released app')
    adb('shell', 'am', 'start', '-n', f'{OLD}/{OLD}.MainActivity')
    wait('^Sharing text$|^Share$|^Copy$', 90); wait(r'^Ride Planner\+$', tap=True, scroll=True)
    wait('Restore this backup'); wait('^Restore$', tap=True); wait('^Ride history$'); wait(f'^{COUNT}$')
    before, first = info('versionCode'), info('firstInstallTime')

    print('2. Install the candidate over it, without uninstalling')
    adb('shell', 'am', 'force-stop', NEW)
    adb('install', '-r', signed[1])
    assert info('versionCode').split()[0] == version and info('firstInstallTime') == first, 'Not an in-place update'
    print('ok:', before, '->', info('versionCode'))

    print('3. Rides, bike and Bluetooth screen in the updated app')
    adb('shell', 'am', 'start', '-a', 'android.intent.action.MAIN', '-c', 'android.intent.category.LAUNCHER', '-n', f'{NEW}/{OLD}.MainActivity')
    wait('^Trips$', tap=True); wait(f'^{COUNT}$')
    wait('^Settings$', tap=True); wait('Raptee T30'); wait('^Bluetooth diagnostics$', tap=True, scroll=True, above=1000)
    wait('^Connected vehicle$'); wait('^Scan nearby devices$', tap=True)
    wait('Scanning|Scan complete|No BLE devices|does not support BLE|Turn on Bluetooth|unavailable|could not start', 30)
    adb('shell', 'input', 'keyevent', 'BACK')
    wait(f'Android app {version}$', scroll=True)
    crashes = [l for l in adb('logcat', '-d').splitlines() if 'FATAL EXCEPTION' in l]
    assert not crashes, crashes
    print('Android upgrade test passed.')

if __name__ == '__main__': main()
