"""產生主線關 SPEC：mks.py OUT STORY DIFF NSEEDS SID 'name=card1,card2,...' ...（cost 上限 166 檢查）"""
import json, sys
out, story, diff, ns, sid = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
n = json.load(open('outputs/player-current-cost-source-20261101/v2-with-ui-limits/capture20261213/snapshot.public.json', encoding='utf-8'))['snapshot']['state']['cost_source']['owned_card_costs']
cost = {r['instance']: r['cost'] for r in n}
K = {r['instance']: dict(r['card'], skin=0) for r in n}
import xml.etree.ElementTree as ET
NM = {c.get('ID'): c.get('Name') for c in ET.parse('evidence/client-resources/runtime-cache-google-20261031/assets/config/CardBaseInfo.xml').getroot().iter('Card')}
V = {}
for a in sys.argv[6:]:
    name, cs = a.split('=')
    raw = cs.split(','); cs = [x.split(':')[0] for x in raw]
    mods = {}
    for x in raw:
        m = dict(stars=None)
        for t in x.split(':')[1:]:
            mods.setdefault(x.split(':')[0], {})[{'s': 'stars', 'i': 'inscription', 'l': 'level'}[t[0]]] = int(t[1:])
    c = sum(cost[x] for x in cs)
    if c > 166: print('超 cost', name, c); continue
    nm = [NM[str(K[x]['id'])] for x in cs]
    if len(set(nm)) < len(nm): print('同名', name, nm); continue
    V['%s c%d' % (name, c)] = {'lineup': ['card82'], 'down_cards': [dict(K[x], **mods.get(x, {})) for x in cs], 'player_level': 76, 'sid': sid, 'lvl': 60, 'gate': 0}
json.dump({'floor': story, 'story': story, 'diff': diff, 'seeds': list(range(170000, 170000 + ns)), 'player_wall': 45000,
           'enemy_gate': 0, 'variants': V}, open(out, 'w', encoding='utf-8'), ensure_ascii=False)
print(len(V))
