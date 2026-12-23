#!/bin/bash
# usage: schematic/sheets_v2/p25/run.sh pNN   (generate ops.json, run qet_edit, export png)
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
S=schematic/sheets_v2/${1:-p25}
python3 $S/gen.py || exit 1
python3 -c "
import json
ops=json.load(open('$S/ops.json'))
print(json.dumps({'project':'schematic/empty.qet','output':'$S/test.qet','overwrite':True,'elements_dir':'/Applications/qelectrotech.app/Contents/Resources/elements','operations':ops}))" > $S/args.json
schematic/tools/qet qet_edit - < $S/args.json > $S/edit_out.json
python3 -c "
import json
d=json.load(open('$S/edit_out.json'))
ops=d.get('operations') or []
bad=[o for o in ops if not o.get('succeeded',True)]
print('ok',d.get('ok'),'ops',len(ops),'failed',len(bad)); [print(b) for b in bad[:10]]
"
rm -rf $S/png; schematic/tools/qet qet_export "{\"project\":\"$S/test.qet\",\"format\":\"png\",\"output\":\"$S/png\"}" > /dev/null
ls $S/png
