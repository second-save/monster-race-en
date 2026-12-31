"""Choice boxes (script opcode 06: count, text ids, jump offsets) hold 32 characters per line. Prints the lines that are too long."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build, text, wrap
from font import width


def choices(s, n):
    """-> lists of text ids"""
    for i in range(len(s) - 4):
        k = s[i + 1] & 0x7f
        if s[i] & 0x7f == 6 and 2 <= k <= 4 and i + 2 + 3 * k <= len(s):
            ids = s[i + 2:i + 2 + k]; o = [int.from_bytes(s[i + 2 + k + 2 * j:i + 4 + k + 2 * j], 'little') for j in range(k)]
            big = [int.from_bytes(s[i + 2 + k + 2 * j:i + 4 + k + 2 * j], 'big') for j in range(k)]
            for q in (o, big):
                if max(ids) < n and i < min(q) and max(q) <= len(s) and q == sorted(q): yield list(ids); break


def main():
    T = build.tl(); U = json.load(open(text.ROOT + '/script/event.ja.json')); at = {a: i for i, u in enumerate(U) for a in u['at']}
    seen = set(); bad = 0
    for i, b in enumerate(text.events()):
        for k, ab in ((2, 'A'), (4, 'B')):
            for ids in choices(text.section(b, k), len(text.unpack(text.section(b, k + 1)))): seen |= {at[f'{i}{ab}{j}'] for j in ids if f'{i}{ab}{j}' in at}
    for u in sorted(seen):
        if not U[u]['ja']: continue
        e = T[f'E{u}']; x = wrap.expand(e)
        if len(x) > 32 or '{' in x: bad += 1; print(f'E{u}', len(x), repr(U[u]['ja'][:40]), '|', e)
    print(len(seen), 'choice lines,', bad, 'too long'); return bad


if __name__ == '__main__': sys.exit(bool(main()))
