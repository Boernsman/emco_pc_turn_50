#!/bin/bash
# usage: run.sh pNN  -> builds test.qet and png from ops.json
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
S=$1
python3 - "$S" > build/sheets/$S/args.json <<'PY'
import json,sys
s=sys.argv[1]
print(json.dumps({"project":"build/empty.qet","output":f"build/sheets/{s}/test.qet","overwrite":True,
 "elements_dir":"/Applications/qelectrotech.app/Contents/Resources/elements",
 "operations":json.load(open(f"build/sheets/{s}/ops.json"))}))
PY
tools/qet qet_edit - < build/sheets/$S/args.json > build/sheets/$S/edit_out.json
python3 -c "
import json,sys
d=json.load(open('build/sheets/$S/edit_out.json'))
ops=d.get('operations') or d.get('results') or []
bad=[x for x in ops if isinstance(x,dict) and x.get('succeeded') is False]
print('ops',len(ops),'failed',len(bad)); [print(b) for b in bad[:10]]
if not ops: print(json.dumps(d)[:2000])
"
rm -rf build/sheets/$S/png; tools/qet qet_export "{\"project\":\"build/sheets/$S/test.qet\",\"format\":\"png\",\"output\":\"build/sheets/$S/png\",\"overwrite\":true}" | head -c 300; echo
ls build/sheets/$S/png
