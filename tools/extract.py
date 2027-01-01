"""rom/monster.bin -> work/orig/ and script/*.ja.json (the game's own files and text: never committed). build.py runs it when they are missing."""
import os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import text
from psxdisc import Disc


def main():
    d = Disc(text.ROOT + '/rom/monster.bin')
    for p in ['/SLPM_861.43'] + [f'/DATA/{n}.BIN' for n in 'BACKCG EVENT FONT MCX MESSAGE MSTILL OPENGRP PARTS RACE'.split()]:
        o = text.ORIG + p[1:]; os.makedirs(os.path.dirname(o), exist_ok=True); open(o, 'wb').write(d.read(p))
    subprocess.run([sys.executable, text.ROOT + '/tools/text.py'], check=True)


if __name__ == '__main__': main()
