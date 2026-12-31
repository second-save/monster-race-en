"""Text drawn as graphics, redrawn in English. `python tools/gfx.py` writes before/after sheets to work/g/new_*.png."""
import os, struct, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import text
from font import GLYPH, width
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'font/')
LIL, ROUND = FD + 'LilitaOne.ttf', FD + 'MPLUSRounded1c-ExtraBold.ttf'
DARK = (24, 24, 32)


def rgb15(b, o, n):
    w = np.frombuffer(b[o:o + 2 * n], '<u2').astype(int)
    return np.stack([(w & 31) * 8, (w >> 5 & 31) * 8, (w >> 10 & 31) * 8], 1), w == 0


def win(a, ky, kx, f):
    """sliding max / min over ky x kx (edges replicated)"""
    p = np.pad(a, ((ky // 2,) * 2, (kx // 2,) * 2), 'edge')
    return f(np.lib.stride_tricks.sliding_window_view(p, (ky // 2 * 2 + 1, kx // 2 * 2 + 1)), axis=(2, 3))


def mask_text(t, font, size, skew=0, ss=4, track=0, dy=0, fit=None):
    """-> coverage 0..1 (h, w), trimmed. fit: stretch to (w, h); skew: pixels x per y (italic); dy: pixels y per x (rising baseline)"""
    f = ImageFont.truetype(font, int(size * ss)); W = int(sum(f.getlength(c) for c in t) + track * ss * len(t)) + 40 * ss; H = int(size * ss * 2.2)
    im = Image.new('L', (W, H)); d = ImageDraw.Draw(im); x = 16 * ss
    for c in t: d.text((x, H * .2), c, 255, f); x += f.getlength(c) + track * ss
    if skew or dy: im = im.transform((W + H, H + W // 4), Image.AFFINE, (1, skew, -skew * H * .6, -dy, 1, dy * W / 2 - W // 8), Image.BICUBIC)
    a = np.asarray(im).astype(float) / 255; ys, xs = np.where(a > .3); a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    if fit: a = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((fit[0] * ss, fit[1] * ss), Image.LANCZOS)) / 255.
    h, w = a.shape; a = np.pad(a, ((0, -h % ss), (0, -w % ss)))
    return a.reshape(a.shape[0] // ss, ss, -1, ss).mean((1, 3))


class Pic:
    """w x h palette picture inside a bytearray (8 bits per pixel)"""
    def __init__(s, buf, off, w, h, pal, po=0):
        s.hit = np.zeros((h, w), bool); s.buf, s.off = buf, off; s.ix = np.frombuffer(bytes(buf[off:off + w * h]), np.uint8).reshape(h, w).copy()
        s.pal, s.clear = rgb15(pal, po, 256); s.used = np.where(~s.clear)[0]; s.tr = int(np.where(s.clear)[0][0]) if s.clear.any() else None

    def rgb(s, b): x, y, w, h = b; return s.pal[s.ix[y:y + h, x:x + w]].astype(float)

    def put(s, x, y, img, mask):
        """write RGB where mask, nearest palette colour"""
        h, w = mask.shape; q = img.reshape(-1, 3)[:, None, :] - s.pal[s.used][None]; n = s.used[(q * q * (1, 1.5, .8)).sum(2).argmin(1)].reshape(h, w)
        v = s.ix[y:y + h, x:x + w]; v[mask] = n[mask]; s.hit[y:y + h, x:x + w] |= mask[:v.shape[0], :v.shape[1]]

    def wipe(s, b, light=False, k=(9, 9), t=28, grow=1, hit=None):
        """remove strokes darker (lighter) than their surroundings; returns the box of what was removed"""
        x, y, w, h = b; a = s.rgb(b); solid = ~s.clear[s.ix[y:y + h, x:x + w]]; L = a @ (.3, .59, .11)
        if light: L = 255 - L
        L[~solid] = 0
        bg = -win(-win(L, *k, np.max), *k, np.max) if hit is None else None
        m = (bg - L > t) & solid if hit is None else hit(a) & solid
        ys, xs = np.where(m); box = (x + xs.min(), y + ys.min(), int(np.ptp(xs)) + 1, int(np.ptp(ys)) + 1) if len(xs) else b
        if grow: m = win(m.astype(int), 2 * grow + 1, 2 * grow + 1, np.max).astype(bool) & solid
        ok = solid & ~m; v = np.where(ok[..., None], a, 0); n = ok.astype(float)
        for _ in range(60):   # spread the surroundings into the hole
            pv, pn = np.pad(v * n[..., None], ((1, 1), (1, 1), (0, 0))), np.pad(n, 1)
            sv = pv[:-2, 1:-1] + pv[2:, 1:-1] + pv[1:-1, :-2] + pv[1:-1, 2:]; sn = pn[:-2, 1:-1] + pn[2:, 1:-1] + pn[1:-1, :-2] + pn[1:-1, 2:]
            f = m & (sn > 0); v[f] = sv[f] / sn[f][:, None]; n[f] = 1
        s.put(x, y, v, m & (n > 0)); return box

    def flat(s, b):
        """plain paper: fill with the commonest colour"""
        x, y, w, h = b; v = s.ix[y:y + h, x:x + w]; v[:] = np.bincount(v.ravel()).argmax(); return b

    def rows(s, b, hit, grow=1):
        """horizontal bands: replace the pixels hit() by the median of the rest of their row"""
        x, y, w, h = b; a = s.rgb(b); m = win(hit(a).astype(int), 2 * grow + 1, 2 * grow + 1, np.max) > 0; v = a.copy()
        for i in range(h):
            ok = ~m[i] & ~s.clear[s.ix[y + i, x:x + w]]
            if ok.any(): v[i] = np.median(a[i][ok], 0)
        s.put(x, y, v, m & ~s.clear[s.ix[y:y + h, x:x + w]])

    def draw(s, t, cx, cy, size, col=DARK, font=ROUND, edge=None, r=1, maxw=None, **kw):
        """text centred on cx, cy, blended over the picture; edge = outline colour"""
        a = mask_text(t, font, size, **kw)
        while maxw and a.shape[1] > maxw: size -= .5; a = mask_text(t, font, size, **kw)
        a = np.pad(a, r + 1); h, w = a.shape; x, y = int(round(cx - w / 2)), int(round(cy - h / 2)); H, Wd = s.ix.shape
        x0, y0 = max(0, -x), max(0, -y); a = a[y0:min(h, H - y), x0:min(w, Wd - x)]; x += x0; y += y0; h, w = a.shape
        cur = s.rgb((x, y, w, h)); solid = ~s.clear[s.ix[y:y + h, x:x + w]]; m = a > .5
        fill = np.broadcast_to(np.array(col(h, w) if callable(col) else col, float), (h, w, 3))
        if edge is not None:
            e = win(a, 2 * r + 1, 2 * r + 1, np.max); em = e > .5; cur = np.where(em[..., None], np.array(edge, float), cur); m = m | em; solid = solid | em
        out = cur * (1 - a[..., None]) + fill * a[..., None]
        s.put(x, y, out, (a > .12) & solid | m)

    def erase(s, b): x, y, w, h = b; s.ix[y:y + h, x:x + w] = s.tr

    def save(s): s.buf[s.off:s.off + s.ix.size] = s.ix.tobytes()

    def image(s): p = s.pal.copy(); p[s.clear] = (255, 0, 255); return Image.fromarray(p[s.ix].astype(np.uint8))


def relabel(p, cells, size, **kw):
    """cells: (face box, text[, options]); the English goes where the Japanese was"""
    for face, t, *o in cells:
        o = {**kw, **(o[0] if o else {})}; w = {k: o.pop(k) for k in ('light', 'k', 't', 'grow') if k in o}; paper = o.pop('paper', False); at = o.pop('at', None); sz = o.pop('size', size)
        x, y, bw, bh = p.flat(face) if paper else p.wipe(face, **w); cx, cy = at or (face[0] + face[2] / 2, y + bh / 2)
        p.draw(t, cx, cy, sz, maxw=o.pop('maxw', face[2] - 2), **o)


def vgrad(*cols):
    """vertical gradient filler"""
    def f(h, w):
        t = np.linspace(0, len(cols) - 1, h); i = np.minimum(t.astype(int), len(cols) - 2); c = np.array(cols, float)
        return np.repeat((c[i] + (c[i + 1] - c[i]) * (t - i)[:, None])[:, None], w, 1)
    return f


def rainbow(p, stripes, x0, y0, bend):
    """colour by distance to an arc, sampled from the sheet's own stripes"""
    def f(h, w):
        y, x = np.mgrid[:h, :w]; s = (y / h * len(stripes) + bend * ((x / w - .5) ** 2) * 4).astype(int).clip(0, len(stripes) - 1); return np.array(stripes, float)[s]
    return f


STRIPES = [(184, 24, 40), (216, 120, 24), (208, 184, 24), (40, 176, 32), (24, 104, 240), (40, 40, 248), (104, 32, 200)]
GOLD = vgrad((255, 248, 160), (248, 216, 56), (216, 160, 16), (248, 224, 96))


def extrude(p, t, cx, cy, size, maxw, depth, **kw):
    """gold letters with a brown side, like the original logo"""
    for i in range(depth, 0, -1): p.draw(t, cx + i, cy + i, size, (96 + 6 * (depth - i), 64 + 4 * (depth - i), 24), LIL, (56, 40, 16) if i == depth else None, maxw=maxw, **kw)
    p.draw(t, cx, cy, size, GOLD, LIL, (112, 80, 16), maxw=maxw, **kw)


def cloud(p, t, cx, cy, w, h):
    """puffy white letters"""
    a = mask_text(t, LIL, 40, track=2, fit=(w - 4, h))
    a = np.pad(a, 3); h, w = a.shape; rnd = np.random.RandomState(7); im = Image.new('L', (w * 4, h * 4)); d = ImageDraw.Draw(im)
    for y, x in zip(*np.where(a > .75)):
        if (x + 2 * y) % 5 == 0 or rnd.rand() < .12: r = rnd.randint(7, 11); d.ellipse([x * 4 + 2 - r, y * 4 + 2 - r, x * 4 + 2 + r, y * 4 + 2 + r], 255)
    b = np.maximum(np.asarray(im).reshape(h, 4, w, 4).mean((1, 3)) / 255, a); m = b > .5
    s = np.pad(m, 1)[2:, 2:] & m; img = np.where(s[..., None], (248., 248, 248), (168., 176, 200)); dots = m & (rnd.rand(h, w) < .1); img[dots] = (216, 220, 232)
    p.put(int(cx - w / 2), int(cy - h / 2), img, m)


def rounds(p):
    """cup sheets: four paper tags"""
    for (x, y), t, c, e in (((1, 192), 'Round 1', (240, 136, 24), (136, 64, 0)), ((128, 192), 'Round 2', (112, 208, 32), (32, 104, 0)),
                            ((1, 224), 'Semifinal', (80, 104, 232), (24, 24, 136)), ((128, 224), 'Final', (240, 88, 72), (152, 16, 16))):
        box = (x + 9, y + 3, 48, 23); X, Y, w, h = p.wipe(box, k=(9, 9), t=20)
        p.draw(t, x + 32, Y + h / 2, 12, e, ROUND, maxw=50, dy=-.09)


def cup_sheets(r):
    P = lambda i, row=1: Pic(r, i * 0x10800 + 0x30c00, 256, 256, r, i * 0x10800 + 0x30800 + 512 * row)
    out = []
    for i in range(12):
        p = P(i, 0); rounds(p); p.save(); p = P(i)
        if i in (0, 4):
            f = [(6, 14, 36, 36), (70, 14, 36, 36), (134, 14, 36, 36), (198, 14, 36, 36), (6, 79, 45, 32)]
            relabel(p, list(zip(f, (('MO', 'RR', 'IS', 'ON') if i == 0 else ('BI', 'LL', "Y'", 'S')) + ('CUP',))), 24, k=(13, 13))
        elif i in (1, 6):
            f = [(x + 6, y + 10, 50, 44) for x, y in ((1, 0), (64, 0), (128, 0), (192, 0), (1, 64))]
            if i == 6: f = [(x + 4, y + 14, 58, 40) for x, y in ((1, 0), (72, 0), (144, 0), (1, 72))]
            if i == 6:
                for x, y, w, h in f: p.wipe((x, y, w, h), light=True, k=(11, 11), t=14); p.wipe((x, y, w, h), k=(9, 9), t=14)
            relabel(p, list(zip(f, ('SUE', 'T', 'OW', 'N', 'CUP') if i == 1 else ('LU', 'T', 'E', 'CUP'), [{'at': (b[0] + b[2] / 2, b[1] + b[3] / 2 + (i == 6))} for b in f])), 24, light=i == 6,
                    col=(248, 248, 240) if i == 6 else DARK, edge=(56, 48, 72) if i == 6 else None, maxw=44, k=(11, 11))
        elif i == 2:
            f = [(x + 18, y + 4, 28, 22) for x, y in ((1, 0), (72, 0), (144, 0), (1, 56), (72, 56), (144, 56), (1, 112))]
            p.wipe((14, 119, 44, 20), t=20); relabel(p, list(zip(f, ('G', 'RE', 'A', 'TE', 'S', 'T', 'CUP'))), 17, t=22, grow=1)
        elif i in (3, 10):
            f = [(x + 10, 10, 25, 34) for x in (48, 96, 144, 192)] + [(10, 65, 26, 38)]
            relabel(p, list(zip(f, (('I', 'SS', 'I', 'E') if i == 3 else ('HO', 'NE', 'S', 'T')) + ('CUP',))), 20, col=(120, 40, 40) if i == 3 else (40, 72, 80), maxw=27, paper=True)
        elif i == 5:
            p.wipe((14, 14, 216, 44), hit=lambda a: np.abs(a - (80, 88, 184)).sum(2) > 40, grow=1); p.draw('GOLDEN CUP', 121, 37, 38, GOLD, LIL, (40, 24, 0), maxw=196, track=1)
        elif i == 7:
            p.erase((0, 8, 256, 80)); p.draw('ROOKIE TOWN CUP', 128, 48, 60, rainbow(p, STRIPES, 0, 0, 1.2), LIL, (32, 32, 72), track=3, fit=(240, 56))
        elif i == 8:
            p.erase((0, 0, 224, 64)); cloud(p, 'DON', 32, 30, 58, 40); cloud(p, 'CITY', 103, 28, 72, 40); cloud(p, 'CUP', 186, 24, 58, 36)
        elif i == 9:
            f = [(12, 12, 32, 40), (53, 12, 30, 40), (92, 12, 32, 40), (132, 12, 32, 40), (173, 12, 62, 40)]
            relabel(p, list(zip(f, ('O', 'RI', 'GI', 'N', 'CUP'))), 30, k=(17, 17))
        elif i == 11:
            q = P(i); p.erase((0, 0, 176, 104)); strip = np.full((48, 320), p.tr, np.uint8); keep = p.ix; p.ix = strip; p.hit = np.zeros(strip.shape, bool)
            extrude(p, 'VERY BEST CUP', 154, 21, 44, 296, 5, track=2, skew=.2); s = p.ix; p.ix = keep; p.hit = np.zeros(keep.shape, bool)
            p.ix[0:48, 1:160] = s[:, :159]; p.ix[56:104, 1:160] = s[:, 152:311]   # the game overlaps the halves by 7 pixels
        p.save(); out.append(p.image())
    return out


def overview(r):
    """small cup names of the tournament screens: one 512 x 240 sheet, a palette per name"""
    im = {}
    def at(k): p = Pic(r, 0, 512, 240, r, 0x1e000 + 512 * k); im[k] = p; return p
    def cells(row, f, words, size, **kw): p = at(row); relabel(p, list(zip(f, words)), size, **kw); p.save()
    cells(0, [(1, 8, 20, 18), (24, 16, 20, 18), (47, 8, 20, 18), (70, 15, 20, 18), (93, 11, 25, 17)], ('MO', 'RR', 'IS', 'ON', 'CUP'), 13)
    cells(1, [(3 + 26 * i, 52, 20, 18) for i in range(4)] + [(105, 52, 21, 18)], ('SUE', 'T', 'OW', 'N', 'CUP'), 12)
    cells(2, [(10, 98, 14, 11), (25, 108, 14, 11), (41, 98, 14, 11), (57, 108, 14, 11), (73, 98, 14, 11), (88, 108, 14, 11), (99, 98, 27, 12)], ('G', 'RE', 'A', 'TE', 'S', 'T', 'CUP'), 9, k=(7, 7), t=22)
    cells(3, [(4 + int(25.6 * i), 149, 18, 22) for i in range(4)] + [(107, 148, 18, 26)], ('I', 'SS', 'I', 'E', 'CUP'), 14, col=(120, 40, 40), maxw=18, paper=True)
    cells(4, [(3, 199, 19, 18), (26, 202, 19, 19), (48, 204, 19, 19), (70, 204, 19, 19), (93, 203, 25, 18)], ('BI', 'LL', "Y'", 'S', 'CUP'), 13)
    p = at(5); p.wipe((160, 4, 92, 18), hit=lambda a: np.abs(a - (80, 88, 184)).sum(2) > 40); p.draw('GOLDEN CUP', 206, 13, 17, GOLD, LIL, (40, 24, 0), maxw=88); p.save()
    cells(6, [(132 + 32 * i, 54, 25, 20) for i in range(4)], ('LU', 'T', 'E', 'CUP'), 14, light=True, col=(248, 248, 240), edge=(56, 48, 72))
    p = at(7); p.erase((128, 96, 128, 40)); p.draw('ROOKIE TOWN CUP', 192, 115, 28, rainbow(p, STRIPES, 0, 0, 1.2), LIL, fit=(124, 28)); p.save()
    p = at(8); p.erase((128, 144, 128, 32)); p.draw('DONDON CITY CUP', 192, 160, 20, (232, 232, 232), LIL, (152, 152, 152), fit=(122, 20)); p.save()
    cells(9, [(159, 195, 12, 16), (176, 195, 14, 16), (194, 195, 14, 16), (212, 195, 12, 16), (229, 195, 25, 16)], ('O', 'RI', 'GI', 'N', 'CUP'), 14)
    cells(10, [(262 + int(24.6 * i), 6, 17, 21) for i in range(5)], ('HO', 'NE', 'S', 'T', 'CUP'), 13, col=(40, 72, 80), maxw=18, paper=True)
    p = at(11); p.erase((256, 48, 128, 38)); extrude(p, 'VERY BEST', 310, 58, 20, 92, 2, skew=.2); extrude(p, 'CUP', 362, 76, 18, 40, 2, skew=.2); p.save()
    p = at(12); p.erase((256, 96, 128, 40)); p.draw('Basic Course', 318, 116, 28, vgrad((56, 184, 136), (96, 224, 120), (232, 240, 96)), LIL, (16, 40, 16), maxw=112); p.save()
    for i, (t, c) in enumerate((('Round 1', (200, 96, 16)), ('Round 2', (56, 144, 0)), ('Semifinal', (32, 48, 176)), ('Final', (192, 32, 32)))):
        p = at((13, 14, 15, 15)[i]); p.wipe((386, 16 * i + 1, 44, 14), t=20); p.draw(t, 408, 16 * i + 8, 11, c, ROUND, maxw=45); p.save()
    return im


def bevel_logo(p, t, x, y, w, h, size, lines, rise=0, sq=1):
    """orange letters, light top-left edge, dark shade, navy line, blue rim, speed lines: the original logo's layers"""
    a = np.zeros((h, w)); X = 7
    for i, c in enumerate(t):
        m = mask_text(c, LIL, size * (1.12 if i == 0 else 1), skew=.22); m = mask_text(c, LIL, size * (1.12 if i == 0 else 1), skew=.22, fit=(max(8, round(m.shape[1] * sq)), m.shape[0])); mh, mw = m.shape; Y = max(5, int(h / 2 - mh / 2 + (3 if i % 2 else -3) - rise * (i / max(1, len(t) - 1) - .5)))
        mh = min(mh, h - 5 - Y); mw = min(mw, w - 5 - X); a[Y:Y + mh, X:X + mw] = np.maximum(a[Y:Y + mh, X:X + mw], m[:mh, :mw]); X += mw - 1
    m = a > .5; img = np.zeros((h, w, 3)); on = np.zeros((h, w), bool)
    lay = lambda k, c: (img.__setitem__(k, c), on.__setitem__(k, True))
    lay(win(m.astype(int), 9, 9, np.max) > 0, (0, 0, 88)); lay(win(m.astype(int), 7, 7, np.max) > 0, (24, 88, 248)); lay(win(m.astype(int), 3, 3, np.max) > 0, (0, 0, 64))
    lay(m, (248, 176, 0)); sh = lambda d: np.roll(m, (d, d), (0, 1))
    lay(m & ~sh(1), (248, 232, 128)); lay(m & ~sh(-1), (176, 104, 0))
    for lx, ly, n in lines:   # speed lines
        for dy, c in ((-1, (0, 0, 72)), (0, (40, 112, 248)), (1, (0, 0, 72))):
            k = np.zeros((h, w), bool); k[ly + dy, lx:min(w - 1, lx + n - abs(dy))] = True; lay(k, c)
    p.erase((x, y, w, h)); p.put(x, y, img, on); return X


def title(o):
    before = Pic(o, 0x25c00, 256, 256, o, 0); p = Pic(o, 0x25c00, 256, 256, o, 0)
    eye = before.ix[45:57, 190:206].copy()
    a = bevel_logo(p, 'MONSTER', 0, 0, 256, 89, 66, [(60, 22, 30), (112, 60, 34), (170, 30, 26), (205, 66, 40), (215, 74, 34)], 10, .82)
    b = bevel_logo(p, 'RACE', 0, 92, 175, 66, 62, [(120, 20, 40), (128, 42, 44), (30, 52, 30)], 4); p.save()
    q = Pic(o, 0x25c00, 256, 256, o, 512)
    relabel(q, [((102, 211, 84, 18), 'NEW GAME'), ((102, 235, 84, 18), 'CONTINUE'), ((6, 235, 84, 18), 'VERSUS')], 15, col=(48, 48, 24), k=(13, 13), t=24); q.save()
    return p, q, before


def pages(c, o0, o1):
    """BACKCG: menu backdrop with the washed-out logo, album pages"""
    for i, cells in ((2, [((66, 25, 82, 16), 'Previous', (56, 40, 152)), ((174, 25, 84, 16), 'Next', (56, 40, 152)), ((30, 204, 70, 16), 'Exit', (72, 40, 160))]),):
        p = Pic(c, i * 0x13000 + 0x200, 320, 240, c, i * 0x13000)
        for b, t, col in cells: p.wipe(b, k=(15, 15), t=14); p.draw(t, b[0] + b[2] / 2, b[1] + b[3] / 2 + .5, 14, col)
        p.save(); a = p
    # menu backdrop: title picture faded to 46 %, logo to 65 % (measured on the original)
    p = Pic(c, 0x200, 320, 240, c, 0); bg = rgb15(o0, 0x400, 320 * 240)[0].reshape(240, 320, 3) * .47 + 98.; layer = [np.full((240, 320, 3), -1.) for _ in 'ab']
    for L, o in zip(layer, (o0, o1)):
        q = Pic(o, 0x25c00, 256, 256, o, 0)
        for (x, y, w, h), X, Y in (((0, 0, 256, 89), 32, 16), ((0, 90, 176, 68), 104, 90), ((0, 158, 84, 74), 37, 84)):
            m = ~q.clear[q.ix[y:y + h, x:x + w]]; L[Y:Y + h, X:X + w][m] = q.rgb((x, y, w, h))[m] * .7 + 57
    old, new = (L[..., 0] >= 0 for L in layer); p.put(0, 0, np.where(new[..., None], layer[1], bg), win(old.astype(int), 3, 3, np.max).astype(bool) | new); p.save()
    p = Pic(c, 3 * 0x13000 + 0x200, 320, 240, c, 3 * 0x13000)
    for b in ((48, 18, 54, 16), (44, 34, 58, 16)): p.wipe(b, hit=lambda a: (np.abs(a - np.median(a, 1, keepdims=True)).sum(2) > 48), grow=2)
    p.draw('Species', 74, 26, 14, (24, 232, 128), edge=(16, 48, 144)); p.draw('Ability', 74, 41, 14, (240, 184, 48), edge=(16, 48, 144)); p.save()
    return a, p


# ---- PARTS.BIN: 4-bit label sheet. Sprite table in the executable: u16 x, u16 y, u16 clut x, u16 clut y, u8 w, u8 h
SPR = 0x80082778
LABEL = {29: 'Monster', 30: 'Speed', 31: 'Stamina', 32: 'Power', 33: 'Calm', 34: 'Traits', 35: 'To Next', 36: 'What now?', 37: 'Best Time', 38: 'Skill', 39: 'Level', 40: 'Info',
         41: 'Species', 42: 'Money', 43: 'Ability', 44: 'You', 45: 'Qty', 46: 'Group', 47: 'Items', 48: 'Records', 49: 'Player 1', 50: 'Player 2'}
TERRAIN = ['Lawn', 'Bush', 'Sand', 'Stone', 'Swamp', 'Pond', 'Ice', 'Snow', 'Ashes', 'Lava', 'Hurdles', 'Iron', 'Torches', 'Balance', 'Bridge', 'Rocks', 'START', 'GOAL']
ICON = {6: 'Gr', 7: 'St', 8: 'Wa', 9: 'Ic', 10: 'Fi', 11: 'Ju', 12: 'Ba', 13: 'Gu'}


def label_bits(t):
    """12px font -> pixel rows; bit 1 = letter, 2 = outline"""
    w = width(t) + 1; g = np.zeros((14, w + 1), int); x = 1
    for c in t:
        adv, rows = GLYPH[c]
        for y, r in enumerate(rows):
            for k, v in enumerate(r):
                if v == '#' and y < 13: g[y + 1, x + k] = 1
        x += adv
    o = win(g, 3, 3, np.max); return np.where(g, 1, np.where(o, 2, 0))


def parts(d, e):
    d = bytearray(d); nib = np.frombuffer(bytes(d[:0x8000]), np.uint8); px = np.stack([nib & 15, nib >> 4], 1).reshape(256, 256).copy()
    rec = lambda i: struct.unpack('<HHHHBB', e.read(SPR + 10 * i, 10)); pal = lambda cy: rgb15(d, 0x8000 + (cy - 448) * 32, 16)
    near = lambda cy, c: min((k for k in range(1, 16) if not pal(cy)[1][k]), key=lambda k: np.abs(pal(cy)[0][k] - c).sum())
    rects = [((rec(i)[0] - 320) * 4, rec(i)[1] - 256, rec(i)[4], rec(i)[5]) for i in range(87)]
    for i in LABEL: x, y, w, h = rects[i]; px[y:y + h, x:x + w] = 0
    rowsy = [88, 104, 120, 136, 152, 168, 184, 200]; lim = [128] * 5 + [104] * 2 + [96]; cur = [0] * 8
    for i in sorted(LABEL, key=lambda i: -width(LABEL[i])):
        b = label_bits(LABEL[i])[1:14]; w = b.shape[1]; w += -w % 4; k = next(k for k in range(8) if cur[k] + w <= lim[k]); x, y = cur[k], rowsy[k]; cur[k] += w
        cy = rec(i)[3]; t = px[y:y + 13, x:x + b.shape[1]]; t[b == 1] = near(cy, (248, 248, 248)); t[b == 2] = near(cy, (24, 16, 24))
        e.write(SPR + 10 * i, struct.pack('<HHHHBB', 320 + x // 4, 256 + y, 0x170, cy, w, 13))
    x, y, w, h = rects[51]; px[y:y + h, x:x + w] = 0
    cy = rec(51)[3]; m = mask_text('TIME', ROUND, 9); m = m[:8, :24] > .45; o = win(np.pad(m, ((0, 8 - m.shape[0]), (0, 24 - m.shape[1]))).astype(int), 3, 3, np.max) > 0
    t = px[y:y + 8, x:x + 24]; t[o] = near(cy, (72, 24, 24)); t[:m.shape[0], :m.shape[1]][m] = near(cy, (248, 232, 224))
    for i, s in enumerate(TERRAIN):
        x, y, w, h = rects[64 + i]; b = label_bits(s); bw = b.shape[1]; assert bw <= 48, s
        t = px[y:y + 16, x:x + 48]; t[:] = 13; q = t[1:15, (48 - bw) // 2:][:, :bw]; q[b == 2] = 0; q[b == 1] = 15
    for i, s in ICON.items():
        x, y, w, h = rects[i]; cy = rec(i)[3]; P, clear = pal(cy); t = px[y:y + 16, x:x + 16]; lum = P @ (.3, .59, .11); hole = (lum[t] < 80) & ~clear[t]; edge = lum[t] < 0
        src = t.copy()
        for _ in range(8):   # old kana -> most common neighbour colour
            for yy, xx in zip(*np.where(hole)):
                nb = [src[a, b] for a in range(max(0, yy - 1), min(16, yy + 2)) for b in range(max(0, xx - 1), min(16, xx + 2)) if not hole[a, b]]
                if nb: src[yy, xx] = max(set(nb), key=nb.count); hole[yy, xx] = False
        t[:] = src; b = label_bits(s); b = b[1:12]; bw = b.shape[1]; q = t[1:12, max(0, (16 - bw) // 2):][:, :bw]; b = b[:, :q.shape[1]]
        q[b == 2] = near(cy, (32, 32, 32)); q[b == 1] = near(cy, (248, 248, 248))
    f = px.reshape(-1, 2); d[:0x8000] = (f[:, 0] | f[:, 1] << 4).astype(np.uint8).tobytes(); return bytes(d)


# ---- shop signs in the map tilesets (768 x 252, palette and pixels at the start of each event block)
PLAQUE = [((224, 128, 24), (184, 88, 8)), ((120, 128, 216), (72, 80, 168)), ((136, 208, 56), (88, 152, 24)), ((208, 216, 40), (152, 160, 16)), ((224, 128, 24), (184, 88, 8))]


def sign_templates():
    """[(key box, original RGB, new RGB, mask)] from tilesets 0, 1 and 19"""
    ev = text.events(); out = []
    S = lambda n: Pic(bytearray(text.section(ev[n], 0)), 0x600, 768, 252, text.section(ev[n], 0))
    def add(n, box, f): p = S(n); old = p.rgb(box); was = p.ix.copy(); f(p); x, y, w, h = box; new = p.rgb(box); out.append((old, new, (p.hit | (was != p.ix))[y:y + h, x:x + w], p.clear[p.ix[y:y + h, x:x + w]], p.clear[was[y:y + h, x:x + w]]))
    def race(p): p.rows((291, 18, 64, 15), lambda a: a.max(2) < 90); p.rows((291, 18, 64, 15), lambda a: np.abs(a - np.median(a, 1, keepdims=True)).sum(2) > 60); p.draw('RACES', 324, 25, 14, (40, 40, 40), LIL, skew=.25, track=2, fit=(56, 13))
    def plates(p, x, y, w, h, dy):
        for i, c in enumerate('RANCH'):
            X, X1 = x + w * i // 5, x + w * (i + 1) // 5; Y = y + dy[i]; img = np.full((h, X1 - X, 3), PLAQUE[i][0], float); img[[0, -1]] = PLAQUE[i][1]; img[:, [0, -1]] = PLAQUE[i][1]
            p.put(X, Y, img, np.ones(img.shape[:2], bool)); g = GLYPH[c][1][1:10]
            for yy, r in enumerate(g):
                for xx, v in enumerate(r):
                    if v == '#': gx = X + (X1 - X - 6) // 2 + xx; p.put(gx, Y + (h - 9) // 2 + yy, np.full((1, 2, 3), 40.), np.ones((1, 2), bool))
    def ranch(p): p.erase((281, 36, 64, 24)); plates(p, 281, 37, 63, 16, (4, 0, 2, 5, 3))
    def shop(p):
        p.wipe((280, 64, 54, 18), k=(17, 17), t=18, grow=1)
        p.wipe((329, 61, 8, 10), hit=lambda a: (a[..., 2] > a[..., 0] + 30) | (a.max(2) < 60) & (a[..., 0] < 50), grow=0)
        for i, c in enumerate('SHOP'): p.draw(c, 287 + 12.5 * i, 73, 19, ((184, 24, 40), (24, 56, 176))[i & 1], LIL)
    def mix(p): x = 432 if p.t == 1 else 408; y = 0 if p.t == 1 else 60; b = (x + 7, y + 6, 35, 10); p.rows(b, (lambda a: a.max(2) < 90) if p.t else (lambda a: a.min(2) > 150)); p.draw('MIX', x + 27, y + 11, 12, (40, 40, 40) if p.t else (248, 248, 240), LIL, track=3, fit=(28, 9))
    def tagged(n): 
        def f(p): p.t = n; mix(p)
        return f
    add(1, (264, 6, 96, 30), race); add(1, (264, 36, 96, 24), ranch); add(1, (264, 60, 96, 24), shop); add(1, (432, 0, 48, 24), tagged(1)); add(0, (408, 60, 48, 24), tagged(0))
    add(19, (103, 9, 58, 17), lambda p: plates(p, 103, 9, 58, 17, (0,) * 5))
    return out


def signs(sec, tpl, log=None):
    """replace every known sign in a tileset section"""
    p = Pic(bytearray(sec), 0x600, 768, 252, sec); full = p.pal[p.ix].astype(np.int16); hits = 0
    for n, (old, new, m, gone, air) in enumerate(tpl):
        h, w = m.shape; ys, xs = np.where(m & ~air); pick = np.linspace(0, len(ys) - 1, 60).astype(int); ys, xs = ys[pick], xs[pick]
        ok = np.ones((252 - h + 1, 768 - w + 1), bool)
        for y, x in list(zip(ys, xs))[::7]: ok &= np.abs(full[y:252 - h + y + 1, x:768 - w + x + 1] - old[y, x]).sum(2) < 170
        for Y, X in zip(*np.where(ok)):
            if np.abs(full[Y + ys, X + xs] - old[ys, xs]).sum(1).mean() > 60: continue
            v = p.ix[Y:Y + h, X:X + w]
            if not p.clear[v[air]].any() and gone[m].any():   # painted on a wall: take the wall from the best-matching place
                bare = air & ~win((~air).astype(int), 3, 3, np.max).astype(bool); by, bx = np.where(bare); gy, gx = np.where(m & gone); best = None; wall = np.isin(np.arange(256), v[bare])
                for dy in range(-Y, 252 - h - Y + 1):
                    for dx in range(-X, 768 - w - X + 1):
                        if abs(dy) < h and abs(dx) < w: continue
                        c = p.ix[Y + dy:Y + dy + h, X + dx:X + dx + w]
                        if best and np.abs(p.pal[c[by[::9], bx[::9]]] - p.pal[v[by[::9], bx[::9]]]).sum(1).mean() > best[0] * 1.5 or p.clear[c[gy, gx]].any(): continue
                        e = np.abs(p.pal[c[by, bx]] - p.pal[v[by, bx]]).sum(1).mean()
                        if not best or e < best[0]: best = e, c.copy()
                f = best[1][gy, gx]; f[~wall[f]] = np.bincount(v[bare]).argmax(); v[gy, gx] = f
            elif gone[m].any(): v[m & gone] = p.tr
            p.put(X, Y, new, m & ~gone); hits += 1
            if log is not None: log.append((n, X, Y))
    p.save(); return bytes(p.buf), hits


def _signs(sec): return signs(sec, _signs.tpl)


def _init(): _signs.tpl = sign_templates()


def tilesets(secs):
    """{section: section with English signs}"""
    from multiprocessing import Pool
    u = sorted(set(secs))
    with Pool(8, _init) as pool: r = pool.map(_signs, u, 2)
    print(f'signs: {sum(n for _, n in r)} in {sum(n > 0 for _, n in r)} of {len(u)} tilesets'); return {a: b for a, (b, _) in zip(u, r)}


def apply(repl, rd, e):
    r = bytearray(rd('RACE.BIN')); cup_sheets(r); overview(r); repl['/DATA/RACE.BIN'] = bytes(r)
    a = np.pad(mask_text('The End', ROUND, 19), 2); a = np.pad(a, (((24 - a.shape[0]) // 2, 0), ((112 - a.shape[1]) // 2, 0))); a = np.pad(a, ((0, 24 - a.shape[0]), (0, 112 - a.shape[1])))
    v = np.where(a > .3, (6 + a * 9).astype(int), np.where(win(a, 3, 3, np.max) > .4, 1, 0)); v = np.where(a > .85, 15, v).reshape(-1, 2)
    e.write(0x800802ac, (v[:, 0] | v[:, 1] << 4).astype(np.uint8).tobytes())   # last screen, 112 x 24 in the executable
    o = bytearray(rd('OPENGRP.BIN')); title(o); repl['/DATA/OPENGRP.BIN'] = bytes(o)
    c = bytearray(rd('BACKCG.BIN')); pages(c, rd('OPENGRP.BIN'), o); repl['/DATA/BACKCG.BIN'] = bytes(c)
    repl['/DATA/PARTS.BIN'] = parts(rd('PARTS.BIN'), e)
    m = bytearray(rd('MCX.BIN')); t = ''.join(chr(ord(c) + 0xfee0) if c != ' ' else '\u3000' for c in 'Monster Race PocketStation').encode('cp932')
    m[4:68] = t.ljust(64, b'\0'); repl['/DATA/MCX.BIN'] = bytes(m)   # memory card title of the PocketStation application


if __name__ == '__main__':
    rd = lambda n: open(text.ORIG + 'DATA/' + n, 'rb').read(); G = text.ROOT + '/work/g/'
    r = bytearray(rd('RACE.BIN')); im = cup_sheets(r); S = Image.new('RGB', (258 * 4, 170 * 3 + 200), (60, 60, 60))
    for i, a in enumerate(im): S.paste(a.crop((0, 0, 256, 168)), (i % 4 * 258, i // 4 * 170))
    S.paste(Pic(r, 0x30c00, 256, 256, r, 0x30800).image().crop((0, 188, 256, 256)).resize((768, 204), 0), (0, 510)); S.save(G + 'new_cups.png')
    q = overview(r); S = Image.new('RGB', (1300, 720), (255, 0, 255))
    for k, b in {0: (0, 0, 128, 40), 1: (0, 48, 128, 80), 2: (0, 96, 128, 140), 3: (0, 144, 128, 180), 4: (0, 192, 128, 228), 5: (128, 0, 256, 28), 6: (128, 48, 256, 80), 7: (128, 96, 256, 136), 8: (128, 144, 256, 176), 9: (128, 192, 256, 216), 10: (256, 0, 384, 36), 11: (256, 48, 384, 88), 12: (256, 96, 384, 136), 13: (384, 0, 432, 16), 14: (384, 16, 432, 32), 15: (384, 32, 432, 64)}.items():
        a = Pic(r, 0, 512, 240, r, 0x1e000 + 512 * k).image().crop(b); S.paste(a.resize((a.width * 3, a.height * 3), 0), (b[0] * 3, b[1] * 3))
    S.save(G + 'new_overview.png')
    o = bytearray(rd('OPENGRP.BIN')); p, m, _ = title(o); S = Image.new('RGB', (1032, 516)); S.paste(p.image().resize((512, 512), 0), (0, 0)); S.paste(m.image().resize((512, 512), 0), (516, 0)); S.save(G + 'new_title.png')
    c = bytearray(rd('BACKCG.BIN')); a, b = pages(c, rd('OPENGRP.BIN'), o); S = Image.new('RGB', (644, 480)); S.paste(a.image().resize((640, 480), 0).crop((0, 0, 640, 100)), (0, 0)); S.paste(a.image().resize((640, 480), 0).crop((0, 380, 640, 480)), (0, 100)); S.paste(b.image().resize((640, 480), 0).crop((0, 0, 400, 220)), (0, 200)); S.save(G + 'new_pages.png')
    T = sign_templates(); S = Image.new('RGB', (1000, 760), (90, 90, 90))
    y = 0
    for old, new, *_ in T:
        for j, v in enumerate((old, new)): v = Image.fromarray(v.astype(np.uint8)); S.paste(v.resize((v.width * 5, v.height * 5), 0), (j * 500, y))
        y += v.height * 5 + 4
    S.save(G + 'new_signs.png')
