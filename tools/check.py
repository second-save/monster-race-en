"""All static checks on build/monster-race-en.bin. Exit 1 on any problem."""
import glob, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from psxdisc import Disc, fix_form1
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SEC = 2352
OK = {'/SLPM_861.43'} | {'/DATA/' + n for n in ('MESSAGE.BIN', 'EVENT.BIN', 'FONT.BIN', 'RACE.BIN', 'OPENGRP.BIN', 'BACKCG.BIN', 'PARTS.BIN', 'MCX.BIN')}

jobs = [subprocess.Popen([sys.executable, R + '/tools/wrap.py', 'check', os.path.basename(f)[:-4]], stdout=subprocess.PIPE, text=True) for f in sorted(glob.glob(R + '/script/tl/*.tsv'))]
jobs.append(subprocess.Popen([sys.executable, R + '/tools/hazard.py'], stdout=subprocess.PIPE, text=True))
jobs.append(subprocess.Popen([sys.executable, R + '/tools/exe_left.py'], stdout=subprocess.PIPE, text=True))
a, b = (np.memmap(R + p, np.uint8, 'r') for p in ('/rom/monster.bin', '/build/monster-race-en.bin'))
n = len(a) // SEC; assert len(b) % SEC == 0
changed = [i for k in range(0, n, 4096) for i in (k + np.where((a[k * SEC:min(n, k + 4096) * SEC] != b[k * SEC:min(n, k + 4096) * SEC]).reshape(-1, SEC).any(1))[0])]
files = Disc(R + '/rom/monster.bin').files; allowed = {16, 325}   # volume descriptor (disc size), /DATA directory (file sizes)
for f in OK: lba, size = files[f][:2]; allowed |= set(range(lba, lba + -(-size // 2048)))
stray = [int(i) for i in changed if int(i) not in allowed]; bad = 0
bcd = lambda v: v // 10 * 16 + v % 10
for i in list(changed) + list(range(n, len(b) // SEC)):
    i = int(i); s = bytes(b[i * SEC:(i + 1) * SEC]); t = bytearray(s); fix_form1(t); m = i + 150
    bad += bytes(t) != s or s[12:15] != bytes(map(bcd, (m // 4500, m // 75 % 60, m % 75)))
fail = bool(stray or bad); print(f'{len(changed)} sectors changed, {len(b) // SEC - n} added, {len(stray)} outside the allowed files, {bad} with bad address or checksum')
for j in jobs: out = j.communicate()[0].strip(); fail |= j.returncode != 0 or not (out.startswith('OK') or out.startswith('0 ')); print(out.split('\n')[-1])
print('FAILED' if fail else 'all checks passed'); sys.exit(fail)
