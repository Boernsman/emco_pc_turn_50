#!/bin/bash
# usage: schematic/sheets/pNN/run.sh pNN   (from project root)
set -e
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
P=$1; D=schematic/sheets/$P
python3 $D/gen.py
python3 - "$D" <<'PY'
import json,sys
d=sys.argv[1]
ops=json.load(open(f"{d}/ops.json"))
json.dump({"project":"schematic/empty.qet","output":f"{d}/test.qet","overwrite":True,
 "elements_dir":"/Applications/qelectrotech.app/Contents/Resources/elements","operations":ops},open(f"{d}/args.json","w"))
PY
schematic/tools/qet qet_edit - < $D/args.json > $D/edit_out.json || true
python3 - "$D" <<'PY'
import json,sys
d=sys.argv[1]
r=json.load(open(f"{d}/edit_out.json"))
ops=r.get("operations") or r.get("results") or []
bad=[o for o in ops if isinstance(o,dict) and not o.get("succeeded",True)]
print("ok:",r.get("ok"),"ops:",len(ops),"failed:",len(bad))
for b in bad[:20]: print(json.dumps(b)[:400])
if not ops: print(json.dumps(r)[:2000])
PY
rm -rf $D/png; schematic/tools/qet qet_export "{\"project\":\"$D/test.qet\",\"format\":\"png\",\"output\":\"$D/png\"}" > /dev/null
ls $D/png
