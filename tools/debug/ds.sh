#!/bin/zsh
# usage: ds.sh CUE OUTDIR FRAMES INTERVAL "route"   DuckStation run (emulates the CPU's load delay). route: "N -" wait, "N Button" hold, ';' separated
cd "${0:h}/../.."; mkdir -p $2; i=(); f=0
for s in ${(s:;:)5}; do n=${s%% *}; b=${s##* }; [ $b != - ] && i+=(-input $f:1:$b:1 -input $((f+n)):1:$b:0); f=$((f+n)); done
perl -e 'alarm shift; exec @ARGV' ${T:-100} ~/develop/tools/duckstation/duckstation-regtest -log Warning -setting Pad1/Type=DigitalController -frames $3 -dumpinterval $4 -dumpdir $PWD/$2 $i ${=DSX:-} -- $1 > $2/log 2>&1; echo "exit $?"
