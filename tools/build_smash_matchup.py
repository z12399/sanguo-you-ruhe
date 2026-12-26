"""把闖天關各敵陣的現用隊整理成網站用的 site/data/smash-matchup.json。

隊伍與勝率：evidence/smash-retest-20261226/site-teams.json（12/26 持卡重算）；每組敵陣只放一隊。
"""
import json
from pathlib import Path
R = Path(__file__).resolve().parents[1]
SID = dict(enumerate('雷暴 援兵 石膚 破魔 鼓舞 骨刺 爆破 復生 毀滅 術鏡 淨化'.split(), 1))
J = lambda p: json.loads((R / p).read_text(encoding='utf-8'))
SRC = J('evidence/smash-retest-20261226/site-teams.json'); lv = J('site/data/levels-smash.json')

out = []
for t in SRC['teams']:
    if t['kind'] == '低關':       # 呂布 302 對調版：低關只多 0～2 點、第 120 關以上更差，不採用
        continue
    gid = t['id']
    secs = [s for s in lv['sections'] if s['end'] <= 149 and s['start'] >= 40 and any(l['id'] == gid for l in s['lineups'])]
    foe = next(l for l in secs[0]['lineups'] if l['id'] == gid)
    out.append({'id': gid, 'name': foe['name'], 'from': min(s['start'] for s in secs), 'to': max(s['end'] for s in secs),
                'enemy': foe['cards'], 'enemy_strategy': foe['strategy'],
                'main': {'team': t['team'], 'strategy': SID[t['sid']], 'gate': t['gate'], 'rates': t['rates']}})
d = {'date': SRC['roster'], 'samples': SRC['samples'], 'floors': SRC['floors'], 'groups': out}
(R / 'site/data/smash-matchup.json').write_text(json.dumps(d, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
print(len(out), '組')
