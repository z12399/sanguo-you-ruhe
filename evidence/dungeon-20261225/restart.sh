#!/bin/bash
# restart.sh <停在第幾關前>：等自動推關進入戰鬥（run.json 有 pending）才重啟，換上新程式；絕不在選卡或選銘文途中重啟
W=E:/sanguo-you-ruhe/outputs/phone-native/rog
alive() { powershell.exe -NoProfile -Command "@(Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | Where-Object { \$_.CommandLine -match 'auto\.py \d' }).Count" | tr -d '\r'; }
if [ "$(alive)" != 0 ]; then
  while ! python -X utf8 -c "
import json,sys; sys.exit(0 if 'pending' in json.load(open('$W/run.json',encoding='utf-8')) else 1)"; do
    grep -q "停止\|停在" $W/auto.log && break; sleep 2
  done
  powershell.exe -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | Where-Object { \$_.CommandLine -match 'auto\.py \d' } | ForEach-Object { Stop-Process -Id \$_.ProcessId -Force }"
fi
rm -f $W/busy; cat $W/auto.log >> $W/auto-prev.log
(nohup python -X utf8 auto.py 200 $1 9 > $W/auto.log 2>&1 &)
sleep 15; date +%H:%M:%S; cat $W/auto.log
