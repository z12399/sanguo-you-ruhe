#!/bin/bash
# cool.sh [機身幾度先停，預設 46.5] [降到幾度再算，預設 45]：看手機溫度，每 10 秒一次，記到 plan/cool.txt。
# 太熱就放 hold 檔讓後段計畫（late.py）先停；再熱 0.7 度（手機自己的過熱狀態約 46.7 度升到第 4 級）就放 hot 檔，連助手的背景計算也停；降溫後拿掉。推關當下的計算不受影響
A=C:/Users/DefaultUser/AppData/Local/Android/Sdk/platform-tools/adb.exe; W=E:/sanguo-you-ruhe/outputs/phone-native/rog-0102/plan; HI=${1:-46.5}; LO=${2:-45}; export MSYS_NO_PATHCONV=1; n=0
while :; do
  t=$("$A" -s R5CT120ZJLY shell "dumpsys thermalservice | grep -E 'mName=(SKIN|BAT|AP),' | tail -3; dumpsys battery | grep ' level:'" 2>/dev/null | tr -d '\r'); g() { echo "$t" | grep "mName=$1," | sed -E 's/.*mValue=([0-9.]+).*/\1/' | head -1; }
  s=$(g SKIN); b=$(g BAT); a=$(g AP); l=$(echo "$t" | sed -nE 's/.* level: ([0-9]+)/\1/p')
  if [ -n "$s" ]; then
    if [ -e $W/hold ]; then awk "BEGIN{exit !($s<$LO && $b<40)}" && { rm -f $W/hold; echo "$(date +%H:%M:%S) 機身 $s、電池 $b、晶片 $a、電量 $l%：繼續算" >> $W/cool.txt; }
    else awk "BEGIN{exit !($s>=$HI || $b>=41)}" && { touch $W/hold; echo "$(date +%H:%M:%S) 機身 $s、電池 $b、晶片 $a、電量 $l%：太熱，計畫先停" >> $W/cool.txt; }; fi
    if [ -e $W/hot ]; then awk "BEGIN{exit !($s<$HI && $b<40.5)}" && { rm -f $W/hot; echo "$(date +%H:%M:%S) 機身 $s、電池 $b：助手背景繼續算" >> $W/cool.txt; }
    else awk "BEGIN{exit !($s>=$HI+0.7 || $b>=42)}" && { touch $W/hot; echo "$(date +%H:%M:%S) 機身 $s、電池 $b：非常熱，助手背景也先停" >> $W/cool.txt; }; fi
    n=$((n+1)); [ $((n%30)) = 1 ] && echo "$(date +%H:%M:%S) 機身 $s、電池 $b、晶片 $a、電量 $l%" >> $W/cool.txt
  fi
  sleep 10
done
