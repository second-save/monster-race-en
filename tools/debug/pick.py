"""pick.py OUT RUN:FRAME ... [-z ZOOM]: named frames side by side, 2 per row, enlarged"""
import sys, os
from PIL import Image
a = sys.argv[1:]; z = 2
if '-z' in a: i = a.index('-z'); z = int(a[i + 1]); del a[i:i + 2]
R = os.path.dirname(os.path.abspath(__file__)) + '/../../work/run/'; f = []
for s in a[1:]:
    r, n = s.split(':'); im = Image.open(R + r + '/' + (f'f{int(n):06}.png' if n.isdigit() else n + '.png')).convert('RGB'); f.append(im.resize((320 * z, 240 * z), 0))
c = 4 if z == 1 else 3 if len(f) > 4 else 2; S = Image.new('RGB', (c * 324 * z, -(-len(f) // c) * 244 * z), (200, 0, 200))
for i, im in enumerate(f): S.paste(im, (i % c * 324 * z, i // c * 244 * z))
S.save(a[0])
