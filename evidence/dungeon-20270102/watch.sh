#!/bin/bash
# watch.sh <再贏幾場就回報> [幾分鐘沒有新的勝場就回報]：輸、停止、異常或卡住也會馬上回報，印出這段的重點
{
W=E:/sanguo-you-ruhe/outputs/phone-native/rog-0102; L=$W/auto.log; n0=$(grep -c "→ 勝" $L); l0=$(wc -l < $L); n=$n0; t=$(date +%s); why=
while :; do
  m=$(grep -c "→ 勝" $L); [ "$m" != "$n" ] && { n=$m; t=$(date +%s); }
  tail -n +$((l0+1)) $L | grep -q "→ 敗\|停止\|停在第\|到了\|！\|Traceback" && { why=事件; break; }
  [ $((n - n0)) -ge "$1" ] && { why=進度; break; }
  [ $(( $(date +%s) - t )) -gt $(( ${2:-8} * 60 )) ] && { why=卡住; break; }
  sleep 5
done
sleep 3; echo "$why：這段贏 $((n - n0)) 場"; tail -n +$((l0+1)) $L | grep -v "補登\|等級核對" | cut -c1-260 | tail -${3:-40}; date +%H:%M:%S
exit
}
