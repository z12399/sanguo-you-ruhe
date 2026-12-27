#!/bin/bash
# 測試用：不連手機、勝負亂編，只看整個流程會不會出錯。用法：restart-fake.sh [走到第幾關] [最多幾秒] [每次計算幾秒] [keep]；不給關數就只重開；前面加 HARD=2 可以讓假的對手變難，用來測輸了、重置、刷新
F=E:/sanguo-you-ruhe/outputs/phone-native/dungeon-fake; mkdir -p $F
pid=$(netstat -ano | grep "127.0.0.1:8779 .*LISTENING" | awk '{print $NF}' | head -1); [ -n "$pid" ] && taskkill //F //PID $pid > /dev/null
rm -f $F/bg-error.txt $F/error.txt; (SG_FAKE=${HARD:-1} SG_WORK=$F SG_PORT=8779 nohup python -X utf8 -u server.py --no-browser > $F/server.txt 2>&1 &)
for i in 1 2 3 4 5 6 7 8 9 10; do sleep 1; curl -s -m 3 -o /dev/null http://127.0.0.1:8779/api/state && break; done
[ -n "$1" ] && (timeout ${2:-240} python -X utf8 -u selfplay.py 8779 $1 ${3:-3} $4 > $F/play.txt 2>&1 &)
true
