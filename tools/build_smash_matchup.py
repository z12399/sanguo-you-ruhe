"""把闖天關各敵陣的現用隊整理成網站用的 site/data/smash-matchup.json。

第 40～149 關：evidence/smash-retest-20261226/site-teams.json（12/26 持卡重算）。
第 150～499 關：evidence/smash-invest-20261228/high-floors.json（多了 308～317，隊伍另外重選）；
其中 evidence/smash-timing-20261229/site-teams.json 有的敵陣改用那份（12/29 時機排法，第 150 關後 8 組、第 149 關前 5 組）；
再由 evidence/smash-ladder-20261230/site-teams.json 覆蓋（12/30，第 150 關後 5 組、第 149 關前 3 組換隊、3 組改用沙摩柯 77 級重算）。
每組敵陣每段只放一隊；沒測的關數填 null。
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
HI = J('evidence/smash-invest-20261228/high-floors.json')
NEW = J('evidence/smash-timing-20261229/site-teams.json'); assert NEW['floors'] == HI['floors']
N2 = J('evidence/smash-ladder-20261230/site-teams.json'); assert N2['floors'] == HI['floors'] and N2['low']['floors'] == NEW['low']['floors']
LOW = {'floors': NEW['low']['floors'], 'teams': NEW['low']['teams'] + N2['low']['teams']}; NEW = {t['id']: t for t in NEW['teams'] + N2['teams']}
HI['teams'] = [NEW.get(t['id'], t) for t in HI['teams']]
FL = [f for f in SRC['floors'] if f < 150] + HI['floors']
for t in LOW['teams']:                         # 第 149 關前也換的敵陣
    x = next(x for x in out if x['id'] == t['id']); r = dict(zip(LOW['floors'], t['rates']))
    x['main'] = {'team': t['team'], 'strategy': SID[t['sid']], 'gate': t['gate'], 'rates': [r.get(f) for f in SRC['floors']]}
for x in out:                                  # 舊隊只到第 149 關；第 150 關的數字移到新的一段
    r = dict(zip(SRC['floors'], x['main']['rates'])); x['main']['rates'] = [r.get(f) if f < 150 else None for f in FL]
sec = next(s for s in lv['sections'] if s['start'] == 150)
for t in HI['teams']:
    foe = next(l for l in sec['lineups'] if l['id'] == t['id'])
    out.append({'id': t['id'], 'name': foe['name'], 'from': 150, 'to': sec['end'], 'enemy': foe['cards'], 'enemy_strategy': foe['strategy'],
                'main': {'team': t['team'], 'strategy': SID[t['sid']], 'gate': t['gate'],
                         'rates': [None if f < 150 else t['rates'][HI['floors'].index(f)] for f in FL]}})
d = {'date': SRC['roster'], 'samples': SRC['samples'], 'floors': FL, 'groups': out}
(R / 'site/data/smash-matchup.json').write_text(json.dumps(d, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
print(len(out), '組')
