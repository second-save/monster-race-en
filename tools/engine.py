"""Executable hooks: proportional Latin text. Exe = bytearray wrapper with write-once checks."""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mips import asm
from font import GLYPH
from text import EXTRA, enc
BASE = 0x80010000 - 0x800
CAVE, CAVE_END = 0x800572cc, 0x800577f8     # a function nothing calls (no jal, pointer or lui/addiu pair reaches it)


class Exe:
    def __init__(self, data): self.orig = bytes(data); self.d = bytearray(data); self.done = bytearray(len(data)); self.cave = CAVE

    def read(self, a, n): return self.orig[a - BASE:a - BASE + n]

    def write(self, a, b):
        o = a - BASE
        assert 0x800 <= o and o + len(b) <= len(self.d), hex(a)
        assert not any(self.done[o:o + len(b)]), f'written twice: {a:#x}'
        self.d[o:o + len(b)] = b; self.done[o:o + len(b)] = b'\1' * len(b)

    def alloc(self, b, align=4):
        a = -(-self.cave // align) * align; assert a + len(b) <= CAVE_END, 'cave full'
        self.write(a, b); self.cave = a + len(b); return a

    def code(self, a, src, end=None):
        b = asm(src, a)
        if end: assert a + len(b) <= end, (hex(a), len(b), end - a); b = b.ljust(end - a, b'\0')
        self.write(a, b)

    def hook(self, src):
        """assemble src into the cave, return its address"""
        a = -(-self.cave // 4) * 4; return self.alloc(asm(src, a))


def cells():
    """glyph index (code - 0x20) -> (advance, rows)"""
    out = {i: (0, []) for i in range(96)}
    for c, g in GLYPH.items():
        if len(c) == 1 and c != '’' and c != '‘':
            o = ord(EXTRA.get(c, c)); out[o - 0x20] = tuple(g)
    out[ord('_') - 0x20] = (GLYPH['0'][0], [])     # figure space: pads numbers
    return out


def font(data):
    """FONT.BIN: 64-byte palettes, then 256 lines of 256 4-bit pixels; two 2-bit fonts share the pixels"""
    d = bytearray(data)
    for i, (adv, rows) in cells().items():
        x0, y0 = (i & 31) * 8, 196 + (i >> 5) * 16
        for y, row in enumerate(rows):
            assert len(row.rstrip('.')) <= 8
            for x, p in enumerate(row):
                if p == '#':
                    o = 64 + (y0 + y + 1) * 128 + (x0 + x) // 2
                    assert not d[o] & 3 << 4 * (x & 1), 'font area in use'
                    d[o] |= 3 << 4 * (x & 1)
    return bytes(d)


def install(e):
    c = cells(); wid = e.wid = e.alloc(bytes(c[i][0] for i in range(96)))
    hi, lo = (wid + 0x8000) >> 16, wid & 0xffff
    e.code(0x800113e0, f"""
        addiu s0, s0, 1
        sll a1, a1, 8
        lbu v1, 0(s0)
        nop
        addu a0, a1, v1
        ori t0, zero, 0x824f
        subu v0, a0, t0
        sltiu v0, v0, 10
        bnez v0, 0x800114b8     ; fullwidth digit
        addiu a1, v1, -0x1f
        ori t0, zero, 0x8140
        beq a0, t0, 0x800114b8  ; fullwidth space -> figure space
        addiu a1, zero, 0x5f
        jal 0x800111d0
        nop
        lw v0, 0x7d4(gp)
        nop
        addiu v0, v0, 14
        sw v0, 0x7d4(gp)
        j 0x8001151c
        move s1, zero""", 0x80011438)
    e.code(0x800114b8, f"""
        sltiu v0, a1, 0xa0
        bnez v0, plain
        nop
        addiu a1, a1, -0x60
        plain: addiu a0, a1, -0x20
        sltiu v0, a0, 0x60
        beqz v0, 0x8001151c
        lui v1, {hi}
        addu v1, v1, a0
        lbu s1, {lo}(v1)
        beqz a0, adv
        nop
        jal 0x80011294
        nop
        adv: lw v0, 0x7d4(gp)
        nop
        addu v0, v0, s1
        sw v0, 0x7d4(gp)
        move s1, zero""", 0x8001151c)
    e.code(0x800111a8, """
        andi v0, a0, 31
        sll v0, v0, 1
        addiu v0, v0, 0x140
        sh v0, 0(a1)
        srl v1, a0, 5
        sll v1, v1, 4
        addiu v1, v1, 196
        jr ra
        sh v1, 0(a2)""", 0x800111d0)


def widths(e):
    """places that centred or sized text as characters x 14 pixels"""
    hi, lo = (e.wid + 0x8000) >> 16, e.wid & 0xffff
    e.width = W = e.hook(f"""
        move v0, zero
        next: lbu v1, 0(a0)
        addiu a0, a0, 1
        beqz v1, end
        sltiu t1, v1, 0x60
        bnez t1, latin
        addiu t2, v1, -0xc0
        sltiu t1, t2, 0x20
        bnez t1, latin
        addiu v1, v1, -0x60
        sltiu t1, v1, 0x20      ; control code
        bnez t1, next
        nop
        addiu a0, a0, 1
        j next
        addiu v0, v0, 14
        latin: lui t1, {hi}
        addu t1, t1, v1
        lbu t1, {lo - 32}(t1)
        j next
        addu v0, v0, t1
        end: jr ra
        nop""")
    frame = """
        addiu sp, sp, -24
        sw ra, 16(sp)
        sw a0, 20(sp)
        jal 0x80011588
        nop
        lw a0, 20(sp)
        jal %#x
        nop
        lw ra, 16(sp)
        nop                     ; load delay: ra still holds the old value here on the real CPU
        jr ra
        addiu sp, sp, 24"""
    cells7 = e.hook(f"""
        addiu sp, sp, -24
        sw ra, 16(sp)
        jal {W:#x}
        nop
        lw ra, 16(sp)
        addiu v0, v0, 6
        addiu v1, zero, 7
        divu v0, v1
        mflo v0
        jr ra
        addiu sp, sp, 24""")
    fmt_w, fmt_cells = e.hook(frame % W), e.hook(frame % cells7)
    for a in (0x80013b3c, 0x80013c94, 0x80016748, 0x800169b4, 0x800355ac): e.code(a, f'jal {W:#x}')
    e.code(0x80013b60, 'move a2, v0', 0x80013b78); e.code(0x80013ca4, 'nop', 0x80013cbc)      # race: names over the gauges
    e.code(0x8001677c, 'move v1, s3', 0x8001679c); e.code(0x800169c0, 'move v1, v0', 0x800169d0)   # staff roll
    e.code(0x80017a64, f'jal {fmt_w:#x}'); e.code(0x80017aa0, 'nop'); e.code(0x80017aac, 'move v1, v0', 0x80017ab8)
    e.code(0x800355b4, 'move v1, v0', 0x800355bc)                                             # town names on the map
    e.code(0x8001e450, f'jal {cells7:#x}'); e.code(0x80044bc4, f'jal {fmt_cells:#x}')         # choice box, race commentary


def names(e):
    """Nicknames: 1 byte per character everywhere; saves and scripts hold 7 bytes. Name entry: Latin grid, 7 characters."""
    # (record7 -> name13): a name cut to 7 characters by the save becomes the full species name again (species at +7)
    e.code(0x800271dc, """
        lbu t0, 7(a0)
        addiu t3, zero, 7
        sltiu t1, t0, 108
        beqz t1, copy
        sll t2, t0, 5
        sll t1, t0, 2
        subu t2, t2, t1
        lui t1, 0x8009
        addu t2, t2, t1
        addiu t2, t2, -0x4734
        move t4, zero
        cmp: addu v0, a0, t4
        lbu v0, 0(v0)
        addu v1, t2, t4
        lbu v1, 0(v1)
        nop
        bne v0, v1, copy
        nop
        beqz v0, copy
        addiu t4, t4, 1
        bne t4, t3, cmp
        nop
        move a0, t2
        addiu t3, zero, 12
        copy: lbu v0, 0(a0)
        addiu a0, a0, 1
        sb v0, 0(a1)
        beqz v0, end
        addiu a1, a1, 1
        addiu t3, t3, -1
        bnez t3, copy
        nop
        sb zero, 0(a1)
        end: jr ra
        nop""")
    cut = e.hook("""
        addiu t3, zero, 7
        copy: lbu v0, 0(a0)
        addiu a0, a0, 1
        sb v0, 0(a1)
        beqz v0, end
        addiu a1, a1, 1
        addiu t3, t3, -1
        bnez t3, copy
        nop
        end: jr ra
        nop""")
    e.code(call(e, 0x80028e90, 0x80029208, 0x80027230), f'jal {cut:#x}')
    wid = e.wid; hi, lo = (wid + 0x8000) >> 16, wid & 0xffff
    # monster given by a script with an empty name: keep the species name already in the record
    own = e.hook("""
        lbu v0, 0(a1)
        nop
        beqz v0, end
        nop
        j 0x8007e0dc
        nop
        end: jr ra
        nop""")
    e.code(call(e, 0x80016d84, 0x80016e00, 0x8007e0dc), f'jal {own:#x}')
    N = 7
    e.code(0x80022758, 'nop'); e.code(0x80022f38, 'nop')                       # length = bytes, not bytes / 2
    e.code(0x80022790, f'sltiu v0, a1, {N}'); e.code(0x800227ac, f'''
        lui a0, 0x800a
        sw v0, 0x10(sp)
        jal {e.width:#x}
        addiu a0, a0, 0x61c8
        move a0, s0
        sll a2, a2, 3
        addu a2, a2, v0''')                                                     # cursor after the text
    e.code(0x80022d50, f'sltiu v0, v0, {N}'); e.code(0x80022d8c, f'addiu v1, zero, {N}')
    e.code(0x80022e4c, 'nop'); e.code(0x80022e54, 'nop')                       # voiced-mark keys are letters now
    e.code(0x80022f50, 'j 0x80022fa8\nnop'); e.code(0x80022fac, 'sb zero, -1(v0)')
    up = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ.-!?'; lo_ = "abcdefghijklmnopqrstuvwxyz'&  0123456789"
    p2 = 'é♪★♥×○…“”  +/=*#$:;,  ()<>@~_'.replace('~', ' ').replace('_', ' ')
    grid = (up + lo_)[:70].ljust(70) + p2.ljust(70)
    e.write(0x80080e44, b''.join(enc(c).ljust(3, b'\0') for c in grid))
    e.write(0x8008111c, b' ' * N + b'\0')                                       # "only spaces" test


def save_title(e):
    """memory card title: built with the game's strings, full-width digits and separators narrowed, then all widened to fullwidth Shift-JIS (32 characters at most)"""
    t = b''
    for i in range(96):
        c = chr(i + 0x20)
        t += (chr(ord(c) + 0xfee0).encode('cp932') if c.isalnum() or c in '.-!?:&+/=()' else b'\x81\x40') if c != "'" else b'\x81\x66'
    tab = e.alloc(t); hi, lo = (tab + 0x8000) >> 16, (tab + 0x8000 & 0xffff) - 0x8000
    f = e.hook(f"""
        addiu sp, sp, -24
        sw ra, 16(sp)
        jal 0x8007de1c
        nop
        move a0, s0
        move a1, s0
        col: lbu v0, 0(a0)
        addiu a0, a0, 1
        beqz v0, cold
        addiu v1, v0, -0x81
        sltiu v1, v1, 2
        beqz v1, colp
        nop
        lbu v1, 0(a0)
        addiu a0, a0, 1
        addiu a2, zero, 0x82
        beq v0, a2, colp
        addiu v0, v1, -0x1f
        addiu a2, zero, 0x40
        beq v1, a2, colp
        addiu v0, zero, 0x20
        addiu v0, zero, 0x3a
        colp: sb v0, 0(a1)
        j col
        addiu a1, a1, 1
        cold: sb zero, 0(a1)
        jal 0x8007e01c
        move a0, s0
        sltiu v1, v0, 33
        bnez v1, ok
        nop
        addiu v0, zero, 32
        ok: addu a0, s0, v0
        sll v0, v0, 1
        addu a1, s0, v0
        sb zero, 0(a1)
        next: beq a0, s0, end
        addiu a0, a0, -1
        addiu a1, a1, -2
        lbu v0, 0(a0)
        nop
        sltiu v1, v0, 0xa0
        bnez v1, low
        nop
        addiu v0, v0, -0x60
        low: addiu v0, v0, -0x20
        sll v0, v0, 1
        lui v1, {hi}
        addu v1, v1, v0
        lbu v0, {lo}(v1)
        lbu v1, {lo + 1}(v1)
        sb v0, 0(a1)
        j next
        sb v1, 1(a1)
        end: lw ra, 16(sp)
        nop
        jr ra
        addiu sp, sp, 24""")
    e.code(0x80029aa4, f'jal {f:#x}')


def call(e, lo, hi, fn):
    """address of the only jal fn in lo..hi"""
    j = struct.pack('<I', 0x0c000000 | (fn & 0x0fffffff) >> 2)
    at = [a for a in range(lo, hi, 4) if e.read(a, 4) == j]; assert len(at) == 1, at
    return at[0]
