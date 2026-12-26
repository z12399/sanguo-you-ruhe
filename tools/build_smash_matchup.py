"""把 tools/phone-native/smash_matchup.py 的結果整理成網站用的 site/data/smash-matchup.json。"""
import json
from pathlib import Path
R = Path(__file__).resolve().parents[1]; E = R / 'evidence/smash-matchup-20261223'
SID = dict(enumerate('雷暴 援兵 石膚 破魔 鼓舞 骨刺 爆破 復生 毀滅 術鏡 淨化'.split(), 1))
J = lambda p: json.loads(p.read_text(encoding='utf-8'))
NEW = J(R / 'evidence/smash-weak-20261224/result.json')   # 12/24 弱點組重新組隊
cards = {**J(E / 'cards.json'), **NEW['cards']}; res = J(E / 'result.json'); lv = J(R / 'site/data/levels-smash.json')


def side(c, n):
    team = [cards[k] for k in c['team']]
    return {'team': team, 'strategy': SID[c['sid']], 'gate': c['gate'], 'rates': [round(100 * w / n, 1) for w in c['wins']]}


out = []
for gid, r in res.items():
    secs = [s for s in lv['sections'] if s['end'] <= 149 and s['start'] >= 40 and any(l['id'] == gid for l in s['lineups'])]
    foe = next(l for l in secs[0]['lineups'] if l['id'] == gid)
    # 主推＝三個常用強度（90～120 關）合計較高的那隊
    cs = sorted(r['curves'], key=lambda c: -sum(c['wins'][2:6]))
    out.append({'id': gid, 'name': foe['name'], 'from': min(s['start'] for s in secs), 'to': max(s['end'] for s in secs),
                'enemy': foe['cards'], 'enemy_strategy': foe['strategy'],
                'main': side(cs[0], r['samples']), 'alt': side(cs[1], r['samples'])})
for g in out:                     # 新隊當主推，原主推改當備選
    if g['id'] in NEW['groups']:
        n = NEW['groups'][g['id']]
        g['alt'] = g['main']
        g['main'] = {'team': [cards[k] for k in n.get('show', n['team'])], 'strategy': SID[n['sid']], 'gate': n['gate'], 'rates': n['rates']}
        if 'alt' in n:            # 同隊換兵法當備選
            g['alt'] = {**g['main'], 'strategy': SID[n['alt']['sid']], 'gate': n['alt']['gate'], 'rates': n['alt']['rates']}
d = {'date': '2026-12-26', 'samples': next(iter(res.values()))['samples'], 'floors': next(iter(res.values()))['floors'], 'groups': out}
(R / 'site/data/smash-matchup.json').write_text(json.dumps(d, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
print(len(out), '組')
