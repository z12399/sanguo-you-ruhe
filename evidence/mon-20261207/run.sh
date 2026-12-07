#!/bin/sh
# usage: run.sh NAME  (spec at outputs/mon/NAME-spec.json)；SKIPEXPORT=1 沿用已匯出目錄
cd /e/sanguo-you-ruhe
export ANDROID_SERIAL=R5CT120ZJLY MSYS_NO_PATHCONV=1 PYTHONPATH=src PYTHONIOENCODING=utf-8 SANGUO_NATIVE_LIBRARY='E:/sanguo-you-ruhe-local/apk-resources/native-static-20261031-2m6aobg0/libMyGame.so'
P=/e/sanguo-you-ruhe-local/venv-native/Scripts/python.exe
N=$1; O=outputs/mon/$N
if [ "$SKIPEXPORT" != 1 ]; then
  rm -rf $O
  $P tools/phone-native/export_cases.py outputs/mon/$N-spec.json $O --workers 3 > outputs/mon/$N-export.log 2>&1 || { echo EXPORT FAIL; tail -5 outputs/mon/$N-export.log; exit 1; }
fi
sh tools/phone-native/run_phone.sh $O -j 6 > outputs/mon/$N-run.log 2>&1 || { echo RUN FAIL; tail -5 outputs/mon/$N-run.log; exit 1; }
CTRL=$($P -c "import json;print(json.load(open('outputs/mon/$N-spec.json',encoding='utf-8'))['control'])")
$P tools/phone-native/summarize.py $O "$CTRL" --sort mean > outputs/mon/$N-summary.txt
$P tools/phone-native/summarize_net.py $O "$CTRL" --hp ${HP:-1000000000} > outputs/mon/$N-net.txt; cat outputs/mon/$N-net.txt
