#!/bin/bash
# usage: run.sh  (from anywhere) -> regenerates ops.json, test.qet, png
set -e
D="$(cd "$(dirname "$0")" && pwd)"
cd "$(git -C "$D" rev-parse --show-toplevel)"
python3 "$D/gen.py" > "$D/ops.json"
REL=${D#$(pwd)/}
python3 - "$REL" <<'PY' > "$D/args.json"
import json,sys
rel=sys.argv[1]
ops=json.load(open(rel+"/ops.json"))
print(json.dumps({"project":"schematic/empty.qet","output":rel+"/test.qet","overwrite":True,
 "elements_dir":"/Applications/qelectrotech.app/Contents/Resources/elements","operations":ops}))
PY
schematic/tools/qet qet_edit - < "$D/args.json" > "$D/edit_out.json"
python3 - "$D/edit_out.json" <<'PY'
import json,sys
r=json.load(open(sys.argv[1]))
ops=r.get("operations",[])
bad=[o for o in ops if not o.get("succeeded")]
print("ok",r.get("ok"),"ops",len(ops),"failed",len(bad))
for o in bad[:10]: print(o)
if not r.get("ok"): print(r.get("error"), r.get("stderr","")[-1500:])
PY
rm -rf "$D/png"; schematic/tools/qet qet_export "{\"project\":\"$REL/test.qet\",\"format\":\"png\",\"output\":\"$REL/png\",\"overwrite\":true}" | head -c 300; echo
