"""Word wrap for the 252 x 2-line dialogue box, and the batch checker.
usage: wrap.py split | wrap.py check BATCH   (BATCH: work/tl/BATCH.tsv -> script/tl/BATCH.tsv)"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import names, text
from font import width, GLYPH
W, LINES = 250, 2
VAR = {'c': names.TOWN, 'r': names.CUP, 'm': names.ROUND, 't': names.MONSTER, 'i': [n for n, _ in names.ITEM], 'h': names.HERO}


def expand(t):
    """variables -> their widest text"""
    def f(m):
        k, n = m[1], int(m[2])
        if k in 'e': return ''
        if k == 'h': return 'M' * 7           # the player types up to 7 characters
        if k == 's': return 'MMMMMMMM'      # a monster nickname or a trainer name
        return VAR[k][n]
    return re.sub(r'\{([a-z])(\d+)\}', f, t).replace('{w}', '')


def wrap(t, w=W, lines=LINES):
    """free text -> {n}/{p} broken text. {p} in the input stays a page break, {n} a forced line break."""
    end = '{g}' if t.endswith('{g}') else ''
    if end: t = t[:-3]
    pages = []
    for page in t.split('{p}'):
        ls = []
        for para in page.split('{n}'):
            cur = ''
            for word in para.split(' '):
                new = f'{cur} {word}' if cur else word
                if cur and width(expand(new)) > w: ls.append(cur); cur = word
                else: cur = new
                assert width(expand(cur)) <= w, f'word too long: {cur}'
            ls.append(cur)
        for i in range(0, len(ls), lines): pages.append('{n}'.join(ls[i:i + lines]))
    return '{p}'.join(pages) + end


def codes(t): return sorted(re.findall(r'\{[a-fh-z]\d+\}|\{w\}', t))


def problems(ja, en):
    e = []
    if bool(ja) != bool(en): return ['empty']
    if codes(ja) != codes(en): e.append(f'codes: Japanese has {codes(ja)}, English has {codes(en)}')
    if ja.endswith('{g}') != en.endswith('{g}'): e.append('must end with {g} exactly when the Japanese does')
    if en.count('{g}') > 1 or '{z}' in en: e.append('{g} only at the end; {p} between pages')
    plain = re.sub(r'\{[a-z]\d*\}', '', en)
    bad = {c for c in plain if c not in GLYPH and c not in '’‘'}
    if bad: e.append(f'characters not in the font: {bad}')
    if re.search(r'\{(?!([bcefhimrst]\d+|[gnpw])\})', en): e.append('unknown {code}')
    if re.search(r'-(san|kun|chan|sama|sensei)\b', plain, re.I): e.append('honorific')
    if e: return e
    try: b = text.enc(wrap(en))
    except AssertionError as x: return [str(x)]
    if len(b) + 20 * len(codes(en)) > 1000: e.append('too long (1000 bytes)')
    return e


def problems_dex(ja, en):
    try: b = text.enc(wrap(en, lines=3))
    except AssertionError as x: return [str(x)]
    return [f'does not fit: {len(b)} of 120 characters, or more than 3 lines'] if len(b) > 120 or b'z' in b else []


def rows(p): return [l.rstrip('\n').split('\t') for l in open(p, encoding='utf8') if l.strip()]


if __name__ == '__main__':
    R = text.ROOT
    if sys.argv[1] == 'split':
        U = json.load(open(R + '/script/event.ja.json')); n = int(sys.argv[2]); tot = sum(len(u['ja']) + 12 for u in U); acc = 0
        fs = [open(f'{R}/work/tl/ev{i}.tsv', 'w') for i in range(n)]
        for i, u in enumerate(U):
            if u['ja']: print(f'E{i}', u['at'][0], u['ja'].replace('{n}', ' / '), sep='\t', file=fs[min(n - 1, acc * n // tot)])
            acc += len(u['ja']) + 12
        with open(R + '/work/tl/msg.tsv', 'w') as f:
            for i, m in enumerate(json.load(open(R + '/script/message.ja.json'))):
                if m: print(f'M{i}', 'sys', m.replace('{n}', ' / '), sep='\t', file=f)
    else:
        src = {r[0]: r for r in rows(f'{R}/work/tl/{sys.argv[2]}.tsv')}; out = {}; bad = 0
        for r in rows(f'{R}/script/tl/{sys.argv[2]}.tsv'):
            if len(r) != 2 or r[0] not in src or r[0] in out: print('bad row', r[:2]); bad += 1; continue
            out[r[0]] = r[1]
            for p in (problems_dex if r[0][0] == 'D' else problems)(src[r[0]][2].replace(' / ', '{n}'), r[1]): print(r[0], p); bad += 1
        miss = [k for k in src if k not in out]
        if miss: print('missing', len(miss), miss[:10])
        print('OK' if not bad and not miss else f'{bad} problems, {len(miss)} missing', len(out), 'lines'); sys.exit(bool(bad or miss))
