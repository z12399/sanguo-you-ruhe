#!/bin/sh
# usage: run.sh NAME  (spec at outputs/sun/NAME-spec.json)；SKIPEXPORT=1 沿用已匯出目錄
cd /e/sanguo-you-ruhe
export ANDROID_SERIAL=R5CT120ZJLY MSYS_NO_PATHCONV=1 PYTHONPATH=src PYTHONIOENCODING=utf-8 SANGUO_NATIVE_LIBRARY='E:/sanguo-you-ruhe-local/apk-resources/native-static-20261031-2m6aobg0/libMyGame.so'
P=/e/sanguo-you-ruhe-local/venv-native/Scripts/python.exe
N=$1; O=outputs/sun/$N
if [ "$SKIPEXPORT" != 1 ]; then
  rm -rf $O
  $P tools/phone-native/export_cases.py outputs/sun/$N-spec.json $O --workers 3 > outputs/sun/$N-export.log 2>&1 || { echo EXPORT FAIL; tail -5 outputs/sun/$N-export.log; exit 1; }
fi
sh tools/phone-native/run_phone.sh $O -j 6 > outputs/sun/$N-run.log 2>&1 || { echo RUN FAIL; tail -5 outputs/sun/$N-run.log; exit 1; }
CTRL=$($P -c "import json;print(json.load(open('outputs/sun/$N-spec.json',encoding='utf-8'))['control'])")
$P tools/phone-native/summarize.py $O "$CTRL" --sort mean > outputs/sun/$N-summary.txt
$P tools/phone-native/summarize_net.py $O "$CTRL" --hp ${HP:-131274920} > outputs/sun/$N-net.txt; cat outputs/sun/$N-net.txt
