"""Latin glyphs from tools/font/latin12.txt. GLYPH[char] = (advance, 12 rows of column lists)"""
import os, re
GLYPH = {}
cur = None
for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'font/latin12.txt'), encoding='utf8'):
    l = l.rstrip('\n')
    m = re.fullmatch(r'(<pad>|<sp>|\S) (\d+)', l)
    if m: cur = [int(m[2]), [''] * 12]; GLYPH[{'<sp>': ' '}.get(m[1], m[1])] = cur; continue
    m = re.fullmatch(r'(\d+)(?:-(\d+))?:([.#]+)', l.strip())
    if m:
        for r in range(int(m[1]), int(m[2] or m[1]) + 1): cur[1][r] = m[3]
def _add(c, adv, rows): GLYPH[c] = [adv, [''] * (12 - len(rows)) + rows if len(rows) == 12 else rows]
_add('×', 6, ['', '', '', '', '#...#', '.#.#.', '..#..', '.#.#.', '#...#', '', '', ''])
_add('○', 8, ['', '', '.#####.', '#.....#', '#.....#', '#.....#', '#.....#', '#.....#', '.#####.', '', '', ''])
_add('¥', 6, ['', '', '#...#', '.#.#.', '#####', '..#..', '#####', '..#..', '..#..', '', '', ''])
def width(t): return sum(14 if '\u3000' <= c or c in '『』◎△→' else GLYPH[{'’': "'", '‘': "'"}.get(c, c)][0] for c in t)
