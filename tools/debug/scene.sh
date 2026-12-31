#!/bin/zsh
# usage: scene.sh NAME HEXSCRIPT [ROUTE] [emu args..]   run event opcodes from the first room (work/states/room.sstate); shots every 30 frames
cd "${0:h}/../.."; n=$1; s=$2; r=${3:-"900 -"}; shift 2; [ $# -gt 0 ] && shift
tools/run.sh ${DISC:-build/monster-race-en.cue} $n --state-in ${STATE:-work/states/room.sstate} --script tools/debug/inject.lua --var "SCRIPT=\"$s\"" \
  --route-str "20 -;60 up;20 -;8 circle;$r" --shot-every ${EVERY:-30} --timeout 55 "$@" 2>&1 | grep exit
rm -f work/run/$n/sheet*(N); .venv/bin/python ~/.claude/skills/translate-retro-game/scripts/sheet.py work/run/$n | tail -1 | cut -c1-120
