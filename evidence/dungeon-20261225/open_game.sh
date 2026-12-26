#!/bin/bash
# open_game.sh：把遊戲模擬器和遊戲打開（使用者關掉以後要接手推關時用）。已經開著就不重開；只開到遊戲的第一個畫面並截圖，公告和「開始遊戲」要看過畫面再按。
# 之後的步驟：看截圖 → 關公告 → 開始遊戲 → 征戰 → 探地牢地圖 → 核對上一關的勝負 → 拿掉 WORK/pause → restart.sh → watch2.sh
export MSYS_NO_PATHCONV=1 ANDROID_AVD_HOME='E:/sanguo-you-ruhe-local/android-avd'
A=${ADB:-adb}; S=emulator-5582; EMU=${EMU:-/c/Users/DefaultUser/AppData/Local/Android/Sdk/emulator/emulator.exe}
OUT=${1:-E:/sanguo-you-ruhe-local/private/dungeon-20261225/open.png}; LOG=${LOG:-E:/sanguo-you-ruhe-local/logs/emu-$(date +%Y%m%d-%H%M).log}
say() { echo "$(date +%H:%M:%S) $*"; }
up() { [ "$(timeout 8 "$A" -s $S shell getprop sys.boot_completed 2>/dev/null | tr -d '\r')" = 1 ]; }
if up; then say 模擬器已經開著
elif [ "$(powershell.exe -NoProfile -Command "@(Get-CimInstance Win32_Process | Where-Object { \$_.Name -match 'qemu' -and \$_.CommandLine -match 'SanguoResearch11' }).Count" | tr -d '\r')" != 0 ]; then say 模擬器正在開，等它開好
else say 開模擬器; (nohup "$EMU" -avd SanguoResearch11 -port 5582 -no-snapshot-save -no-boot-anim > "$LOG" 2>&1 &); fi
T0=$(date +%s); while ! up; do [ $(( $(date +%s) - T0 )) -gt ${LIMIT:-100} ] && { say 等太久還沒開好，再執行一次會接著等; exit 1; }; sleep 2; done
say 模擬器開好了; sleep ${SETTLE:-4}
if [ -n "$(timeout 8 "$A" -s $S shell pidof org.longs.cardgame.google | tr -d '\r')" ]; then say 遊戲已經開著
else say 開遊戲; timeout 15 "$A" -s $S shell monkey -p org.longs.cardgame.google -c android.intent.category.LAUNCHER 1 > /dev/null 2>&1; sleep ${LOAD:-25}; fi
timeout 15 "$A" -s $S exec-out screencap -p > "$OUT"; say "截圖 $OUT（$(stat -c %s "$OUT") bytes）"
