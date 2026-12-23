#!/bin/bash
# usage: run.sh pNN  -> builds test.qet and png from ops.json
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
S=$1
python3 - "$S" > schematic/sheets/$S/args.json <<'PY'
import json,sys
s=sys.argv[1]
print(json.dumps({"project":"schematic/empty.qet","output":f"schematic/sheets/{s}/test.qet","overwrite":True,
 "elements_dir":"/Applications/qelectrotech.app/Contents/Resources/elements",
 "operations":json.load(open(f"schematic/sheets/{s}/ops.json"))}))
PY
schematic/tools/qet qet_edit - < schematic/sheets/$S/args.json > schematic/sheets/$S/edit_out.json
python3 -c "
import json,sys
d=json.load(open('schematic/sheets/$S/edit_out.json'))
ops=d.get('operations') or d.get('results') or []
bad=[x for x in ops if isinstance(x,dict) and x.get('succeeded') is False]
print('ops',len(ops),'failed',len(bad)); [print(b) for b in bad[:10]]
if not ops: print(json.dumps(d)[:2000])
"
rm -rf schematic/sheets/$S/png; schematic/tools/qet qet_export "{\"project\":\"schematic/sheets/$S/test.qet\",\"format\":\"png\",\"output\":\"schematic/sheets/$S/png\",\"overwrite\":true}" | head -c 300; echo
ls schematic/sheets/$S/png
