#!/bin/bash
# redeep.sh [now]：等背景深搜搜完目前這組（多一行紀錄）才換上新程式重開；now＝不等。
# 開兩個：省電核心一直算 300～328（邊算邊充），大核心在推關程式閒著而且電量夠時算第 301 關後才出現的 329～338
{ # 整段讀完再跑，執行中改檔也不受影響
W=E:/sanguo-you-ruhe/outputs/phone-native/rog; n=$(grep -c "" $W/deepown.txt); [ "$1" = now ] || for i in $(seq 1 240); do [ "$(grep -c "" $W/deepown.txt)" -gt "$n" ] && break; sleep 5; done
powershell.exe -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | Where-Object { \$_.CommandLine -match 'deepown\.py' } | ForEach-Object { Stop-Process -Id \$_.ProcessId -Force }"; sleep 1
cat $W/deepown.txt >> $W/deepown-prev.txt; [ -e $W/deepown2.txt ] && cat $W/deepown2.txt >> $W/deepown-prev.txt
(SG_CORES=little SG_BG=1 nohup python -X utf8 deepown.py 200000 110 5 300-328 > $W/deepown.txt 2>&1 &)
(SG_CORES=big SG_BG=1 nohup python -X utf8 deepown.py 200000 70 5 329-338 > $W/deepown2.txt 2>&1 &)
date "+%H:%M:%S 背景深搜已換新版"; exit
}
