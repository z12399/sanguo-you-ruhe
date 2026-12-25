#!/bin/bash
# w.sh [秒]：最多等這麼久；有新紀錄行數達 3 行、或停下就提早結束。只印上次看過之後的新行。
W=E:/sanguo-you-ruhe/outputs/phone-native/rog; S=$W/seen.n; n=$(cat $S 2>/dev/null || echo 0); t=$(( $(date +%s) + ${1:-112} ))
[ $(wc -l < $W/auto.log) -lt $n ] && n=0
while [ $(date +%s) -lt $t ]; do
  m=$(wc -l < $W/auto.log); grep -q "停止\|停在\|Traceback" $W/auto.log && break; [ $((m-n)) -ge ${2:-4} ] && break; sleep 3
done
tail -n +$((n+1)) $W/auto.log | cut -c1-${3:-250}; wc -l < $W/auto.log > $S; date +%H:%M:%S
