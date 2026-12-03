#!/bin/sh
# 用法：sh outputs/thu-opt2/run.sh 批次 對照名
set -e
cd /e/sanguo-you-ruhe
export MSYS_NO_PATHCONV=1 PYTHONPATH=src PYTHONIOENCODING=utf-8 SANGUO_NATIVE_LIBRARY='E:/sanguo-you-ruhe-local/apk-resources/native-static-20261031-2m6aobg0/libMyGame.so' SANGUO_CEILING_COST_CAP=999 ANDROID_SERIAL=R5CT120ZJLY
PY=/e/sanguo-you-ruhe-local/venv-native/Scripts/python.exe
rm -rf outputs/thu-opt2/$1
$PY tools/phone-native/export_cases_rune.py outputs/thu-opt2/$1-spec.json outputs/thu-opt2/$1 --workers 3 | tail -1
sh tools/phone-native/run_phone.sh outputs/thu-opt2/$1 -j 6 | tail -1
$PY tools/phone-native/summarize.py outputs/thu-opt2/$1 "$2" --sort mean | tee outputs/thu-opt2/$1-summary.txt
