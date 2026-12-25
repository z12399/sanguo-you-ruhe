#!/bin/bash
# replug.sh [分鐘]：等模擬手機拔線再接回，接回後量充電電流；逾時就回報現況
A="C:/Users/DefaultUser/AppData/Local/Android/Sdk/platform-tools/adb.exe"; S=R5CT120ZJLY; END=$(( $(date +%s) + ${1:-40} * 60 )); off=0
on() { "$A" devices | tr -d '\r' | grep -q "$S[[:space:]]*device$"; }
while [ $(date +%s) -lt $END ]; do
  if on; then [ $off = 1 ] && { sleep 6; on && break; }; else [ $off = 0 ] && { off=1; echo "$(date +%H:%M:%S) 手機離線"; }; fi
  sleep 2
done
date +%H:%M:%S; if on; then [ $off = 1 ] && echo 手機已接回 || echo 一直沒有拔線; for i in 1 2 3 4; do sleep 8; "$A" -s $S shell dumpsys battery | tr -d '\r' | grep -E "current now|  level|powered: true|Max charging" | tr '\n' ' '; echo; done; else echo 手機還沒接回; "$A" devices; fi
