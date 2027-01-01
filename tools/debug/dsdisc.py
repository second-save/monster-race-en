"""usage: dsdisc.py OUT.bin HEX [SRC.bin]   copy of the build whose first room runs event opcodes HEX when you examine anything (for DuckStation, which has no Lua)"""
import os, struct, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import text
from psxdisc import Disc, SEC, fix_form1
out, hx = sys.argv[1:3]; src = sys.argv[3] if len(sys.argv) > 3 else text.ROOT + '/build/monster-race-en.bin'; code = bytes.fromhex(hx)
if os.path.exists(out): os.remove(out)
subprocess.run(['cp', '-c', src, out], check=True); os.chmod(out, 0o644)
d = Disc(out); base = d.files['/DATA/EVENT.BIN'][0]; w = struct.unpack('<492I', d.read('/DATA/EVENT.BIN')[:1968])
with open(out, 'r+b') as f:
    rd = lambda lba: (f.seek(lba * SEC), f.read(SEC))[1]
    lba = base + w[16] // 2048; n = -(-w[text.NEV + 16] // 2048)          # block 16: the first room
    sec = [bytearray(rd(lba + i)) for i in range(n)]; b = bytearray(b''.join(s[24:2072] for s in sec)); h = struct.unpack('<12I', b[:48])
    for k in (2, 4):
        o, size = h[k], h[6 + k]; s = b[o:o + size]; num = s[0]; off = [s[1 + 2 * i] + 256 * s[2 + 2 * i] for i in range(num)] + [size]
        scr = [s[off[i]:off[i + 1]] for i in range(num)]; at = 1 + 2 * num; body = b''; tab = b''; shared = None
        for i, x in enumerate(scr):
            tab += struct.pack('<H', at + len(body))
            if x[0] == 5:                                                 # examine: coordinates up to the pair with bit 7, then no conditions
                e = 1
                while x[e] < 128: e += 2
                x = x[:e + 2] + b'\0\0' + code
            body += x
        new = bytes([num]) + tab + body; room = (h[k + 1] if k < 5 else len(b)) - o
        print(f'section {k}: {size} -> {len(new)}, room {room}')
        if len(new) > room:                                               # shift the later sections
            b = b[:o + size] + b'\0' * (len(new) - size) + b[o + size:]; h = tuple(v + (len(new) - size) * (j > k) if j < 6 else v for j, v in enumerate(h))
        b[o:o + len(new)] = new; h = h[:6 + k] + (len(new),) + h[7 + k:]
    b[:48] = struct.pack('<12I', *h); assert len(b.rstrip(b'\0')) <= n * 2048; b = b[:n * 2048].ljust(n * 2048, b'\0')
    for i, s in enumerate(sec): s[24:2072] = b[i * 2048:(i + 1) * 2048]; fix_form1(s); f.seek((lba + i) * SEC); f.write(s)
open(out[:-3] + 'cue', 'w').write(f'FILE "{os.path.basename(out)}" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n')
