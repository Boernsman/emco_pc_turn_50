#!/bin/bash
# usage: run.sh p20|p22  — generate, edit, export, layout-check
set -e
R="$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
S=$1
cd $R
python3 schematic/sheets_v2/p20/gen_v2_p20_p22.py $S >/dev/null
python3 - "$S" > schematic/sheets_v2/$S/edit_args.json <<PY
import json,sys
s=sys.argv[1]; R="$R"
print(json.dumps({"project":R+"/schematic/empty.qet","output":R+"/schematic/sheets_v2/%s/test.qet"%s,
 "elements_dir":"/Applications/qelectrotech.app/Contents/Resources/elements","overwrite":True,
 "operations":json.load(open(R+"/schematic/sheets_v2/%s/ops.json"%s))}))
PY
schematic/tools/qet qet_edit - < schematic/sheets_v2/$S/edit_args.json > schematic/sheets_v2/$S/edit_result.json
python3 -c "
import json;d=json.load(open('schematic/sheets_v2/$S/edit_result.json'))
r=d.get('results') or d.get('operations') or []
bad=[x for x in r if not x.get('succeeded',True)]
print('ops',len(r),'failed',len(bad)); [print(b) for b in bad[:10]]
" || head -c 2000 schematic/sheets_v2/$S/edit_result.json
rm -rf schematic/sheets_v2/$S/png
schematic/tools/qet qet_export "{\"project\":\"$R/schematic/sheets_v2/$S/test.qet\",\"format\":\"png\",\"output\":\"$R/schematic/sheets_v2/$S/png\"}" > /dev/null
ls schematic/sheets_v2/$S/png
