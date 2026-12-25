# 用法：sh run.sh <最多打幾關> <停在第幾關前> [秒數]；跑到結束或 110 秒就回報目前進度（程式在背景繼續）
L=E:/sanguo-you-ruhe/outputs/phone-native/rog/auto.log
nohup python -X utf8 auto.py $1 $2 ${3:-8} > $L 2>&1 &
p=$!; i=0; while kill -0 $p 2>/dev/null && [ $i -lt 108 ]; do sleep 1; i=$((i+1)); done
cat $L; kill -0 $p 2>/dev/null && echo "（還在跑 pid=$p）"
