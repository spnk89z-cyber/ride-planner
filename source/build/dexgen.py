"""Minimal DEX (v035) writer for a tiny hand-assembled Android app."""
import struct, zlib, hashlib

NO_INDEX = 0xFFFFFFFF


def uleb(n):
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            out.append(b | 0x80)
        else:
            out.append(b)
            return bytes(out)


def sleb(n):
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        if (n == 0 and not (b & 0x40)) or (n == -1 and (b & 0x40)):
            out.append(b)
            return bytes(out)
        out.append(b | 0x80)


def shorty_char(t):
    return t if t in 'VZBSCIJFD' else 'L'


class Method:
    def __init__(self, cls, name, ret, params, flags, locals_, code, annotate=False, tries=None):
        self.cls, self.name, self.ret, self.params = cls, name, ret, tuple(params)
        self.flags, self.locals, self.code, self.annotate = flags, locals_, code, annotate
        self.tries = tries  # (start_label, end_label, handler_label)
        self.is_static = False

    @property
    def ins(self):
        n = 0 if self.is_static else 1
        for p in self.params:
            n += 2 if p in 'JD' else 1
        return n

    @property
    def regs(self):
        return self.locals + self.ins

    def reg(self, r):
        # 'v0'.. locals, 'p0'.. params
        if r[0] == 'v':
            return int(r[1:])
        return self.locals + int(r[1:])


class ClassDef:
    def __init__(self, name, sup, fields, methods, annotation_type=None):
        self.name, self.sup, self.fields, self.methods = name, sup, fields, methods
        self.annotation_type = annotation_type


OPS = {
    'const/4': 0x12, 'const/16': 0x13, 'const': 0x14, 'const-string': 0x1a, 'new-instance': 0x22,
    'new-array': 0x23, 'aput-object': 0x4d, 'iget-object': 0x54, 'iput-object': 0x5b,
    'move-result': 0x0a, 'move-result-object': 0x0c, 'move-exception': 0x0d, 'return-void': 0x0e,
    'if-eqz': 0x38, 'check-cast': 0x1f, 'move-result-wide': 0x0b, 'const-wide/16': 0x16, 'goto': 0x28, 'invoke-virtual': 0x6e, 'invoke-super': 0x6f,
    'invoke-direct': 0x70, 'invoke-static': 0x71, 'invoke-interface': 0x72,
}
SIZES = {'const/4': 1, 'const/16': 2, 'const': 3, 'const-string': 2, 'new-instance': 2, 'new-array': 2,
         'aput-object': 2, 'iget-object': 2, 'iput-object': 2, 'move-result': 1, 'move-result-object': 1,
         'move-exception': 1, 'return-void': 1, 'if-eqz': 2, 'goto': 1, 'check-cast': 2, 'move-result-wide': 1, 'const-wide/16': 2}


def isize(ins):
    op = ins[0]
    if op == 'label':
        return 0
    if op.startswith('invoke'):
        return 3
    return SIZES[op]


class Dex:
    def __init__(self, classes):
        self.classes = classes

    def collect(self):
        S, T, P, F, M = set(), set(), set(), set(), set()

        def typ(t):
            T.add(t); S.add(t)

        def proto(ret, params):
            typ(ret)
            for p in params:
                typ(p)
            P.add((ret, tuple(params)))
            S.add(shorty_char(ret) + ''.join(shorty_char(p) for p in params))

        def field(f):
            cls, name, t = f
            typ(cls); typ(t); S.add(name); F.add(f)

        def meth(m):
            cls, name, ret, params = m
            typ(cls); S.add(name); proto(ret, params); M.add((cls, name, ret, tuple(params)))

        for c in self.classes:
            typ(c.name); typ(c.sup)
            if c.annotation_type:
                typ(c.annotation_type)
            for f in c.fields:
                field((c.name, f[0], f[1]))
            for m in c.methods:
                meth((m.cls, m.name, m.ret, m.params))
                for ins in m.code:
                    for a in ins[1:]:
                        if isinstance(a, tuple):
                            if a[0] == 'm':
                                meth(a[1:])
                            elif a[0] == 'f':
                                field(a[1:])
                            elif a[0] == 't':
                                typ(a[1])
                            elif a[0] == 's':
                                S.add(a[1])
        self.strings = sorted(S, key=lambda s: [ord(ch) for ch in s])
        self.sidx = {s: i for i, s in enumerate(self.strings)}
        self.types = sorted(T, key=lambda t: self.sidx[t])
        self.tidx = {t: i for i, t in enumerate(self.types)}
        self.protos = sorted(P, key=lambda p: (self.tidx[p[0]], [self.tidx[x] for x in p[1]]))
        self.pidx = {p: i for i, p in enumerate(self.protos)}
        self.fields = sorted(F, key=lambda f: (self.tidx[f[0]], self.sidx[f[1]], self.tidx[f[2]]))
        self.fidx = {f: i for i, f in enumerate(self.fields)}
        self.methods = sorted(M, key=lambda m: (self.tidx[m[0]], self.sidx[m[1]], self.pidx[(m[2], m[3])]))
        self.midx = {m: i for i, m in enumerate(self.methods)}

    def assemble(self, m):
        labels, pc = {}, 0
        for ins in m.code:
            if ins[0] == 'label':
                labels[ins[1]] = pc
            pc += isize(ins)
        units, pc = [], 0
        R = m.reg
        for ins in m.code:
            op = ins[0]
            if op == 'label':
                continue
            o = OPS[op]
            if op.startswith('invoke'):
                regs = [R(r) for r in ins[1]]
                ref = ins[2]
                idx = self.midx[(ref[1], ref[2], ref[3], tuple(ref[4]))]
                assert len(regs) <= 5 and all(r < 16 for r in regs)
                rr = regs + [0] * (5 - len(regs))
                A, G = len(regs), rr[4]
                units += [o | ((A << 4 | G) << 8), idx, rr[0] | rr[1] << 4 | rr[2] << 8 | rr[3] << 12]
            elif op == 'const/4':
                a, v = R(ins[1]), ins[2]
                assert -8 <= v < 8 and a < 16
                units += [o | a << 8 | (v & 0xF) << 12]
            elif op == 'const/16':
                units += [o | R(ins[1]) << 8, ins[2] & 0xFFFF]
            elif op == 'const':
                v = ins[2] & 0xFFFFFFFF
                units += [o | R(ins[1]) << 8, v & 0xFFFF, v >> 16]
            elif op == 'const-wide/16':
                units += [o | R(ins[1]) << 8, ins[2] & 0xFFFF]
            elif op == 'check-cast':
                units += [o | R(ins[1]) << 8, self.tidx[ins[2][1]]]
            elif op == 'const-string':
                units += [o | R(ins[1]) << 8, self.sidx[ins[2][1]]]
            elif op == 'new-instance':
                units += [o | R(ins[1]) << 8, self.tidx[ins[2][1]]]
            elif op == 'new-array':
                units += [o | R(ins[1]) << 8 | R(ins[2]) << 12, self.tidx[ins[3][1]]]
            elif op == 'aput-object':
                units += [o | R(ins[1]) << 8, R(ins[2]) | R(ins[3]) << 8]
            elif op in ('iget-object', 'iput-object'):
                f = ins[3]
                units += [o | R(ins[1]) << 8 | R(ins[2]) << 12, self.fidx[(f[1], f[2], f[3])]]
            elif op in ('move-result', 'move-result-object', 'move-exception', 'move-result-wide'):
                units += [o | R(ins[1]) << 8]
            elif op == 'return-void':
                units += [o]
            elif op == 'if-eqz':
                off = labels[ins[2]] - pc
                units += [o | R(ins[1]) << 8, off & 0xFFFF]
            elif op == 'goto':
                off = labels[ins[1]] - pc
                units += [o | (off & 0xFF) << 8]
            pc += isize(ins)
            assert len(units) == pc, (op, len(units), pc)
        outs = 0
        for ins in m.code:
            if ins[0].startswith('invoke'):
                outs = max(outs, len(ins[1]))
        return units, labels, outs

    def build(self):
        self.collect()
        ns, nt, np_, nf, nm, nc = map(len, (self.strings, self.types, self.protos, self.fields, self.methods, self.classes))
        off = 0x70
        string_ids_off = off; off += 4 * ns
        type_ids_off = off; off += 4 * nt
        proto_ids_off = off; off += 12 * np_
        field_ids_off = off; off += 8 * nf
        method_ids_off = off; off += 8 * nm
        class_defs_off = off; off += 32 * nc
        data_off = off

        def align(x, a=4):
            return (x + a - 1) & ~(a - 1)

        # --- type lists (proto params) ---
        tl_items, tl_off = [], {}
        cur = align(data_off)
        tl_start = cur
        for p in self.protos:
            if p[1] and p[1] not in tl_off:
                cur = align(cur)
                tl_off[p[1]] = cur
                b = struct.pack('<I', len(p[1])) + b''.join(struct.pack('<H', self.tidx[t]) for t in p[1])
                tl_items.append((cur, b))
                cur += len(b)
        n_tl = len(tl_items)
        # --- annotation set (one, shared) ---
        anno_classes = [c for c in self.classes if c.annotation_type]
        cur = align(cur)
        aset_off = cur if anno_classes else 0
        if anno_classes:
            cur += 8
        # --- code items ---
        code_blobs, code_off = [], {}
        cur = align(cur)
        code_start = cur
        for c in self.classes:
            for m in c.methods:
                cur = align(cur)
                units, labels, outs = self.assemble(m)
                body = struct.pack('<HHHHII', m.regs, m.ins, outs, 1 if m.tries else 0, 0, len(units))
                body += b''.join(struct.pack('<H', u) for u in units)
                if m.tries:
                    if len(units) % 2:
                        body += b'\0\0'
                    s, e, h = (labels[x] for x in m.tries)
                    handler_list = uleb(1) + sleb(0) + uleb(h)
                    body += struct.pack('<IHH', s, e - s, 1) + handler_list
                code_off[(m.cls, m.name, m.ret, m.params)] = cur
                code_blobs.append((cur, body))
                cur += len(body)
        n_code = len(code_blobs)
        # --- annotations directory items ---
        adir_off, adir_blobs = {}, []
        cur = align(cur)
        adir_start = cur
        for c in anno_classes:
            cur = align(cur)
            ms = sorted([m for m in c.methods if m.annotate], key=lambda m: self.midx[(m.cls, m.name, m.ret, m.params)])
            b = struct.pack('<IIII', 0, 0, len(ms), 0)
            for m in ms:
                b += struct.pack('<II', self.midx[(m.cls, m.name, m.ret, m.params)], aset_off)
            adir_off[c.name] = cur
            adir_blobs.append((cur, b))
            cur += len(b)
        # --- class data ---
        cd_off, cd_blobs = {}, []
        cd_start = cur
        for c in self.classes:
            fl = sorted([(self.fidx[(c.name, f[0], f[1])], f[2]) for f in c.fields])
            direct = [m for m in c.methods if m.name == '<init>' or m.flags & 0x8]
            virt = [m for m in c.methods if m not in direct]
            b = uleb(0) + uleb(len(fl)) + uleb(len(direct)) + uleb(len(virt))
            prev = 0
            for i, (fi, acc) in enumerate(fl):
                b += uleb(fi - prev) + uleb(acc); prev = fi
            for group in (direct, virt):
                items = sorted(group, key=lambda m: self.midx[(m.cls, m.name, m.ret, m.params)])
                prev = 0
                for m in items:
                    mi = self.midx[(m.cls, m.name, m.ret, m.params)]
                    b += uleb(mi - prev) + uleb(m.flags) + uleb(code_off[(m.cls, m.name, m.ret, m.params)])
                    prev = mi
            cd_off[c.name] = cur
            cd_blobs.append((cur, b))
            cur += len(b)
        # --- string data ---
        sd_start = cur
        sd_off, sd_blobs = [], []
        for s in self.strings:
            b = uleb(len(s)) + s.encode('utf-8') + b'\0'
            assert all(ord(ch) < 128 for ch in s)
            sd_off.append(cur); sd_blobs.append((cur, b)); cur += len(b)
        # --- annotation item ---
        aitem_off = 0
        if anno_classes:
            aitem_off = cur
            aitem = bytes([1]) + uleb(self.tidx[anno_classes[0].annotation_type]) + uleb(0)
            cur += len(aitem)
        # --- map list ---
        cur = align(cur)
        map_off = cur
        entries = [(0x0000, 1, 0), (0x0001, ns, string_ids_off), (0x0002, nt, type_ids_off), (0x0003, np_, proto_ids_off)]
        if nf:
            entries.append((0x0004, nf, field_ids_off))
        entries += [(0x0005, nm, method_ids_off), (0x0006, nc, class_defs_off)]
        if n_tl:
            entries.append((0x1001, n_tl, tl_start))
        if anno_classes:
            entries.append((0x1003, 1, aset_off))
        entries.append((0x2001, n_code, code_start))
        if anno_classes:
            entries.append((0x2006, len(adir_blobs), adir_start))
        entries += [(0x2000, nc, cd_start), (0x2002, ns, sd_start)]
        if anno_classes:
            entries.append((0x2004, 1, aitem_off))
        entries.append((0x1000, 1, map_off))
        entries.sort(key=lambda e: e[2])
        mapb = struct.pack('<I', len(entries)) + b''.join(struct.pack('<HHII', t, 0, n, o) for t, n, o in entries)
        cur += len(mapb)
        file_size = align(cur)

        buf = bytearray(file_size)

        def put(o, b):
            buf[o:o + len(b)] = b

        for i, o in enumerate(sd_off):
            put(string_ids_off + 4 * i, struct.pack('<I', o))
        for i, t in enumerate(self.types):
            put(type_ids_off + 4 * i, struct.pack('<I', self.sidx[t]))
        for i, p in enumerate(self.protos):
            shorty = shorty_char(p[0]) + ''.join(shorty_char(x) for x in p[1])
            put(proto_ids_off + 12 * i, struct.pack('<III', self.sidx[shorty], self.tidx[p[0]], tl_off.get(p[1], 0) if p[1] else 0))
        for i, f in enumerate(self.fields):
            put(field_ids_off + 8 * i, struct.pack('<HHI', self.tidx[f[0]], self.tidx[f[2]], self.sidx[f[1]]))
        for i, m in enumerate(self.methods):
            put(method_ids_off + 8 * i, struct.pack('<HHI', self.tidx[m[0]], self.pidx[(m[2], m[3])], self.sidx[m[1]]))
        for i, c in enumerate(self.classes):
            put(class_defs_off + 32 * i, struct.pack('<IIIIIIII', self.tidx[c.name], 0x1, self.tidx[c.sup], 0, NO_INDEX,
                                                     adir_off.get(c.name, 0), cd_off[c.name], 0))
        for o, b in tl_items + code_blobs + adir_blobs + cd_blobs + sd_blobs:
            put(o, b)
        if anno_classes:
            put(aset_off, struct.pack('<II', 1, aitem_off))
            put(aitem_off, aitem)
        put(map_off, mapb)
        hdr = b'dex\n035\0' + b'\0' * 24 + struct.pack('<IIIIII', file_size, 0x70, 0x12345678, 0, 0, map_off)
        hdr += struct.pack('<IIIIIIIIIIIIII', ns, string_ids_off, nt, type_ids_off, np_, proto_ids_off,
                           nf, field_ids_off if nf else 0, nm, method_ids_off, nc, class_defs_off,
                           file_size - data_off, data_off)
        assert len(hdr) == 0x70
        put(0, hdr)
        sig = hashlib.sha1(bytes(buf[32:])).digest()
        put(12, sig)
        put(8, struct.pack('<I', zlib.adler32(bytes(buf[12:])) & 0xFFFFFFFF))
        return bytes(buf)
