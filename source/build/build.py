"""Build an unsigned legacy Android wrapper reproducibly, with no signing credentials."""
import argparse, os, zipfile, struct
from pathlib import Path
import app_dex
from resgen import Elem, axml, arsc_multi, config

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
PKG, VC, VN = 'com.t30.rideplanner', 5, '5.0'
# Android only updates an app signed with its original key, and that key is lost. The new app
# has its own ID and label, so it installs beside the old one and rides can be moved first.
NEW_APP_ID, NEW_LABEL = 'com.t30.rideplanner.app', 'Ride Planner+'
ROOT = Path(HERE).parents[1]
ICON_ARCHIVE = ROOT / 'downloads' / 'RidePlanner-v5.apk'
A = 'android'

def manifest(with_ble=False):
    perms = ['INTERNET', 'ACCESS_NETWORK_STATE', 'ACCESS_FINE_LOCATION', 'ACCESS_COARSE_LOCATION', 'VIBRATE', 'REQUEST_INSTALL_PACKAGES']
    act = Elem('activity', [(A, 'name', 'str', PKG + '.MainActivity'), (A, 'exported', 'bool', True), (A, 'configChanges', 'hex', 0x0FA0), (A, 'windowSoftInputMode', 'hex', 0x10)],
               [Elem('intent-filter', [], [Elem('action', [(A, 'name', 'str', 'android.intent.action.MAIN')]), Elem('category', [(A, 'name', 'str', 'android.intent.category.LAUNCHER')])])])
    activities = [act]
    if with_ble:
        # The preserved target SDK 29 wrapper uses legacy foreground scan permissions.
        perms += ['BLUETOOTH', 'BLUETOOTH_ADMIN']
        activities.append(Elem('activity', [(A, 'name', 'str', PKG + '.BleDiagnosticActivity'), (A, 'exported', 'bool', False)]))
        activities.append(Elem('activity', [(A, 'name', 'str', PKG + '.BackupFileActivity'), (A, 'exported', 'bool', False), (A, 'theme', 'ref', 0x01030010)]))  # Theme.Translucent.NoTitleBar
        activities.append(Elem('activity', [(A, 'name', 'str', PKG + '.ReceiveBackupActivity'), (A, 'exported', 'bool', True), (A, 'excludeFromRecents', 'bool', True), (A, 'theme', 'ref', 0x01030055)],  # Theme.NoDisplay
            [Elem('intent-filter', [], [Elem('action', [(A, 'name', 'str', 'android.intent.action.SEND')]), Elem('category', [(A, 'name', 'str', 'android.intent.category.DEFAULT')]),
                Elem('data', [(A, 'mimeType', 'str', 'text/plain')]), Elem('data', [(A, 'mimeType', 'str', 'application/json')])])]))
    app = Elem('application', [(A, 'label', 'str', NEW_LABEL if with_ble else 'Ride Planner'), (A, 'icon', 'ref', 0x7f010000), (A, 'theme', 'ref', 0x01030009), (A, 'hardwareAccelerated', 'bool', True)], activities)
    return axml(Elem('manifest', [(A, 'versionCode', 'int', VC), (A, 'versionName', 'str', VN), (None, 'package', 'str', NEW_APP_ID if with_ble else PKG)],
        [Elem('uses-sdk', [(A, 'minSdkVersion', 'int', 24), (A, 'targetSdkVersion', 'int', 29)])] + [Elem('uses-permission', [(A, 'name', 'str', 'android.permission.' + p)]) for p in perms] + [app]))

def adaptive():
    return axml(Elem('adaptive-icon', [], [Elem('background', [(A, 'drawable', 'ref', 0x7f010001)]), Elem('foreground', [(A, 'drawable', 'ref', 0x7f010002)]), Elem('monochrome', [(A, 'drawable', 'ref', 0x7f010003)])]))

def align(path):
    src = zipfile.ZipFile(path); items = [(i, src.read(i.filename)) for i in src.infolist()]; src.close()
    tmp = path + '.tmp'
    with zipfile.ZipFile(tmp, 'w') as z:
        for info, data in items:
            ni = zipfile.ZipInfo(info.filename, info.date_time); ni.compress_type = info.compress_type; ni.external_attr = 0
            if info.compress_type == zipfile.ZIP_STORED:
                off = z.fp.tell() + 30 + len(info.filename.encode()); p = (-off) % 4
                if p:
                    p += 4 if p < 4 else 0
                    ni.extra = struct.pack('<HH', 0xD935, p - 4) + b'\0' * (p - 4)
            z.writestr(ni, data)
    os.replace(tmp, path)

def main():
    global VC, VN
    parser = argparse.ArgumentParser()
    parser.add_argument('--version-code', type=int, default=5)
    parser.add_argument('--version-name', default='5.0')
    parser.add_argument('--output', type=Path, default=Path(OUT) / 'RidePlanner-unsigned.apk')
    parser.add_argument('--ble-dex', type=Path, help='Compiled diagnostic classes.dex (packaged as classes2.dex)')
    args=parser.parse_args()
    ble_dex = None
    if args.ble_dex:
        if args.version_code < 6: parser.error('Bluetooth candidate requires native version code 6 or later')
        ble_dex = args.ble_dex.read_bytes()
        if len(ble_dex) < 112 or not ble_dex.startswith(b'dex\n') or b'BleDiagnosticActivity' not in ble_dex:
            parser.error('BLE DEX is not a compiled diagnostic payload')
    if args.version_code < 1: parser.error('version code must be positive')
    VC, VN = args.version_code, args.version_name
    args.output.parent.mkdir(parents=True, exist_ok=True)
    keys = ['icon', 'ic_bg', 'ic_fg', 'ic_mono']
    X = 'res/drawable-xxxhdpi-v4/'
    app_id = NEW_APP_ID if ble_dex is not None else PKG
    res = arsc_multi(app_id, keys, [(config(640, 4), {'icon': X + 'icon.png', 'ic_bg': X + 'ic_bg.png', 'ic_fg': X + 'ic_fg.png', 'ic_mono': X + 'ic_mono.png'}),
                                 (config(0xFFFE, 26), {'icon': 'res/drawable-anydpi-v26/icon.xml'})], [0x0500, 0x0100, 0x0100, 0x0100])
    D = (2026, 12, 19, 0, 0, 0)
    unsigned = str(args.output)
    with zipfile.ZipFile(unsigned, 'w') as z:
        w = lambda n, b, c: z.writestr(zipfile.ZipInfo(n, D), b, c)
        w('AndroidManifest.xml', manifest(ble_dex is not None), zipfile.ZIP_DEFLATED)
        w('classes.dex', app_dex.build(ble_dex is not None, app_id), zipfile.ZIP_DEFLATED)
        if ble_dex is not None:
            w('classes2.dex', ble_dex, zipfile.ZIP_DEFLATED)
        w('resources.arsc', res, zipfile.ZIP_STORED)
        w('res/drawable-anydpi-v26/icon.xml', adaptive(), zipfile.ZIP_DEFLATED)
        # Reuse the existing project-owned APK's icon assets, not an external build path.
        with zipfile.ZipFile(ICON_ARCHIVE) as previous:
            for k in ('icon', 'ic_bg', 'ic_fg', 'ic_mono'):
                name=X+k+'.png'
                w(name, previous.read(name), zipfile.ZIP_STORED)
        html=(ROOT/'index.html').read_text(encoding='utf-8').replace("window.NATIVE_VC=window.NATIVE_VC||null;", f"window.NATIVE_VC={VC};", 1)
        w('assets/index.html', html.encode('utf-8'), zipfile.ZIP_DEFLATED)
    align(unsigned)
    print('Unsigned APK:', unsigned, os.path.getsize(unsigned), 'bytes')
    print('Do not distribute before signing with the release key and testing on Android.')

if __name__ == '__main__':
    main()
