#!/bin/bash
# watch.sh <勝場數>：等到自動推關停下、出錯，或再贏這麼多場就結束，印出這段的紀錄
W=E:/sanguo-you-ruhe/outputs/phone-native/rog; n0=$(grep -c "勝 " $W/auto.log); l0=$(wc -l < $W/auto.log)
while :; do
  grep -q "停止\|停在\|Traceback\|Error" $W/auto.log && break
  [ $(( $(grep -c "勝 " $W/auto.log) - n0 )) -ge "$1" ] && break
  sleep 5
done
sleep 2; tail -n +$((l0+1)) $W/auto.log | cut -c1-330; date +%H:%M:%S
