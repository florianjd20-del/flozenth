#!/bin/bash
# Im Arbeitsordner starten; braucht scene6.py, lf/lf.blend und tex/acg
mkdir -p v6/{r,k,z}/{P,E}; export ADT=.08 PRE=FAST MB=4
g(){ blender -b -P scene6.py -- $1 $2 $3 1 $PWD/v6/$4 $5 $6 >> v6.log 2>&1; }
SHOT=P KAM=$PWD/v6/kP.json blender -b -P scene6.py -- clay 0 1 1 x 90 1; SHOT=E KAM=$PWD/v6/kE.json blender -b -P scene6.py -- clay 0 1 1 x 90 1
SHOT=P g clay 0 232 k/P 720 12; SHOT=P TIEFE=1 g clay 200 450 z/P 1080 1; SHOT=E TIEFE=1 g clay 0 76 z/E 1080 1
SHOT=P g final 200 450 r/P 720 14; SHOT=E g final 0 76 r/E 720 14
echo NEWDONE >> v6.log
