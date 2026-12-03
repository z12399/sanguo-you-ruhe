#!/bin/sh
# 推送匯出目錄與 sgrun 到手機 /data/local/tmp/sg/ 並執行，結果寫回 匯出目錄/phone-results.jsonl。
# 用法（Git Bash，專案根目錄）：sh tools/phone-native/run_phone.sh outputs/phone-native/<匯出目錄> [-j 6]
set -e
export MSYS_NO_PATHCONV=1
ADB=${ADB:-/c/Users/DefaultUser/AppData/Local/Android/Sdk/platform-tools/adb}
EXP=$1; shift
NAME=$(basename "$EXP")
SGRUN=${SGRUN:-outputs/phone-native/sgrun}
DEST=/data/local/tmp/sg
$ADB shell "rm -rf $DEST/$NAME"
$ADB push "$EXP" "$DEST/" >/dev/null
$ADB push "$SGRUN" "$DEST/sgrun" >/dev/null
$ADB shell "chmod 755 $DEST/sgrun"
$ADB shell "cd $DEST && ./sgrun libMyGame.so $NAME $*" > "$EXP/phone-results.jsonl"
echo "results: $EXP/phone-results.jsonl ($(grep -c '^{' "$EXP/phone-results.jsonl") lines)"
