"""Texture sheets from a PCSX-Redux state. usage: vram.py STATE OUT.png [4|8]   (1024x512 words viewed as 4- or 8-bit pixels, two 256-line halves)"""
import sys
import numpy as np
from PIL import Image

def fields(b, at=0, end=None):
    end = len(b) if end is None else end
    def var(i):
        v = s = 0
        while True:
            c = b[i]; v |= (c & 127) << s; s += 7; i += 1
            if c < 128: return v, i
    while at < end:
        k, at = var(at); t = k & 7
        if t == 0: _, at = var(at)
        elif t == 1: at += 8
        elif t == 5: at += 4
        elif t == 2: n, at = var(at); yield k >> 3, at, n; at += n
        else: return

def vram(b):
    """state field 5 (GPU), subfield 3: 2 MB, video memory is its first half"""
    for f, a, n in fields(b):
        if f == 5: return next(b[x:x + 0x100000] for g, x, m in fields(b, a, a + n) if g == 3)

if __name__ == '__main__':
    a = np.frombuffer(vram(open(sys.argv[1], 'rb').read()), np.uint8).reshape(512, 2048)
    im = np.stack([a & 15, a >> 4], 2).reshape(512, 4096) * 17 if (sys.argv[3:] or ['4'])[0] == '4' else a
    Image.fromarray(im.astype(np.uint8)).save(sys.argv[2])
