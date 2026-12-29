#!/bin/bash
# Neue Szenen der langen Fassung; nach render.sh im selben Arbeitsordner starten, braucht scene7.py
mkdir -p v6/{r,z}/{V,N,H,A,G} v6/r/X; export ADT=.08 PRE=FAST MB=4
for s in V N H A G; do SHOT=$s KAM=$PWD/v6/k$s.json blender -b -P scene7.py -- clay 0 1 1 x 90 1; done
g(){ blender -b -P scene7.py -- $1 $2 $3 1 $PWD/v6/$4 $5 $6 >> v7.log 2>&1; }
[ -f v6/z/fertig7 ] || { for x in "V 175" "N 75" "H 138" "A 175" "G 225"; do set -- $x; SHOT=$1 TIEFE=1 g clay 0 $2 z/$1 1080 1; done; touch v6/z/fertig7; }
for i in 1 2; do SHOT=V g final 0 175 r/V 720 14; SHOT=N g final 0 75 r/N 720 14; SHOT=A g final 0 175 r/A 720 14; SHOT=H g final 13 138 r/H 720 14; SHOT=X g final 0 125 r/X 720 14; SHOT=G g final 0 74 r/G 720 8; SHOT=G g final 74 225 r/G 720 11; done
echo NEWDONE >> v7.log
