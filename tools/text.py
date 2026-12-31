"""String codec and containers. `python tools/text.py` = extract script/*.ja.json and run the round-trip test.
Notation: {n} newline, {p} wait+clear (gz), {g} wait, {z} clear, {xN} = control x with argument N (h hero, c town, r cup, m round,
i item, t monster, s variable, e sound, b f), {w} pause. Containers: u16 count, u16 offsets, zero-terminated strings."""
import json, os, re, struct
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIG = os.path.join(ROOT, 'work/orig/')
ARG = set(b'bcefhimrst')
NEV = 246


def lead(c): return 0x81 <= c <= 0x9f or 0xe0 <= c <= 0xfc


def raw(b, o):
    """bytes of the string at o, terminator excluded (arguments may be 0)"""
    i = o
    while b[i]: i += 2 if lead(b[i]) or b[i] in ARG else 1
    return b[o:i]


def dec(s):
    out = []; i = 0
    while i < len(s):
        c = s[i]
        if lead(c): out.append(s[i:i + 2].decode('cp932')); i += 2
        elif c in ARG: out.append('{%c%d}' % (c, s[i + 1])); i += 2
        elif 0x61 <= c <= 0x7a: out.append('{%c}' % c); i += 1
        elif c == 10: out.append('\n'); i += 1
        else: assert 0x20 <= c < 0x61, (s, i); out.append(chr(c)); i += 1
    return ''.join(out).replace('{g}{z}', '{p}')


# Latin: 0x20-0x60 as ASCII, 0x60-0x7f moved to 0xc0-0xdf (lowercase bytes are control codes). Extra glyphs sit in unused cells.
EXTRA = {'é': '`', '“': '{', '”': '|', '…': '}', '♪': '~', '★': '\\', '♥': '^', '’': "'", '‘': "'", '×': '[', '○': ']', '¥': '$'}
KEEP = set('『』◎△→')   # still drawn from the Japanese font


def enc(t):
    out = bytearray(); t = t.replace('{p}', '{g}{z}')
    for m in re.finditer(r'\{([a-z])(\d*)\}|(.)', t, re.S):
        if m[1]:
            out += m[1].encode()
            assert (ord(m[1]) in ARG) == bool(m[2]), t
            if m[2]: out.append(int(m[2]))
            continue
        c = m[3]
        if '\u3000' <= c or c in KEEP or '\uff00' <= c: out += c.encode('cp932'); continue
        assert c != '%', ('printf format character', t)
        c = EXTRA.get(c, c); o = ord(c)
        assert o == 10 or 0x20 <= o < 0x7f, (c, t)
        out.append(o if o < 0x60 else o + 0x60)
    return bytes(out)


def encj(t):
    out = bytearray(); t = t.replace('{p}', '{g}{z}')
    for m in re.finditer(r'\{([a-z])(\d*)\}|(.)', t, re.S):
        if m[1]: out += m[1].encode() + (bytes([int(m[2])]) if m[2] else b'')
        else: out += m[3].encode('cp932')
    return bytes(out)


def unpack(b):
    n, = struct.unpack_from('<H', b); off = struct.unpack_from('<%dH' % n, b, 2)
    return [raw(b, o) for o in off]


def pack(strs):
    o = 2 + 2 * len(strs); off = []; body = b''; seen = {}
    for s in strs:
        if s not in seen: seen[s] = o + len(body); body += s + b'\0'
        off.append(seen[s])
    assert not off or max(off) < 65536
    return struct.pack('<H%dH' % len(strs), len(strs), *off) + body


def pack_plain(strs):
    o = 2 + 2 * len(strs); off = []; body = b''
    for s in strs: off.append(o + len(body)); body += s + b'\0'
    return struct.pack('<H%dH' % len(strs), len(strs), *off) + body


def events():
    """-> list of (block bytes, header words)"""
    d = open(ORIG + 'DATA/EVENT.BIN', 'rb').read(); w = struct.unpack('<492I', d[:1968])
    return [d[o:o + n] for o, n in zip(w[:NEV], w[NEV:])]


def section(b, k):
    h = struct.unpack('<12I', b[:48]); return b[h[k]:h[k] + h[k + 6]]


if __name__ == '__main__':
    ev = events(); U = {}; same = 0
    for i, b in enumerate(ev):
        for k in (3, 5):
            t = section(b, k); s = unpack(t)
            assert pack_plain(s) == t, (i, k); same += 1
            for j, x in enumerate(s):
                assert encj(dec(x)) == x
                U.setdefault(dec(x), []).append(f'{i}{"AB"[k == 5]}{j}')
    m = open(ORIG + 'DATA/MESSAGE.BIN', 'rb').read(); ms = unpack(m)
    assert pack_plain(ms) == m
    os.makedirs(ROOT + '/script', exist_ok=True)
    json.dump([{'at': v, 'ja': k} for k, v in U.items()], open(ROOT + '/script/event.ja.json', 'w'), ensure_ascii=False, indent=1)
    json.dump([dec(x) for x in ms], open(ROOT + '/script/message.ja.json', 'w'), ensure_ascii=False, indent=1)
    print(f'round trip ok: {same} event texts, {len(ms)} messages; {len(U)} unique event strings, {sum(map(len, U))} chars')
