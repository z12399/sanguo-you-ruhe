#!/bin/bash
# keep.sh <停在第幾關前>：跑推關程式。模擬、連線或佈陣點選出錯（不花任何資源）就自動重開，每小時最多 3 次；
# 牽涉刷新、重置、關數、等級、銘文與選卡的停止不重開，在紀錄最後寫「程式結束」，讓監看程式馬上回報
{ # 整段讀完再跑，執行中改檔也不受影響
W=E:/sanguo-you-ruhe/outputs/phone-native/rog; T=()
while :; do
  python -X utf8 auto.py 200 $1 9 > $W/auto.log 2>&1; rc=$?
  now=$(date +%s); K=(); for t in "${T[@]}"; do [ $((now - t)) -lt 3600 ] && K+=($t); done; T=("${K[@]}")
  if tail -3 $W/auto.log | grep -q "清單裡找不到\|手機端失敗\|手機連線失敗\|範本不齊\|兵法選不到\|進不了佈陣\|格應為\|換位失敗\|佈陣核對不符\|保存沒有成功\|回不到關卡頁\|不認得的畫面\|沒有進入戰鬥\|回不到地圖\|認不出敵陣" && [ ${#T[@]} -lt 3 ]; then
    T+=($now); echo "$(date +%H:%M:%S) 自動重開（一小時內第 ${#T[@]} 次）" >> $W/auto.log; cat $W/auto.log >> $W/auto-prev.log; sleep 20; continue
  fi
  echo "$(date +%H:%M:%S) 程式結束 rc=$rc" >> $W/auto.log; break
done
exit
}
