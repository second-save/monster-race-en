"""Build build/monster-race-en.bin + .cue from rom/monster.bin. `build.py` = English, `build.py identity` = unpack and repack only."""
import json, os, re, struct, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine, gfx, names, tables, text, wrap
from psxdisc import Disc, SEC, fix_form1
R = text.ROOT; ROM = R + '/rom/monster.bin'; SHA = '94b96bb88d156bd7d06a491f9013fb439a36caa6'
MON = 0x8008b8cc; ERR = []


def tl():
    """id -> English"""
    return {r[0]: r[1] for b in [f'ev{i}' for i in range(8)] + ['msg', 'dex'] for r in wrap.rows(f'{R}/script/tl/{b}.tsv')}


def fixed(e, at, room, s):
    """zero-terminated string in a field of `room` bytes"""
    b = s if isinstance(s, bytes) else text.enc(s)
    if len(b) >= room: ERR.append(f'{at:#x}: {s!r} needs {len(b)}, room {room - 1}')
    else: e.write(at, b.ljust(room, b'\0'))


def enc_fmt(s):
    """printf formats: %5w and friends stay plain ASCII"""
    out = []
    for i, p in enumerate(s.split('%')):
        if i:
            m = re.match(r'\d*(lw|[a-z])', p); out.append(m[0].encode() + text.enc(p[m.end():]))
        else: out.append(text.enc(p))
    return out


def exe(data, T):
    e = engine.Exe(data); engine.install(e); engine.widths(e); engine.names(e); engine.save_title(e)
    for i, s in enumerate(names.TOWN): fixed(e, 0x80082ae0 + 15 * i, 15, s)
    for i, s in enumerate(names.ROUND): fixed(e, 0x80082bdc + 17 * i, 17, s)
    for i in range(108): fixed(e, 0x80082c20 + 121 * i, 121, text.enc(wrap.wrap(T[f'D{i}'], lines=3)).replace(b'n', b'\n'))
    for i, (n, d) in enumerate(names.ITEM):
        a = 0x80085f2c + 91 * i; fixed(e, a, 17, n); fixed(e, a + 18, 73, d)
    for i, s in enumerate(names.CUP): fixed(e, 0x8008abc8 + 21 * i, 21, s)
    for i, s in enumerate(names.MONSTER): fixed(e, MON + 28 * i, 13, s)
    for i, s in enumerate(tables.TRAINER): fixed(e, 0x8008a964 + 13 * i, 13 if i < 46 else 14, s)
    for i, (n, d) in enumerate(tables.SKILL):
        a = 0x8008acc4 + 88 * i; fixed(e, a, 13, n); fixed(e, a + 15, 73, d)
    for i, s in enumerate(tables.SPEAKER): fixed(e, 0x80081088 + 13 * i, 13, s)
    for i, s in enumerate(tables.RESERVED): fixed(e, 0x800810a4 + 13 * i, 13, s)
    for i, s in enumerate(tables.GROUP): fixed(e, 0x80080a48 + 13 * i, 13, s)
    moved = {}
    for l in open(R + '/script/exe.tsv', encoding='utf8'):
        if l[0] == '#': continue
        a, s = l.rstrip('\n').split('\t'); a = int(a, 16)
        old = e.read(a, 200).split(b'\0')[0]; room = len(old)
        while e.read(a + room, 1) == b'\0' and (a + room) % 4: room += 1
        b = b'%'.join(enc_fmt(s))
        if len(b) < room: fixed(e, a, room, b); continue
        refs = [i - 0x800 + 0x80010000 for i in range(0x800, len(e.orig) - 3, 4) if e.orig[i:i + 4] == struct.pack('<I', a)]   # longer: move it
        assert refs, f'{a:#x}: {s!r} does not fit and has no pointer'
        if b not in moved: moved[b] = e.alloc(b + b'\0', 1)
        for r in refs: e.write(r, struct.pack('<I', moved[b]))
    assert not ERR, '\n' + '\n'.join(ERR)
    return e


# script opcodes 1c / 2b: monster of the rival or of the player: op, species, name[6], level, owner[6]
def nick(b, T1):
    """English 1-byte names in a script section (bytes after the terminator are junk in the original)"""
    d = bytearray(b); n = 0
    kana = lambda f: (k := f.split(b'\0')[0]) and len(k) > 1 and all(T1[c] and c >= 0x47 for c in k)
    ja = lambda f: ''.join(T1[c] for c in f.split(b'\0')[0])
    for i in range(len(b) - 15):
        if b[i] in (0x1c, 0x2b) and b[i + 1] < 108 and kana(b[i + 2:i + 8]) and 0 < b[i + 8] <= 100:
            for o in (i + 2, i + 9):
                if kana(b[o:o + 6]): d[o:o + 6] = text.enc(names.NICK[ja(b[o:o + 6])]).ljust(6, b'\0')
            n += 1
    return bytes(d), n


def kana1():
    d = open(text.ORIG + 'SLPM_861.43', 'rb').read(); o = 0x800 - 0x80010000
    p = struct.unpack('<256I', d[0x80081144 + o:0x80081144 + o + 1024])
    return [d[x + o:x + o + 3].split(b'\0')[0].decode('cp932', 'replace') for x in p]


def event_blocks(T):
    ids = {}
    for i, u in enumerate(json.load(open(R + '/script/event.ja.json'))):
        for at in u['at']: ids[at] = text.enc(wrap.wrap(T[f'E{i}'])) if u['ja'] else b''
    T1 = kana1(); out = []; big = tot = 0; ev = text.events(); tiles = gfx.tilesets([text.section(b, 0) for b in ev])
    for i, b in enumerate(ev):
        h = struct.unpack('<12I', b[:48]); new = {0: tiles[text.section(b, 0)]}
        for k in (3, 5):
            n = len(text.unpack(text.section(b, k)))
            new[k] = text.pack([ids[f'{i}{"AB"[k == 5]}{j}'] for j in range(n)]); big = max(big, len(new[k]))
        for k in (2, 4): new[k], n = nick(text.section(b, k), T1); tot += n
        o = 48; body = b''; off = []; sz = []
        order = sorted(range(6), key=lambda k: h[k]); assert order == list(range(6)) and h[0] == 48, h
        for k in range(6):
            s = new.get(k, text.section(b, k)); off.append(48 + len(body)); sz.append(len(s)); body += s
        out.append(struct.pack('<12I', *off, *sz) + body)
    assert big <= 0x3000, big
    print(f'events: largest text {big:#x}, {tot} scripted monsters')
    return out


def sector(lba, data, last=False):
    s = bytearray(SEC); s[0:12] = b'\0' + b'\xff' * 10 + b'\0'; m = lba + 150
    s[12:16] = bytes(int(str(v), 16) for v in (m // 4500, m // 75 % 60, m % 75)) + b'\2'
    s[16:24] = bytes((0, 0, 0x89 if last else 8, 0)) * 2; s[24:24 + len(data)] = data; fix_form1(s); return s


def events(disc, blocks):
    """-> (EVENT.BIN with blocks in place where they fit, appended sectors)"""
    d = bytearray(disc.read('/DATA/EVENT.BIN')); w = list(struct.unpack('<492I', d[:1968])); N = text.NEV
    base = disc.files['/DATA/EVENT.BIN'][0]; end = os.path.getsize(disc.path) // SEC; extra = b''
    for i, b in enumerate(blocks):
        assert w[i] % 2048 == 0
        slot = -(-w[N + i] // 2048) * 2048
        if len(b) <= slot: d[w[i]:w[i] + slot] = b.ljust(slot, b'\0')
        else: w[i] = (end - base) * 2048 + len(extra); extra += b + b'\0' * (-len(b) % 2048)
        w[N + i] = len(b)
    d[:1968] = struct.pack('<492I', *w); return bytes(d), extra


def main():
    ident = sys.argv[1:] == ['identity']; os.makedirs(R + '/build', exist_ok=True)
    if not os.path.exists(R + '/script/message.ja.json'): import extract; extract.main()
    disc = Disc(ROM); rd = lambda n: disc.read('/DATA/' + n)
    if ident:
        blocks = [b[:48] + b''.join(text.section(b, k) for k in range(6)) for b in text.events()]
        assert blocks == text.events()
        repl = {'/DATA/MESSAGE.BIN': text.pack_plain(text.unpack(rd('MESSAGE.BIN')))}; extra = b''; out = R + '/build/identity.bin'
    else:
        T = tl(); e = exe(disc.read('/SLPM_861.43'), T); ms = json.load(open(R + '/script/message.ja.json'))
        msg = text.pack([text.enc(wrap.wrap(T[f'M{i}'])) if m else b'' for i, m in enumerate(ms)])
        print(f'messages {len(msg)} / 30720 bytes, cave {engine.CAVE_END - e.cave} left'); assert len(msg) <= 30720
        ev, extra = events(disc, event_blocks(T))
        repl = {'/DATA/MESSAGE.BIN': msg, '/DATA/EVENT.BIN': ev, '/DATA/FONT.BIN': engine.font(rd('FONT.BIN'))}
        gfx.apply(repl, rd, e); repl['/SLPM_861.43'] = bytes(e.d); out = R + '/build/monster-race-en.bin'
    if os.path.exists(out): os.remove(out)
    subprocess.run(['cp', '-c', os.path.realpath(ROM), out], check=True); os.chmod(out, 0o644)
    clone = Disc(out); clone.patch(out, repl)
    if extra:
        end = os.path.getsize(ROM) // SEC; n = len(extra) // 2048
        with open(out, 'r+b') as f:
            f.seek(0, 2)
            for i in range(n + 150): f.write(sector(end + i, extra[i * 2048:(i + 1) * 2048], i == n - 1))
            f.seek(16 * SEC); s = bytearray(f.read(SEC)); s[24 + 80:24 + 88] = struct.pack('<I', end + n + 150) + struct.pack('>I', end + n + 150)
            fix_form1(s); f.seek(16 * SEC); f.write(s)
        print(f'{n} sectors appended')
    open(out[:-3] + 'cue', 'w').write(f'FILE "{os.path.basename(out)}" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n')
    if ident: subprocess.run(['cmp', os.path.realpath(ROM), out], check=True); os.remove(out); print('identity ok')
    else: print(out)


if __name__ == '__main__': main()
