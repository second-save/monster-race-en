"""MIPS recon over an EXE: mre.py PROG imm VALUE | dis ADDR [N] | xref ADDR | cmp VALUE (slti/sltiu/li users, grouped by function-ish range)
PROG as in gh.py. xref resolves lui+addiu/lw/sw pairs, j/jal targets and data words."""
import os, sys
from capstone import Cs, CS_ARCH_MIPS, CS_MODE_MIPS32, CS_MODE_LITTLE_ENDIAN
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROGS = {'m': 'orig/SLPM_861.43'}
md = Cs(CS_ARCH_MIPS, CS_MODE_MIPS32 | CS_MODE_LITTLE_ENDIAN)

def load(prog):
    e = open(os.path.join(ROOT, 'work', PROGS[prog]), 'rb').read()
    return e[0x800:], int.from_bytes(e[0x18:0x1c], 'little')

def words(d):
    return [int.from_bytes(d[i:i + 4], 'little') for i in range(0, len(d) - 3, 4)]

def xref(d, base, target):
    ws = words(d); hi = {}; out = []
    for i, w in enumerate(ws):
        op, rs, rt, imm = w >> 26, w >> 21 & 31, w >> 16 & 31, w & 0xFFFF
        simm = imm - 0x10000 if imm & 0x8000 else imm
        a = base + i * 4
        if w == target: out.append((a, 'word'))
        if op in (2, 3) and (a & 0xF0000000 | (w & 0x3FFFFFF) << 2) == target: out.append((a, 'jal' if op == 3 else 'j'))
        if op == 15: hi[rt] = (imm << 16, i)
        elif op in (8, 9, 13) or 32 <= op <= 46:
            if rs in hi and i - hi[rs][1] < 40 and (hi[rs][0] + simm) & 0xFFFFFFFF == target: out.append((a, 'ref op%d' % op))
    return out

if __name__ == '__main__':
    d, base = load(sys.argv[1]); cmd = sys.argv[2]; v = int(sys.argv[3], 16)
    if cmd == 'dis':
        o = v - base
        for ins in md.disasm(d[o:o + 4 * int(sys.argv[4] if len(sys.argv) > 4 else 40)], v): print(f'{ins.address:08x}: {ins.mnemonic} {ins.op_str}')
    elif cmd == 'xref':
        for a, k in xref(d, base, v): print(hex(a), k)
    elif cmd == 'imm':
        for i, w in enumerate(words(d)):
            if 8 <= w >> 26 <= 14 and w & 0xFFFF == v:
                for ins in md.disasm(w.to_bytes(4, 'little'), base + i * 4): print(f'{ins.address:08x}: {ins.mnemonic} {ins.op_str}')
