"""Fail if the published APK's native parts differ from this source.

Skipped: compiled Java (checked by ble_package.py), the signature, and the bundled web page, which updates itself.
"""
import sys, zipfile
built, released = (zipfile.ZipFile(p) for p in sys.argv[1:3])
names = {n for n in built.namelist() if n not in ('classes2.dex', 'assets/index.html')}
stale = [n for n in names if n not in released.namelist() or built.read(n) != released.read(n)]
extra = [n for n in released.namelist() if n not in built.namelist() and not n.startswith('META-INF/') and n != 'stamp-cert-sha256']
assert not stale and not extra, f'Release APK is out of date: {stale + extra}. Rebuild and sign it again.'
print('Release APK matches this source.')
