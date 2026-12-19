"""Independent-ish reader that parses a DEX and prints smali-like code to check the writer."""
import struct, sys, zlib, hashlib


def rd_uleb(b, o):
    r = s = 0
    while True:
        x = b[o]; o += 1
        r |= (x & 0x7F) << s; s += 7
        if not x & 0x80:
            return r, o


def main(path):
    b = open(path, 'rb').read()
    assert b[:8] == b'dex\n035\0'
    ck, = struct.unpack_from('<I', b, 8)
    assert ck == zlib.adler32(b[12:]) & 0xFFFFFFFF, 'checksum'
    assert b[12:32] == hashlib.sha1(b[32:]).digest(), 'sha1'
    (fsize, hsize, endian, _, _, map_off, ns, so, nt, to, np_, po, nf, fo, nm, mo, nc, co, dsz, doff) = struct.unpack_from('<20I', b, 32)
    assert fsize == len(b) and hsize == 0x70 and endian == 0x12345678 and dsz % 4 == 0 and doff + dsz == fsize
    strs = []
    for i in range(ns):
        o, = struct.unpack_from('<I', b, so + 4 * i)
        n, o = rd_uleb(b, o)
        e = b.index(0, o)
        strs.append(b[o:e].decode())
    assert strs == sorted(strs), 'strings sorted'
    types = [strs[struct.unpack_from('<I', b, to + 4 * i)[0]] for i in range(nt)]
    tids = [struct.unpack_from('<I', b, to + 4 * i)[0] for i in range(nt)]
    assert tids == sorted(tids)
    protos = []
    for i in range(np_):
        sh, rt, pl = struct.unpack_from('<III', b, po + 12 * i)
        params = []
        if pl:
            n, = struct.unpack_from('<I', b, pl)
            params = [types[struct.unpack_from('<H', b, pl + 4 + 2 * k)[0]] for k in range(n)]
        exp = ''.join('L' if t[0] in 'L[' else t for t in [types[rt]] + params)
        assert strs[sh] == exp, (strs[sh], exp)
        protos.append('(' + ''.join(params) + ')' + types[rt])
    fields = []
    for i in range(nf):
        c, t, n = struct.unpack_from('<HHI', b, fo + 8 * i)
        fields.append(f'{types[c]}->{strs[n]}:{types[t]}')
    meths = []
    for i in range(nm):
        c, p, n = struct.unpack_from('<HHI', b, mo + 8 * i)
        meths.append(f'{types[c]}->{strs[n]}{protos[p]}')
    n, = struct.unpack_from('<I', b, map_off)
    offs = [struct.unpack_from('<HHII', b, map_off + 4 + 12 * k) for k in range(n)]
    assert [x[3] for x in offs] == sorted(x[3] for x in offs)
    print('map:', [(hex(t), c, o) for t, _, c, o in offs])
    NAMES = {0x12: 'const/4', 0x13: 'const/16', 0x14: 'const', 0x1a: 'const-string', 0x22: 'new-instance', 0x23: 'new-array',
             0x4d: 'aput-object', 0x54: 'iget-object', 0x5b: 'iput-object', 0x0a: 'move-result', 0x0c: 'move-result-object',
             0x0d: 'move-exception', 0x0e: 'return-void', 0x38: 'if-eqz', 0x28: 'goto', 0x6e: 'invoke-virtual',
             0x6f: 'invoke-super', 0x70: 'invoke-direct', 0x71: 'invoke-static', 0x72: 'invoke-interface', 0x1f: 'check-cast', 0x0b: 'move-result-wide', 0x16: 'const-wide/16'}
    for ci in range(nc):
        cls, acc, sup, itf, src, ann, cd, sv = struct.unpack_from('<8I', b, co + 32 * ci)
        print(f'\n.class {types[cls]} extends {types[sup]} ann_off={ann}')
        if ann:
            a = struct.unpack_from('<4I', b, ann)
            for k in range(a[2]):
                mi, so2 = struct.unpack_from('<II', b, ann + 16 + 8 * k)
                cnt, ai = struct.unpack_from('<II', b, so2)
                vis = b[ai]; tix, _ = rd_uleb(b, ai + 1)
                print('  @', meths[mi], 'vis', vis, types[tix])
        o = cd
        sf, o = rd_uleb(b, o); inf, o = rd_uleb(b, o); dm, o = rd_uleb(b, o); vm, o = rd_uleb(b, o)
        idx = 0
        for k in range(sf + inf):
            d, o = rd_uleb(b, o); a2, o = rd_uleb(b, o); idx += d
            print('  .field', fields[idx], hex(a2))
        for cnt in (dm, vm):
            idx = 0
            for k in range(cnt):
                d, o = rd_uleb(b, o); a2, o = rd_uleb(b, o); code, o = rd_uleb(b, o); idx += d
                regs, ins, outs, tries, dbg, isz = struct.unpack_from('<HHHHII', b, code)
                assert code % 4 == 0
                print(f'  .method {meths[idx]} flags={hex(a2)} regs={regs} ins={ins} outs={outs} tries={tries}')
                u = struct.unpack_from(f'<{isz}H', b, code + 16)
                pc = 0
                while pc < isz:
                    op = u[pc] & 0xFF; nm_ = NAMES[op]; A = u[pc] >> 8
                    if nm_.startswith('invoke'):
                        cnt_ = A >> 4; g = A & 0xF; w = u[pc + 2]
                        rr = [w & 0xF, w >> 4 & 0xF, w >> 8 & 0xF, w >> 12 & 0xF, g][:cnt_]
                        print(f'    {pc:3} {nm_} {{{",".join("r%d" % r for r in rr)}}} {meths[u[pc+1]]}'); pc += 3
                    elif nm_ == 'const/4':
                        v = A >> 4; v = v - 16 if v > 7 else v
                        print(f'    {pc:3} const/4 r{A & 0xF}, {v}'); pc += 1
                    elif nm_ == 'const/16':
                        print(f'    {pc:3} const/16 r{A}, {u[pc+1]}'); pc += 2
                    elif nm_ == 'const':
                        print(f'    {pc:3} const r{A}, {hex(u[pc+1] | u[pc+2] << 16)}'); pc += 3
                    elif nm_ == 'check-cast':
                        print(f'    {pc:3} check-cast r{A}, {types[u[pc+1]]}'); pc += 2
                    elif nm_ == 'const-wide/16':
                        v=u[pc+1]; v=v-65536 if v>32767 else v
                        print(f'    {pc:3} const-wide/16 r{A}, {v}'); pc += 2
                    elif nm_ == 'const-string':
                        print(f'    {pc:3} const-string r{A}, "{strs[u[pc+1]]}"'); pc += 2
                    elif nm_ == 'new-instance':
                        print(f'    {pc:3} new-instance r{A}, {types[u[pc+1]]}'); pc += 2
                    elif nm_ == 'new-array':
                        print(f'    {pc:3} new-array r{A & 0xF}, r{A >> 4}, {types[u[pc+1]]}'); pc += 2
                    elif nm_ == 'aput-object':
                        print(f'    {pc:3} aput-object r{A}, r{u[pc+1] & 0xFF}, r{u[pc+1] >> 8}'); pc += 2
                    elif nm_ in ('iget-object', 'iput-object'):
                        print(f'    {pc:3} {nm_} r{A & 0xF}, r{A >> 4}, {fields[u[pc+1]]}'); pc += 2
                    elif nm_ == 'if-eqz':
                        off = u[pc + 1]; off = off - 65536 if off > 32767 else off
                        print(f'    {pc:3} if-eqz r{A}, -> {pc + off}'); pc += 2
                    else:
                        print(f'    {pc:3} {nm_} r{A}' if op != 0x0e else f'    {pc:3} return-void'); pc += 1
                if tries:
                    to2 = code + 16 + isz * 2 + (2 if isz % 2 else 0)
                    st, ic, ho = struct.unpack_from('<IHH', b, to2)
                    hl = to2 + 8
                    n_, p2 = rd_uleb(b, hl)
                    sz = b[hl + ho]
                    caddr, _ = rd_uleb(b, hl + ho + 1)
                    print(f'    try {st}..{st + ic} catch-all -> {caddr} (lists={n_}, size_byte={sz})')
    print('\nOK', len(b), 'bytes')


main(sys.argv[1])
