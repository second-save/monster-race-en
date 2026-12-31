"""Japanese strings in the built executable that code or data still points to. Exit 1 if any (text codes: see text.py)."""
import os, re, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import text
from psxdisc import Disc
R = text.ROOT; B = 0x80010000 - 0x800


def jp(s):
    try: t = s.decode('cp932')
    except UnicodeDecodeError: return False
    return len(re.findall('[ぁ-んァ-ヶ一-龠ー]', t)) >= max(1, len(re.sub(r'[ -~\n]', '', t)) * .8) and not re.search('[\x00-\x09\x0b-\x1f｡-ﾟ]', t)


def refs(d):
    """addresses made by lui + addiu/ori, gp-relative addiu, and pointer words"""
    out = {}; n = len(d) // 4; w = struct.unpack(f'<{n}I', d[:n * 4]); hi = {}
    for i in range(0x200, n):
        v = w[i]; pc = B + i * 4
        if 0x80010000 <= v < B + len(d): out.setdefault(v, pc)
        op, rs, rt, im = v >> 26, v >> 21 & 31, v >> 16 & 31, v & 0xffff; s = im - (im >> 15 << 16)
        if op == 15: hi[rt] = (im << 16, i)
        elif op in (8, 9, 13) and rs in hi and i - hi[rs][1] < 24: out.setdefault((hi[rs][0] + (s if op != 13 else im)) & 0xffffffff, pc)
        elif op in (8, 9) and rs == 28: out.setdefault(GP + s, pc)
    return out


if __name__ == '__main__':
    d = Disc(sys.argv[1] if len(sys.argv) > 1 else R + '/build/monster-race-en.bin').read('/SLPM_861.43'); GP = struct.unpack_from('<I', d, 0x14)[0]
    if not GP:   # set by the start-up code: lui gp / addiu gp
        for i in range(0x800, len(d) - 8, 4):
            a, b = struct.unpack_from('<II', d, i)
            if a >> 16 == 0x3c1c and b >> 16 == 0x279c: GP = ((a & 0xffff) << 16) + (b & 0xffff) - ((b >> 15 & 1) << 16); break
    bad = 0
    for a, pc in sorted(refs(d).items()):
        o = a - B
        if not 0x800 <= o < len(d) or d[o - 1] and a & 3: continue
        s = d[o:o + 80].split(b'\0')[0]
        ok = 4 <= len(s) < 80   # single kana: the disabled dakuten table
        if ok and jp(s): bad += 1; print(f'{a:#x} from {pc:#x} {s.hex(" ")[:60]}  {s.decode('cp932')[:40]!r}')
    print(bad, 'Japanese strings left'); sys.exit(bad > 0)
