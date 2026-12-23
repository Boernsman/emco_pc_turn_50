#!/bin/bash
# usage: schematic/sheets_v2/p16/run.sh  -> ops.json, test.qet, png/
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
S=schematic/sheets_v2/p16
python3 $S/gen.py $S/ops.json || exit 1
python3 - "$S" <<'PY' > $S/args.json
import json,sys
S=sys.argv[1]
print(json.dumps({"project":"schematic/empty.qet","output":S+"/test.qet","overwrite":True,
 "elements_dir":"/Applications/qelectrotech.app/Contents/Resources/elements","operations":json.load(open(S+"/ops.json"))}))
PY
schematic/tools/qet qet_edit - < $S/args.json > $S/out.json
python3 -c "
import json;d=json.load(open('$S/out.json'))
ops=d.get('operations',[]);bad=[o for o in ops if not o.get('succeeded')]
print('ops',len(ops),'failed',len(bad),'ok',d.get('ok'));[print(b) for b in bad[:10]]
if not ops: print(json.dumps(d)[:2000])"
rm -rf $S/png; schematic/tools/qet qet_export "{\"project\":\"$S/test.qet\",\"format\":\"png\",\"output\":\"$S/png\"}" | head -c 300; echo; ls $S/png
