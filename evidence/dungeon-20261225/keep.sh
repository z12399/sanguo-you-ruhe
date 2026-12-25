#!/bin/bash
# keep.sh <停在第幾關前>：跑推關程式。模擬或連線出錯（還沒點任何選項）就自動重開，每小時最多 3 次；其他原因結束就在紀錄最後寫「程式結束」，讓監看程式馬上回報
W=E:/sanguo-you-ruhe/outputs/phone-native/rog; T=()
while :; do
  python -X utf8 auto.py 200 $1 9 > $W/auto.log 2>&1; rc=$?
  now=$(date +%s); K=(); for t in "${T[@]}"; do [ $((now - t)) -lt 3600 ] && K+=($t); done; T=("${K[@]}")
  if tail -3 $W/auto.log | grep -q "手機端失敗\|手機連線失敗\|範本不齊" && [ ${#T[@]} -lt 3 ]; then
    T+=($now); echo "$(date +%H:%M:%S) 自動重開（一小時內第 ${#T[@]} 次）" >> $W/auto.log; cat $W/auto.log >> $W/auto-prev.log; sleep 20; continue
  fi
  echo "$(date +%H:%M:%S) 程式結束 rc=$rc" >> $W/auto.log; break
done
