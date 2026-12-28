#!/bin/bash
# 整晚自動測試（真的用手機、測試版資料夾）：從開局照助手的建議一路走到第 405 關或用完重置；時間還有剩就再從第 201、301 關各走一段。
# 中途出錯（手機斷線、程式沒回應）會等一分鐘，從原地接著走；手機在充電保護時等它解除。
# 用法：bash selfplay-night.sh <最晚跑到幾點，例如 07:30> [每次計算最多幾秒]；結果在 dungeon-test/night.txt、selfplay.jsonl
cd "$(dirname "$0")"; P=E:/sanguo-you-ruhe/outputs/phone-native/dungeon-test; G=E:/sanguo-you-ruhe/outputs/phone-native/rog/guard.json; LIM=${2:-60}; END=$(date -d "$1" +%s); [ $END -le $(date +%s) ] && END=$((END + 86400))
left() { echo $((END - $(date +%s))); }
hard() { grep -q '"red": true' $G || curl -s -m 8 http://127.0.0.1:8778/api/state | grep -q '"hard": true'; }      # 看門狗的紅燈，或助手自己的充電保護

walk() {   # walk <走到第幾關> <最多幾秒> [keep]
  local to=$1 till=$(( $(date +%s) + $2 )) keep=$3 n=0 s
  while :; do
    s=$((till - $(date +%s))); [ $s -gt $(left) ] && s=$(left); [ $s -lt 60 ] && return
    SG_WORK=$P timeout $s python -X utf8 -u selfplay.py 8778 $to $LIM $keep real >> $P/night.txt 2>&1 && return      # 走到了，或重置用完了
    [ $? -eq 124 ] && return
    keep=keep
    if hard; then echo "== $(date +%H:%M) 手機在充電保護，等它充好再接著走（不算中斷）" >> $P/night.txt; while hard && [ $(left) -gt 60 ]; do sleep 30; done; continue; fi
    n=$((n + 1)); echo "== $(date +%H:%M) 第 $n 次中斷，一分鐘後從原地接著走" >> $P/night.txt; [ $n -ge 20 ] && return
    sleep 60; curl -s -m 8 -o /dev/null http://127.0.0.1:8778/api/state || bash restart-test.sh
  done
}

[ -s $P/selfplay.jsonl ] && cp $P/selfplay.jsonl $P/selfplay-$(date +%m%d-%H%M).jsonl; rm -f $P/selfplay.jsonl $P/error.txt $P/bg-error.txt; bash restart-test.sh; echo "== 從開局走" > $P/night.txt
walk 405 90000
for s in 201 301; do
  [ $(left) -lt 1500 ] && break
  echo "== 從第 $s 關走（隨機持牌）" >> $P/night.txt; SG_WORK=$P python -X utf8 jump.py 8778 $s >> $P/night.txt 2>&1; walk $((s + 60)) 5400 keep
done
echo "== $(date +%H:%M) 結束" >> $P/night.txt; tail -n 3 $P/night.txt | cut -c1-300
