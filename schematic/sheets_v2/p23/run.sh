#!/bin/bash
# usage: run.sh  (in this sheet folder: generate ops.json, run qet_edit, export png)
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
S=schematic/sheets_v2/$(basename "$HERE")
python3 $S/gen.py || exit 1
python3 -c "
import json
ops=json.load(open('$S/ops.json'))
print(json.dumps({'project':'schematic/empty.qet','output':'$S/test.qet','overwrite':True,'elements_dir':'/Applications/qelectrotech.app/Contents/Resources/elements','operations':ops}))" > $S/args.json
schematic/tools/qet qet_edit - < $S/args.json > $S/out.json
python3 -c "
import json
d=json.load(open('$S/out.json'))
ops=d.get('operations') or []
bad=[o for o in ops if not o.get('succeeded')]
print('ok',d.get('ok'),'n',len(ops),'bad',len(bad)); [print(b) for b in bad[:10]]
if not ops: print(json.dumps(d)[:1500])
"
rm -rf $S/png; schematic/tools/qet qet_export "{\"project\":\"$S/test.qet\",\"format\":\"png\",\"output\":\"$S/png\"}" | head -c 300; echo
ls $S/png
