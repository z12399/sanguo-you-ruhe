#!/bin/bash
# watch4.sh <分鐘> <到第幾關就回報> <重置剩幾次就回報>：求快時用。輸一兩場是預期內的，不回報；停下、出錯、到指定關、重置剩太少、手機亮紅燈、看門狗沒在跑、12 分鐘沒新進度、時間到才結束並印摘要
{ # 整段讀完再跑，執行中改檔也不受影響
W=E:/sanguo-you-ruhe/outputs/phone-native/rog; END=$(( $(date +%s) + ${1:-60} * 60 )); G=${2:-999}; WHY=時間到
snap() { python -X utf8 -c "
import json; d=json.load(open('$W/run.json',encoding='utf-8')); w=[e for e in d['log'] if 'win' in e]; l=d.get('left',{}); print(max(e['stage'] for e in w if e['win']), sum(1-e['win'] for e in w), l.get('刷新',10), l.get('重置',10))"; }
old() { echo $(( $(date +%s) - $(stat -c %Y "$1" 2>/dev/null || echo 0) )); }
s0="$(snap)"; r0="${s0#* }"
while [ $(date +%s) -lt $END ]; do
  grep -q "程式結束" $W/auto.log && { sleep 25; grep -q "程式結束" $W/auto.log && { WHY=推關程式停下; break; }; }
  s="$(snap 2>/dev/null)"; [ -n "$s" ] && { [ "${s%% *}" -ge "$G" ] && { WHY=到指定關; break; }; [ "${s##* }" -le "${3:-4}" ] && { WHY=重置剩太少; break; }; }
  [ -e $W/charging-hard ] && { WHY="手機紅燈 $(cat $W/charging-hard)"; break; }
  [ $(old $W/guard.json) -gt 180 ] && { WHY=看門狗沒在跑; break; }
  [ $(old $W/auto.log) -gt 720 ] && { WHY="12 分鐘沒有新進度"; break; }
  sleep 15
done
date "+%m-%d %H:%M 結束原因：$WHY"; echo "最大關數 敗 剩刷新 剩重置：$s0 → $(snap)"; tail -4 $W/auto.log | cut -c1-300; cat $W/guard.json; echo
python -X utf8 -c "
import json; d=json.load(open('$W/run.json',encoding='utf-8')); w=[e for e in d['log'] if 'win' in e][-12:]; print('最近', ' '.join('%d:%.0f%%%s' % (e['stage'], 100*e['p'], '' if e['win'] else '敗') for e in w))"; grep "等級核對\|等級不符" $W/auto.log $W/auto-prev.log | tail -2 | cut -c1-200
exit
}
