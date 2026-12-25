"""把 WORK/run.json 的逐關紀錄轉成 docs/dungeon-run-20261225.md 的表格（卡名用繁體）。"""
import json, sys, rogsim as R
from pathlib import Path
import ui
t = ui._occ.OpenCC('s2t').convert
SN = {1: '雷暴', 2: '援兵', 3: '石膚', 4: '破魔', 5: '鼓舞', 6: '骨刺', 7: '爆破', 8: '復生', 9: '毀滅', 10: '術鏡', 11: '淨化', 12: '修葺', 13: '禁言', 14: '繳械', 15: '封印', 16: '暈眩'}
d = json.load(open(R.WORK / 'run.json', encoding='utf-8')); L = []
for e in d['log']:
    if 'cards' in e: L.append('| %d 前 | 選卡 | %s | 從 %s | %s |' % (e['stage'], '、'.join(map(t, e['cards'])), '、'.join(map(t, e['opts'])), t(e.get('why', ''))))
    elif 'ins' in e and 'to' in e: L.append('| %d 前 | 銘文 | %s→%s%s | 從 %s | %s |' % (e['stage'], t(e['ins']), t(e['to']), '（蓋掉%s）' % t(e['old']) if e.get('old') else '', '、'.join(map(t, e['opts'])), t(e.get('why', ''))))
    elif 'deck' in e:
        ins = e.get('ins') or [''] * len(e['deck'])
        L.append('| %d | **%s** | %s（模擬 %.0f%%） | %s＋%s | %s |' % (e['stage'], '勝' if e.get('win') else '敗', t(R.ROG[e['lid']].get('name')), 100 * e['p'], '、'.join(t(n) + ('［%s］' % t(i) if i else '') for n, i in zip(e['deck'], ins)), SN[e['sid']], t(e.get('why', ''))))
    elif 'note' in e: L.append('| %s | %s | %s | | |' % (e.get('stage', ''), e.get('kind', '備註'), e['note']))
print('| 關 | 結果 | 敵陣／選擇 | 出戰或候選 | 理由（第 128 關後才開始記；第 166 關前的理由是用偏弱的敵人算的，看相對差距就好） |\n|---|---|---|---|---|\n' + '\n'.join(L))
