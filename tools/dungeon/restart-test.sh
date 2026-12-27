#!/bin/bash
# 測試用：重開測試版（另一個資料夾、另一個埠），不影響正式的紀錄
P=E:/sanguo-you-ruhe/outputs/phone-native/dungeon-test
pid=$(netstat -ano | grep "127.0.0.1:8778 .*LISTENING" | awk '{print $NF}' | head -1); [ -n "$pid" ] && taskkill //F //PID $pid > /dev/null
(SG_WORK=$P SG_PORT=8778 SG_NICE=${NICE:-3} nohup python -X utf8 -u server.py --no-browser > $P/server.txt 2>&1 &)
for i in 1 2 3 4 5 6 7 8 9 10 11 12; do sleep 1; curl -s -m 3 -o /dev/null http://127.0.0.1:8778/api/state && break; done; cat $P/server.txt | tail -3
