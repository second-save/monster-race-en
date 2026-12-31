"""Print decompiled functions from work/m.c. usage: fn.py ADDR.. | fn.py grep REGEX (lists functions containing it)"""
import re,sys,os
t=open(os.path.join(os.path.dirname(__file__),'../work/m.c')).read()
F={int(m[1],16):m[0] for m in re.finditer(r'// ===== \S+ @ (\w+) =====\n.*?(?=\n// =====|\Z)',t,re.S)}
if sys.argv[1]=='grep':
    for a,s in F.items():
        h=[l.strip() for l in s.split('\n') if re.search(sys.argv[2],l)]
        if h: print(f'{a:08x} ({len(s)})',' | '.join(h[:4])[:300])
else:
    for a in sys.argv[1:]: print(F.get(int(a,16),'none '+a))
