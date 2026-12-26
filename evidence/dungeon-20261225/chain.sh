#!/bin/bash
# chain.sh：等目標隊（target.py）算完，接著算願望卡（wish.py），都用大核心、推關程式要用手機時自動讓路
{
W=E:/sanguo-you-ruhe/outputs/phone-native/rog
alive() { powershell.exe -NoProfile -Command "@(Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | Where-Object { \$_.CommandLine -match '$1' }).Count" | tr -d '\r'; }
while [ "$(alive 'target\.py ')" != 0 ]; do sleep 30; done
echo "$(date +%H:%M:%S) 目標隊算完，開始算願望卡"
SG_CORES=big SG_BG=1 python -X utf8 wish.py ${1:-7200} > $W/wish.txt 2>&1
echo "$(date +%H:%M:%S) 願望卡算完"
exit
}
