#!/bin/sh
# 用法: sh pe.sh <名稱> <局面.json>  → make、匯出、手機跑、報告
set -e
H=$(cd "$(dirname "$0")" && pwd); N=$1; S=$2
O=E:/sanguo-you-ruhe/outputs/phone-native/pe-$N
PYTHONIOENCODING=utf-8 python "$H/pick_eval.py" make "$S" "$H/spec-pe-$N.json"
rm -rf "$O"; E:/sanguo-you-ruhe-local/venv-native/Scripts/python.exe "$H/export_rog_multi.py" "$H/spec-pe-$N.json" "$O" > /dev/null 2>&1
(cd E:/sanguo-you-ruhe && ANDROID_SERIAL=R5CT120ZJLY sh tools/phone-native/run_phone.sh outputs/phone-native/pe-$N -j 6 2>&1 | grep -E "^ran|rror")
PYTHONIOENCODING=utf-8 python "$H/pick_eval.py" report "$O"
