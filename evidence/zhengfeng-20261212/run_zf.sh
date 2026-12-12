#!/bin/sh
# 推送匯出目錄與 sgrun_zf（爭鋒延續血量版）到手機執行；手機上另存為 sgrun_zf，不覆蓋一般 sgrun。
# 用法：sh evidence/zhengfeng-20261212/run_zf.sh outputs/phone-native/<匯出目錄> [-j 6]
set -e
export MSYS_NO_PATHCONV=1
ADB=${ADB:-/c/Users/DefaultUser/AppData/Local/Android/Sdk/platform-tools/adb}
EXP=$1; shift
NAME=$(basename "$EXP")
DEST=/data/local/tmp/sg
$ADB shell "rm -rf $DEST/$NAME"
$ADB push "$EXP" "$DEST/" >/dev/null
$ADB push outputs/phone-native/sgrun_zf "$DEST/sgrun_zf" >/dev/null
$ADB shell "chmod 755 $DEST/sgrun_zf"
$ADB shell "cd $DEST && ./sgrun_zf libMyGame.so $NAME $*" > "$EXP/phone-results.jsonl"
echo "results: $EXP/phone-results.jsonl ($(grep -c '^{' "$EXP/phone-results.jsonl") lines)"
