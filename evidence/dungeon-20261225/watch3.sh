#!/bin/bash
# watch3.sh <分鐘>：推關暫停時看著手機模擬。手機紅燈、看門狗沒在跑、三個搜尋程式都不在、或有人把暫停檔拿掉，就結束並回報
{ W=E:/sanguo-you-ruhe/outputs/phone-native/rog; END=$(( $(date +%s) + ${1:-480} * 60 )); WHY=時間到; miss=0
n() { powershell.exe -NoProfile -Command "@(Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | Where-Object { \$_.CommandLine -match 'perturb\.py| plan\.py |softclimb\.py|assign\.py' }).Count" | tr -d '\r'; }
while [ $(date +%s) -lt $END ]; do
  [ -e $W/pause ] || { WHY=暫停檔被拿掉了; break; }
  [ -e $W/charging-hard ] && { WHY="手機紅燈 $(cat $W/charging-hard)"; break; }
  [ $(( $(date +%s) - $(stat -c %Y $W/guard.json) )) -gt 180 ] && { WHY=看門狗沒在跑; break; }
  [ "$(n)" = 0 ] && miss=$((miss + 1)) || miss=0; [ $miss -ge 5 ] && { WHY=沒有任何搜尋程式在跑; break; }
  sleep 60
done
date "+%m-%d %H:%M 結束原因：$WHY"; cat $W/guard.json; exit; }
