#!/bin/bash
# 整晚自動測試（真的用手機、測試版資料夾）：從開局照助手的建議一路走到第 405 關或用完重置；時間還有剩就再從第 201、301 關各走一段。
# 用法：bash selfplay-night.sh <最晚跑到幾點，例如 07:30> [每次計算最多幾秒]；結果在 dungeon-test/night.txt、selfplay.jsonl
cd "$(dirname "$0")"; P=E:/sanguo-you-ruhe/outputs/phone-native/dungeon-test; LIM=${2:-60}; END=$(date -d "$1" +%s); [ $END -le $(date +%s) ] && END=$((END + 86400))
left() { echo $((END - $(date +%s))); }
cp $P/selfplay.jsonl $P/selfplay-$(date +%m%d-%H%M).jsonl 2>/dev/null; rm -f $P/selfplay.jsonl $P/error.txt $P/bg-error.txt; bash restart-test.sh; echo "== 從開局走" > $P/night.txt
SG_WORK=$P timeout $(left) python -X utf8 -u selfplay.py 8778 405 $LIM real >> $P/night.txt 2>&1
for s in 201 301; do
  [ $(left) -lt 1500 ] && break
  echo "== 從第 $s 關走（隨機持牌）" >> $P/night.txt; SG_WORK=$P python -X utf8 jump.py 8778 $s >> $P/night.txt 2>&1
  SG_WORK=$P timeout $(( $(left) < 5400 ? $(left) : 5400 )) python -X utf8 -u selfplay.py 8778 $((s + 60)) $LIM keep real >> $P/night.txt 2>&1
done
echo "== $(date +%H:%M) 結束" >> $P/night.txt; tail -n 3 $P/night.txt | cut -c1-300
