#!/bin/zsh
# rebuild work/states/{room,party}.sstate from a cold boot of the current build (states carry old code and graphics)
cd "${0:h}/../.."; mkdir -p work/states
r="2100 -;10 start;120 -;10 circle;300 -"; for i in {1..9}; r+=";10 circle;150 -"
tools/run.sh build/monster-race-en.cue mk --route-str "$r;400 -" --state-out $PWD/work/states/room.sstate --shot-every 0 --timeout 100 | tail -1
M=""; for s in 00 02 04 1c 2a; M+="1c${s}00000000000014000000000000"; I=""; for i in 05 0a 10 16 17 18 1b 1d 21; I+="07${i}01"
tools/debug/scene.sh party "${M}${I}8d01" "400 -" --var 'POKE=function(m) m[0xac962]=0x10; m[0xac963]=0x27 end' --state-out $PWD/work/states/party.sstate
