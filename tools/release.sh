#!/bin/sh
# Build, check, make release/monster-race-en.xdelta + zip, re-apply the patch and compare.   usage: tools/release.sh
set -e; cd "$(dirname "$0")/.."; .venv/bin/python tools/build.py; .venv/bin/python tools/check.py
mkdir -p release; P=release/monster-race-en.xdelta; N=$(wc -c < rom/monster.bin | tr -d ' ')
rm -f $P release/*.zip; xdelta3 -e -9 -S djw -A -B "$N" -s rom/monster.bin build/monster-race-en.bin $P
xdelta3 -d -c -B "$N" -s rom/monster.bin $P | cmp - build/monster-race-en.bin && echo "re-applied patch is identical to the build"
for f in rom/monster.bin build/monster-race-en.bin; do echo "$f $(wc -c < $f) crc32 $(crc32 $f 2>/dev/null) md5 $(md5 -q $f) sha1 $(shasum $f | cut -d' ' -f1)"; done
[ -f README.md ] && zip -qj release/monster-race-en.zip $P README.md; ls -l release
