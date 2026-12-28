"""Binary AndroidManifest.xml (AXML) and resources.arsc writers."""
import struct

ANDROID_NS = 'http://schemas.android.com/apk/res/android'
ATTR_IDS = {
    'theme': 0x01010000, 'label': 0x01010001, 'icon': 0x01010002, 'name': 0x01010003,
    'exported': 0x01010010, 'screenOrientation': 0x0101001e, 'configChanges': 0x0101001f,
    'minSdkVersion': 0x0101020c, 'versionCode': 0x0101021b, 'versionName': 0x0101021c,
    'windowSoftInputMode': 0x0101022b, 'targetSdkVersion': 0x01010270, 'hardwareAccelerated': 0x010102d3,
    'usesCleartextTraffic': 0x010104ec, 'drawable': 0x01010199, 'mimeType': 0x01010026,
    'excludeFromRecents': 0x01010017,
}
T_REF, T_STR, T_DEC, T_HEX, T_BOOL = 0x01, 0x03, 0x10, 0x11, 0x12


def string_pool(strings):
    """UTF-16 string pool chunk."""
    offs, data = [], bytearray()
    for s in strings:
        offs.append(len(data))
        u = s.encode('utf-16-le')
        data += struct.pack('<H', len(s)) + u + b'\0\0'
    while len(data) % 4:
        data += b'\0'
    hdr_size = 28
    strings_start = hdr_size + 4 * len(strings)
    size = strings_start + len(data)
    out = struct.pack('<HHIIIIII', 0x0001, hdr_size, size, len(strings), 0, 0, strings_start, 0)
    out += b''.join(struct.pack('<I', o) for o in offs) + bytes(data)
    assert len(out) == size
    return out


class Elem:
    def __init__(self, tag, attrs=None, children=None):
        self.tag, self.attrs, self.children = tag, attrs or [], children or []


def axml(root, package_attr_names=('package', 'platformBuildVersionCode')):
    # collect attribute names that have resource ids first (in id order is not required, but pool order must match res map)
    res_names, other = [], []

    def walk(e):
        for ns, name, kind, val in e.attrs:
            if ns == 'android':
                if name not in res_names:
                    res_names.append(name)
            else:
                if name not in other:
                    other.append(name)
        for c in e.children:
            walk(c)
    walk(root)
    strings = list(res_names)

    def S(x):
        if x not in strings:
            strings.append(x)
        return strings.index(x)
    for n in other:
        S(n)
    S('android'); S(ANDROID_NS)

    def walk2(e):
        S(e.tag)
        for ns, name, kind, val in e.attrs:
            if kind == 'str':
                S(val)
        for c in e.children:
            walk2(c)
    walk2(root)

    body = bytearray()
    body += struct.pack('<HHIIIII', 0x0100, 16, 24, 1, 0xFFFFFFFF, S('android'), S(ANDROID_NS))

    def emit(e):
        attrs = []
        for ns, name, kind, val in e.attrs:
            nsi = S(ANDROID_NS) if ns == 'android' else 0xFFFFFFFF
            ni = S(name)
            if kind == 'str':
                raw, typ, data = S(val), T_STR, S(val)
            elif kind == 'int':
                raw, typ, data = 0xFFFFFFFF, T_DEC, val
            elif kind == 'hex':
                raw, typ, data = 0xFFFFFFFF, T_HEX, val
            elif kind == 'bool':
                raw, typ, data = 0xFFFFFFFF, T_BOOL, 0xFFFFFFFF if val else 0
            elif kind == 'ref':
                raw, typ, data = 0xFFFFFFFF, T_REF, val
            key = ATTR_IDS.get(name, 0xFFFFFFFF) if ns == 'android' else 0xFFFFFFFF
            attrs.append((key, struct.pack('<IIIHBBI', nsi, ni, raw, 8, 0, typ, data & 0xFFFFFFFF)))
        attrs.sort(key=lambda a: a[0])
        ab = b''.join(a[1] for a in attrs)
        size = 16 + 20 + len(ab)
        body.extend(struct.pack('<HHIII', 0x0102, 16, size, 1, 0xFFFFFFFF))
        body.extend(struct.pack('<IIHHHHHH', 0xFFFFFFFF, S(e.tag), 20, 20, len(attrs), 0, 0, 0))
        body.extend(ab)
        for c in e.children:
            emit(c)
        body.extend(struct.pack('<HHIIIII', 0x0103, 16, 24, 1, 0xFFFFFFFF, 0xFFFFFFFF, S(e.tag)))
    emit(root)
    body += struct.pack('<HHIIIII', 0x0101, 16, 24, 1, 0xFFFFFFFF, S('android'), S(ANDROID_NS))

    pool = string_pool(strings)
    resmap = struct.pack('<HHI', 0x0180, 8, 8 + 4 * len(res_names)) + b''.join(struct.pack('<I', ATTR_IDS[n]) for n in res_names)
    total = 8 + len(pool) + len(resmap) + len(body)
    return struct.pack('<HHI', 0x0003, 8, total) + pool + resmap + bytes(body)


def arsc(package_name, files):
    """Resource table with one drawable type. files: list of (key, path). Returns bytes; ids are 0x7f01000N."""
    gpool = string_pool([p for _, p in files])
    type_pool = string_pool(['drawable'])
    key_pool = string_pool([k for k, _ in files])
    n = len(files)
    spec = struct.pack('<HHIBBHI', 0x0202, 16, 16 + 4 * n, 1, 0, 0, n) + b'\0' * (4 * n)
    config = struct.pack('<I', 64) + b'\0' * 60
    hdr = 20 + len(config)
    entries = b''
    offs = []
    for i in range(n):
        offs.append(len(entries))
        entries += struct.pack('<HHI', 8, 0, i) + struct.pack('<HBBI', 8, 0, T_STR, i)
    entries_start = hdr + 4 * n
    ttype = struct.pack('<HHIBBHII', 0x0201, hdr, entries_start + len(entries), 1, 0, 0, n, entries_start) + config
    ttype += b''.join(struct.pack('<I', o) for o in offs) + entries
    name = package_name.encode('utf-16-le')
    name = name + b'\0' * (256 - len(name))
    pkg_hdr = 288
    pkg_body = type_pool + key_pool + spec + ttype
    pkg = struct.pack('<HHII', 0x0200, pkg_hdr, pkg_hdr + len(pkg_body), 0x7f) + name
    pkg += struct.pack('<IIIII', pkg_hdr, 1, pkg_hdr + len(type_pool), n, 0)
    assert len(pkg) == pkg_hdr
    pkg += pkg_body
    table = struct.pack('<HHII', 0x0002, 12, 12 + len(gpool) + len(pkg), 1) + gpool + pkg
    return table


def config(density=0, sdk=0):
    b = bytearray(64)
    struct.pack_into('<I', b, 0, 64)
    struct.pack_into('<H', b, 14, density)
    struct.pack_into('<H', b, 24, sdk)
    return bytes(b)


def arsc_multi(package_name, keys, configs, spec_flags):
    """keys: list of entry names (drawable type). configs: list of (config_bytes, {key: path}).
    spec_flags: list of uint32 per key."""
    paths = []
    for _, m in configs:
        for k in keys:
            if k in m and m[k] not in paths:
                paths.append(m[k])
    gpool = string_pool(paths)
    type_pool = string_pool(['drawable'])
    key_pool = string_pool(keys)
    n = len(keys)
    spec = struct.pack('<HHIBBHI', 0x0202, 16, 16 + 4 * n, 1, 0, 0, n) + b''.join(struct.pack('<I', f) for f in spec_flags)
    types = b''
    for cfg, m in configs:
        hdr = 20 + len(cfg)
        offs, entries = [], b''
        for i, k in enumerate(keys):
            if k in m:
                offs.append(len(entries))
                entries += struct.pack('<HHI', 8, 0, i) + struct.pack('<HBBI', 8, 0, T_STR, paths.index(m[k]))
            else:
                offs.append(0xFFFFFFFF)
        es = hdr + 4 * n
        types += struct.pack('<HHIBBHII', 0x0201, hdr, es + len(entries), 1, 0, 0, n, es) + cfg + b''.join(struct.pack('<I', o) for o in offs) + entries
    name = package_name.encode('utf-16-le'); name += b'\0' * (256 - len(name))
    body = type_pool + key_pool + spec + types
    pkg = struct.pack('<HHII', 0x0200, 288, 288 + len(body), 0x7f) + name + struct.pack('<IIIII', 288, 1, 288 + len(type_pool), n, 0) + body
    return struct.pack('<HHII', 0x0002, 12, 12 + len(gpool) + len(pkg), 1) + gpool + pkg
