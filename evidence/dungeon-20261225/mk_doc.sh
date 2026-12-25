#!/bin/bash
# mk_doc.sh "<結果說明>"：doc-head.md＋逐關表 → docs/dungeon-run-20261225.md
python -X utf8 mk_run_doc.py > "$TEMP/run-table.md" && RES="$1" python -X utf8 - <<'P'
import os
h=open('doc-head.md',encoding='utf-8').read(); assert '<!-- RESULT -->' in h
open('../../docs/dungeon-run-20261225.md','w',encoding='utf-8',newline='\n').write(h.replace('<!-- RESULT -->',os.environ['RES'])+'\n\n## 逐關紀錄\n\n'+open(os.environ['TEMP']+'/run-table.md',encoding='utf-8').read())
P
