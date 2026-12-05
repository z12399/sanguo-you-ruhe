#!/bin/sh
# usage: run.sh NAME  (spec at outputs/sat/NAME-spec.json)
cd /e/sanguo-you-ruhe
export MSYS_NO_PATHCONV=1 PYTHONPATH=src PYTHONIOENCODING=utf-8 SANGUO_NATIVE_LIBRARY='E:/sanguo-you-ruhe-local/apk-resources/native-static-20261031-2m6aobg0/libMyGame.so'
P=/e/sanguo-you-ruhe-local/venv-native/Scripts/python.exe
N=$1; O=outputs/sat/$N
rm -rf $O
${EXPORTER:-$P tools/phone-native/export_cases.py} outputs/sat/$N-spec.json $O --workers 3 > outputs/sat/$N-export.log 2>&1 || { echo EXPORT FAIL; tail -5 outputs/sat/$N-export.log; exit 1; }
sh tools/phone-native/run_phone.sh $O -j 6 > outputs/sat/$N-run.log 2>&1 || { echo RUN FAIL; tail -5 outputs/sat/$N-run.log; exit 1; }
CTRL=$($P -c "import json;print(json.load(open('outputs/sat/$N-spec.json',encoding='utf-8'))['control'])")
$P tools/phone-native/summarize.py $O "$CTRL" --sort mean > outputs/sat/$N-summary.txt
$P tools/phone-native/summarize_net.py $O "$CTRL" --hp 1000000000 > outputs/sat/$N-net.txt; cat outputs/sat/$N-net.txt
