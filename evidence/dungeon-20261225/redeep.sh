#!/bin/bash
# redeep.sh：等背景深搜搜完目前這組（多一行紀錄）才換上新程式重開
W=E:/sanguo-you-ruhe/outputs/phone-native/rog; n=$(grep -c "" $W/deepown.txt); for i in $(seq 1 240); do [ "$(grep -c "" $W/deepown.txt)" -gt "$n" ] && break; sleep 5; done
powershell.exe -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | Where-Object { \$_.CommandLine -match 'deepown\.py' } | ForEach-Object { Stop-Process -Id \$_.ProcessId -Force }"; sleep 1
cat $W/deepown.txt >> $W/deepown-prev.txt; (SG_CORES=${1:-little} nohup python -X utf8 deepown.py 200000 110 5 > $W/deepown.txt 2>&1 &)
date "+%H:%M:%S 背景深搜已換新版"
