"""usage: dssheet.py OUT.png DIR [FIRST]   contact sheet of a ds.sh run"""
import glob, sys
from PIL import Image
f = [p for p in sorted(glob.glob(sys.argv[2] + '/*/frame_*.png')) if int(p[-9:-4]) >= int((sys.argv[3:] or ['0'])[0])]
assert f, 'no frames'; S = Image.new('RGB', (6 * 242, -(-len(f) // 6) * 182))
for i, p in enumerate(f): S.paste(Image.open(p).convert('RGB').resize((240, 180)), (i % 6 * 242, i // 6 * 182))
S.save(sys.argv[1]); print(len(f), f[0][-9:-4], f[-1][-9:-4])
