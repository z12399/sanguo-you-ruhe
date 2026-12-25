#!/bin/bash
# watch2.sh <分鐘> <到第幾關就回報>：背景看著推關程式；停下、出錯、到指定關、用掉刷新／重置或時間到就結束並印摘要
W=E:/sanguo-you-ruhe/outputs/phone-native/rog; END=$(( $(date +%s) + ${1:-60} * 60 )); G=${2:-999}
snap() { python -X utf8 -c "
import json; d=json.load(open('$W/run.json',encoding='utf-8')); w=[e for e in d['log'] if 'win' in e]; l=d.get('left',{}); print(max(e['stage'] for e in w if e['win']), sum(1-e['win'] for e in w), l.get('刷新',10), l.get('重置',10))"; }
s0="$(snap)"; r0="${s0#* }"
while [ $(date +%s) -lt $END ]; do
  grep -q "停止\|停在\|Traceback" $W/auto.log && break
  s="$(snap 2>/dev/null)"; [ -n "$s" ] && { [ "${s%% *}" -ge "$G" ] || [ "${s#* }" != "$r0" ]; } && break
  sleep 10
done
date "+%m-%d %H:%M"; echo "最大關數 敗 剩刷新 剩重置：$s0 → $(snap)"; tail -4 $W/auto.log | cut -c1-300
python -X utf8 -c "
import json; d=json.load(open('$W/run.json',encoding='utf-8')); w=[e for e in d['log'] if 'win' in e][-12:]; print('最近', ' '.join('%d:%.0f%%%s' % (e['stage'], 100*e['p'], '' if e['win'] else '敗') for e in w)); import libd; print('電量', libd.battery())"
