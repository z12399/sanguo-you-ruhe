"""把本機唯讀讀出的道具、兵法、銘文、卡魂整理成 items.json（不含帳號資料）。

用法：python evidence/roster-20261225/build_items.py <本機私有資料夾>
私有資料夾要有 extra.json（玩家資料區與各張表的原始位元組，含帳號編號，不入 Git）、strategy-cost-live.json。
"""
import json, os, struct, sys
import xml.etree.ElementTree as ET
from pathlib import Path
import opencc
sys.stdout.reconfigure(encoding='utf-8')
ROOT = Path(os.environ.get('SG_ROOT', Path(__file__).resolve().parents[2])); C = ROOT / 'outputs/live-config-20261225/config'; P = Path(sys.argv[1])
CC = opencc.OpenCC('s2t'); FIX = str.maketrans({'羣': '群', '糉': '粽', '淩': '凌', '衆': '眾', '裏': '裡'})
T = lambda s: CC.convert(s or '').translate(FIX).replace('曹衝', '曹沖')
x = json.loads((P / 'extra.json').read_text('utf8')); ints = bytes.fromhex(x['ints'])
at = lambda off: struct.unpack_from('<i', ints, off)[0]
table = lambda key: {a: b for a, b in (struct.unpack_from('<ii', bytes.fromhex(p)) for _, p in x[key]) if b}
cards = {int(e.get('ID')): e for e in ET.parse(C / 'CardBaseInfo.xml').getroot().iter('Card') if e.get('Name')}
skills = {int(e.get('ID')): T(e.get('Name')) for e in ET.parse(C / 'CardSkill.xml').getroot().iter('Skill') if e.get('Name')}
tier = {int(e.get('id')): int(e.get('rare')) for e in ET.parse(C / 'Inscription.xml').getroot().iter() if e.get('id') and e.get('rare')}
cost = json.loads((P / 'strategy-cost-live.json').read_text('utf8'))['2']            # 第 n 項＝升到 n 級的花費
money = {'0': '銅錢', '1': '元寶', '2': '水晶'}                                        # 對應客戶端三種升級確認文字
strat = {int(e.get('ID')): e for e in ET.parse(C / 'Strategy.xml').getroot().iter('Strategy')}
seen, mem = '讀法 12/23 對過畫面', '只讀記憶體'
item = lambda name, n, src, use='': {'name': name, 'count': n, 'checked': src, 'use': use}
pills, tickets, ins, souls = table('0x1420'), table('0x1438'), table('0x1450'), table('0x1408')
out = {
    'captured': '2026-12-25', 'player': {'level': at(0x48), 'vip': at(0x44), 'cost_limit': at(0x58), 'deck_slots': at(0x5c)},
    'items': [item('元寶', at(0x64), seen), item('銅錢', at(0x60), seen), item('水晶', at(0x88), seen, '修葺、禁言、繳械、封印升級'),
              item('體力丸', at(0x70), seen, '每顆 +20 體力'), item('精力丸', at(0x78), seen, '每顆 +3 精力'),
              item('進階綠丹', pills.get(1, 0), seen), item('進階藍丹', pills.get(2, 0), seen), item('進階紫丹', pills.get(3, 0), seen), item('進階金丹', pills.get(4, 0), seen),
              item('覺醒丹', pills.get(5, 0), seen, '五階升六階'), item('突破丹', pills.get(6, 0), seen, '六階升七階'), item('化龍丹', pills.get(7, 0), seen, '七階升八階'),
              item('金禮券', tickets.get(0, 0), seen, '兌換商店'), item('銀禮券', tickets.get(1, 0), seen, '競技場掉落'), item('銅禮券', tickets.get(2, 0), seen, '通天塔與劇情副本掉落'),
              item('混沌石', ins.get(0, 0), seen, '洗銘文'),
              item('勳章', at(0x68), mem), item('令牌', at(0x74), mem), item('虎符', at(0x7c), mem), item('玄玉', at(0x80), mem), item('龍鱗', at(0x84), mem)],
    'strategies': [], 'strategy_cost_by_level': {str(n): cost[n] for n in range(2, 61)},
    'inscriptions': [{'id': i, 'name': skills[i], 'tier': tier[i], 'count': n} for i, n in sorted(ins.items(), key=lambda q: (-tier.get(q[0], 0), -q[1], q[0])) if i],
    'souls': [{'id': i, 'name': T(cards[i].get('Name')), 'camp': cards[i].get('shili'), 'rare': cards[i].get('Rare'), 'count': n} for i, n in sorted(souls.items())],
}
for _, raw in x['strategies']:
    _, sid, lv = struct.unpack_from('<iii', bytes.fromhex(raw), 4); e = strat[sid]
    out['strategies'].append({'name': T(e.get('Name')), 'level': lv, 'to_60': sum(cost[lv + 1:61]) if e.get('growexp') == '2' and lv < 60 else 0, 'currency': money[e.get('gold')]})
(Path(__file__).parent / 'items.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', 'utf8')
print(out['player']); print([(i['name'], i['count']) for i in out['items']]); print([(s['name'], s['level'], s['to_60'], s['currency']) for s in out['strategies']])
for t in (8, 7, 6, 5, 4, 3, 2, 1):
    L = [i for i in out['inscriptions'] if i['tier'] == t]; print(t, '階', len(L), '種', sum(i['count'] for i in L), '顆', ' '.join(f"{i['name']}×{i['count']}" for i in L)[:300])
print('卡魂', len(out['souls']))
