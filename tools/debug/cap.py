"""usage: cap.py [NAME..]   record release footage of the patched build in DuckStation -> work/cap/NAME.mp4 (640x480, ~60 fps, game sound) + NAME.png sheet, one picture per second"""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); D = os.path.expanduser('~/develop/tools/duckstation/duckstation-regtest')
START = '2200 -;10 Start;150 -;10 Circle;300 -' + ';10 Circle;150 -' * 9 + ';20 -;60 Up;20 -;8 Circle'      # new game, skip the first lines, examine something: about frame 4230
mon = lambda *s: ''.join(f'1c{x:02x}00000000000014000000000000' for x in s)
PARTY = mon(0, 2, 4, 0x1c, 0x2a); NAME = ';240 -;6 Up;40 -;6 Right;40 -;6 Right;40 -;8 Circle;60 -;8 Circle;60 -'      # opcode 10: keep the default name, Done
mash = lambda n, gap: f';8 Circle;{gap} -' * n
CLIP = {                                                                     # name: (opcodes or None, route after START, frames, first frame kept)
    'race': ('10' + PARTY + '14008d01', NAME + ';200 -' + mash(3, 100) + ';400 -' + mash(36, 142), 10400, 4250),
    'race2': ('10' + PARTY + '14148d01', NAME + ';200 -' + mash(3, 100) + ';400 -' + mash(36, 142), 10400, 4250),
    'lesson': ('10' + mon(0) + '308d01', NAME + ';3800 -', 8200, 4250),
    'mix': (PARTY + '158d01', ';200 -' + mash(16, 110), 6000, 4250),
    'menu': (PARTY + '8d01', ';150 -;8 Triangle;80 -' + mash(3, 110) + ';60 -' + ';8 Down;70 -' * 4, 5600, 4250),
    'dex': ('1e028d01', ';500 -', 5000, 4250), 'dex2': ('1e1c8d01', ';500 -', 5000, 4250),
    'shop': ('1605202428108d01', ';200 -' + mash(1, 120) + ';8 Down;60 -' * 4, 5000, 4250),
    'town': ('1a001208008d01', ';300 -;60 Right;20 -;90 Down;20 -;200 Right;30 -;60 Down;300 -', 5600, 4250),
    'map': ('0707018d01', ';200 -' + mash(2, 90) + ';8 Select;400 -', 5200, 4250),
    'staff': ('2d018d01', ';700 -', 5200, 4250),
    'story': (None, '', 4200, 2350),
}
for k, op in enumerate((4, 8, 0x0c, 0x10, 0x18, 0x1c, 0x20, 0x24, 0x28, 0x2c)): CLIP[f'cup{k}'] = (PARTY + f'14{op:02x}8d01', ';200 -' + mash(3, 100) + ';500 -', 5400, 4300)


def run(name):
    op, route, n, first = CLIP[name]; C = R + '/work/cap/'; cue = R + '/build/monster-race-en.cue'; f = 0; inp = []
    if op:
        subprocess.run([sys.executable, R + '/tools/debug/dsdisc.py', C + name + '.bin', op], check=True, stdout=subprocess.DEVNULL); cue = C + name + '.cue'
    for s in (START + route).split(';'):
        k, b = s.split(); k = int(k)
        if b != '-': inp += ['-input', f'{f}:1:{b}:1', '-input', f'{f + k}:1:{b}:0']
        f += k
    n = max(n, f + 10)
    p = subprocess.run([D, '-log', 'Error', '-setting', 'Pad1/Type=DigitalController', '-setting', 'MediaCapture/VideoBitrate=12000', '-setting', 'MediaCapture/AudioBitrate=256',
                        '-frames', str(n), '-capture', f'both:{C}{name}.mp4', '-capturerange', f'{first}-{n - 2}', *inp, '--', cue],
                       env=os.environ | {'DYLD_FALLBACK_LIBRARY_PATH': '/opt/homebrew/lib:/usr/lib'}, timeout=170, capture_output=True)
    for e in ('.bin', '.cue'):
        if op: os.remove(C + name + e)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', C + name + '.mp4', '-vf', 'fps=1,scale=160:120,tile=12x9', '-frames:v', '1', C + name + '.png'], check=True)
    return name, p.returncode


if __name__ == '__main__':
    os.makedirs(R + '/work/cap', exist_ok=True)
    with ThreadPoolExecutor(4) as ex: print(*ex.map(run, sys.argv[1:] or CLIP))
