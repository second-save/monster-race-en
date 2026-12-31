"""join.py OUT PNG.. : contact sheets side by side, two per row"""
import sys
from PIL import Image
I = [Image.open(p).convert('RGB') for p in sys.argv[2:]]; w = max(i.width for i in I) + 6; h = max(i.height for i in I) + 6
S = Image.new('RGB', (w * min(2, len(I)), h * -(-len(I) // 2)), (200, 0, 200))
for k, i in enumerate(I): S.paste(i, (k % 2 * w, k // 2 * h))
S.save(sys.argv[1])
