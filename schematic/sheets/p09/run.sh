#!/bin/bash
# usage: run.sh NN
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
S=schematic/sheets/p$1
python3 -c "
import json,sys
ops=json.load(open('$S/ops.json'))
json.dump({'project':'schematic/empty.qet','output':'$S/test.qet','overwrite':True,'elements_dir':'/Applications/qelectrotech.app/Contents/Resources/elements','operations':ops},open('$S/args.json','w'))"
schematic/tools/qet qet_edit - < $S/args.json > $S/out.json
python3 -c "
import json
d=json.load(open('$S/out.json'))
r=d.get('operations') or d.get('results') or []
bad=[x for x in r if isinstance(x,dict) and not x.get('succeeded',True)]
print('ops',len(r),'failed',len(bad)); [print(b) for b in bad[:10]]
if not r: print(json.dumps(d)[:2000])
"
rm -rf $S/png; schematic/tools/qet qet_export "{\"project\":\"$S/test.qet\",\"format\":\"png\",\"output\":\"$S/png\"}" | head -c 600; echo; ls $S/png
