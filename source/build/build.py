"""Ride Planner APK v3: same package and key as before, adaptive icon, new web app."""
import os, subprocess, zipfile, io, struct, sys
sys.path.insert(0, '/home/claude/rp')
import app_dex
from resgen import Elem, axml, arsc_multi, config

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
PKG, VC, VN = 'com.t30.rideplanner', 5, '5.0'
ICONS = '/home/claude/rp/icons'
A = 'android'

def manifest():
    perms = ['INTERNET', 'ACCESS_NETWORK_STATE', 'ACCESS_FINE_LOCATION', 'ACCESS_COARSE_LOCATION', 'VIBRATE', 'REQUEST_INSTALL_PACKAGES']
    act = Elem('activity', [(A, 'name', 'str', PKG + '.MainActivity'), (A, 'exported', 'bool', True), (A, 'configChanges', 'hex', 0x0FA0), (A, 'windowSoftInputMode', 'hex', 0x10)],
               [Elem('intent-filter', [], [Elem('action', [(A, 'name', 'str', 'android.intent.action.MAIN')]), Elem('category', [(A, 'name', 'str', 'android.intent.category.LAUNCHER')])])])
    app = Elem('application', [(A, 'label', 'str', 'Ride Planner'), (A, 'icon', 'ref', 0x7f010000), (A, 'theme', 'ref', 0x01030009), (A, 'hardwareAccelerated', 'bool', True)], [act])
    return axml(Elem('manifest', [(A, 'versionCode', 'int', VC), (A, 'versionName', 'str', VN), (None, 'package', 'str', PKG)],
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
    keys = ['icon', 'ic_bg', 'ic_fg', 'ic_mono']
    X = 'res/drawable-xxxhdpi-v4/'
    res = arsc_multi(PKG, keys, [(config(640, 4), {'icon': X + 'icon.png', 'ic_bg': X + 'ic_bg.png', 'ic_fg': X + 'ic_fg.png', 'ic_mono': X + 'ic_mono.png'}),
                                 (config(0xFFFE, 26), {'icon': 'res/drawable-anydpi-v26/icon.xml'})], [0x0500, 0x0100, 0x0100, 0x0100])
    D = (2026, 12, 19, 0, 0, 0)
    unsigned = os.path.join(OUT, 'unsigned.apk')
    with zipfile.ZipFile(unsigned, 'w') as z:
        w = lambda n, b, c: z.writestr(zipfile.ZipInfo(n, D), b, c)
        w('AndroidManifest.xml', manifest(), zipfile.ZIP_DEFLATED)
        w('classes.dex', app_dex.build(), zipfile.ZIP_DEFLATED)
        w('resources.arsc', res, zipfile.ZIP_STORED)
        w('res/drawable-anydpi-v26/icon.xml', adaptive(), zipfile.ZIP_DEFLATED)
        for k, f in [('icon', 'ic_legacy'), ('ic_bg', 'ic_bg'), ('ic_fg', 'ic_fg'), ('ic_mono', 'ic_mono')]:
            w(X + k + '.png', open(f'{ICONS}/{f}.png', 'rb').read(), zipfile.ZIP_STORED)
        w('assets/index.html', open('/home/claude/rp/www/index.html', 'rb').read(), zipfile.ZIP_DEFLATED)
    final = os.path.join(OUT, 'RidePlanner.apk')
    subprocess.run(['jarsigner', '-keystore', os.path.join(HERE, 'release.keystore'), '-storepass', 't30rider', '-keypass', 't30rider', '-digestalg', 'SHA-256',
                    '-sigalg', 'SHA256withRSA', '-signedjar', final, unsigned, 't30'], check=True, capture_output=True)
    os.remove(unsigned); align(final); print('built', final, os.path.getsize(final))

main()
