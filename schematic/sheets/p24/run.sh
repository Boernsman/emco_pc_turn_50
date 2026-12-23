#!/bin/bash
# usage: run.sh pNN   (generate ops.json, run qet_edit, export png)
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
S=schematic/sheets/$1
python3 $S/gen.py
python3 -c "
import json
ops=json.load(open('$S/ops.json'))
print(json.dumps({'project':'schematic/empty.qet','output':'$S/test.qet','overwrite':True,'elements_dir':'/Applications/qelectrotech.app/Contents/Resources/elements','operations':ops}))" > $S/args.json
schematic/tools/qet qet_edit - < $S/args.json > $S/edit_out.json
python3 -c "
import json
d=json.load(open('$S/edit_out.json'))
ops=d.get('operations') or d.get('results') or []
bad=[o for o in ops if isinstance(o,dict) and not o.get('succeeded',True)]
print('keys',list(d.keys())[:10]); print('n',len(ops),'bad',len(bad)); [print(b) for b in bad[:10]]
"
rm -rf $S/png; schematic/tools/qet qet_export "{\"project\":\"$S/test.qet\",\"format\":\"png\",\"output\":\"$S/png\"}" | head -c 300; echo
ls $S/png
