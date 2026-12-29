"""Structural checks of the unsigned, optional Bluetooth-enabled wrapper."""
import sys
import zipfile
import hashlib
import zlib
import struct

version = int(sys.argv[2]) if len(sys.argv) > 2 else 6
with zipfile.ZipFile(sys.argv[1]) as z:
    html = z.read("assets/index.html")
    manifest = z.read("AndroidManifest.xml")
    primary = z.read("classes.dex")
    scanner = z.read("classes2.dex")
    for dex in [primary, scanner]:
        assert dex[:4] == b"dex\n"
        assert struct.unpack_from("<I", dex, 8)[0] == zlib.adler32(dex[12:]) & 0xFFFFFFFF
        assert dex[12:32] == hashlib.sha1(dex[32:]).digest()
    assert b"openBluetooth" in primary and b"BackupBridge" in primary
    assert b"BleDiagnosticActivity" in primary and b"BleDiagnosticActivity" in scanner
    for marker in ("android.permission.BLUETOOTH", "android.permission.BLUETOOTH_ADMIN", "com.t30.rideplanner.BleDiagnosticActivity", "com.t30.rideplanner.app", "com.t30.rideplanner.ReceiveBackupActivity", "Ride Planner+"):
        assert marker.encode("utf-16le") in manifest, marker
    for method in (b"startScan", b"stopScan", b"connectGatt", b"discoverServices", b"readCharacteristic", b"disconnect", b"close"):
        assert method in scanner, method
    for forbidden in (b"writeCharacteristic", b"createBond", b"BluetoothGattServer", b"java/net/", b"android/telephony/SmsManager"):
        assert forbidden not in scanner, forbidden
    assert f'window.NATIVE_VC={version};'.encode() in html and b'Bluetooth diagnostics' in html
    if version < 7:
        for forbidden in (b"writeDescriptor", b"setCharacteristicNotification"):
            assert forbidden not in scanner, forbidden
    if version >= 7:
        for marker in (b'rapteeReadable', b'SampleStat', b'Start 45-second sample', b'rapteeNotify', b'00002902-0000-1000-8000-00805f9b34fb', b'Listen for data', b'writeDescriptor', b'setCharacteristicNotification', b'Vehicle identifier hidden', b'Raptee notification test (not decoded telemetry)', b'not tested'):
            assert marker in scanner, marker
print("Bluetooth package, permissions, native launcher and restricted diagnostic API checks passed.")
