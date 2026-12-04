#!/bin/sh
# usage: run.sh NAME  (spec at outputs/fri/NAME-spec.json)
cd /e/sanguo-you-ruhe
export MSYS_NO_PATHCONV=1 PYTHONPATH=src PYTHONIOENCODING=utf-8 SANGUO_NATIVE_LIBRARY='E:/sanguo-you-ruhe-local/apk-resources/native-static-20261031-2m6aobg0/libMyGame.so'
P=/e/sanguo-you-ruhe-local/venv-native/Scripts/python.exe
N=$1; O=outputs/fri/$N
rm -rf $O
${EXPORTER:-$P tools/phone-native/export_cases.py} outputs/fri/$N-spec.json $O --workers 3 > outputs/fri/$N-export.log 2>&1 || { echo EXPORT FAIL; tail -5 outputs/fri/$N-export.log; exit 1; }
sh tools/phone-native/run_phone.sh $O -j 6 > outputs/fri/$N-run.log 2>&1 || { echo RUN FAIL; tail -5 outputs/fri/$N-run.log; exit 1; }
CTRL=$($P -c "import json;print(json.load(open('outputs/fri/$N-spec.json',encoding='utf-8'))['control'])")
$P tools/phone-native/summarize.py $O "$CTRL" --sort mean > outputs/fri/$N-summary.txt
cat outputs/fri/$N-summary.txt
