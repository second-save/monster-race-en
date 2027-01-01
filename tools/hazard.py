"""Load-delay hazards in the code the patch adds: an instruction that reads a register right after the load that fills it still gets the old value
on the real CPU and in accurate emulators (PCSX-Redux hides it). Also follows a load in a branch delay slot to the branch target.
usage: hazard.py [BIN]; exit 1 if any."""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import text
from mips import REGS
from psxdisc import Disc
B = 0x80010000 - 0x800


def reads(w):
    op, rs, rt, fn = w >> 26, w >> 21 & 31, w >> 16 & 31, w & 63
    if op == 0: return {rt} if fn in (0, 2, 3) else {rs} if fn in (8, 9, 17, 19) else set() if fn in (16, 18) else {rs, rt}
    if op in (2, 3, 15): return set()
    if op in (4, 5, 40, 41, 43): return {rs, rt}     # beq bne, stores
    return {rs}


def target(w, a):
    op = w >> 26
    if op in (2, 3): return a & 0xf0000000 | (w & 0x3ffffff) << 2
    if op in (1, 4, 5, 6, 7): return a + 4 + ((w & 0xffff ^ 0x8000) - 0x8000) * 4


def main():
    new = Disc(sys.argv[1] if len(sys.argv) > 1 else text.ROOT + '/build/monster-race-en.bin').read('/SLPM_861.43')
    old = open(text.ORIG + 'SLPM_861.43', 'rb').read(); bad = n = 0
    W = lambda d, a: struct.unpack_from('<I', d, a - B)[0]
    for a in [x for lo, hi in ((0x80011000, 0x8007f000),) for x in range(lo, hi, 4)]:
        w = W(new, a); nxt = [a + 4]; t = target(W(new, a - 4), a - 4)
        if t and 0x80010000 <= t < 0x8007f000: nxt.append(t)
        if w >> 26 not in (32, 33, 35, 36, 37): continue
        for b in nxt:
            if W(old, a) == w and W(old, b) == W(new, b): continue
            n += 1; r = w >> 16 & 31
            if r and r in reads(W(new, b)): bad += 1; print(f'{a:#x} loads {REGS[r]}, read at {b:#x}')
    print(f'{bad} load-delay hazards in {n} added loads'); sys.exit(bad > 0)


assert reads(0x03e00008) == {31} and reads(0x8fbf0010) == {29} and reads(0) == {0}
if __name__ == '__main__': main()
