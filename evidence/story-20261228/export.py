"""把複驗批次整理成 results.json（不需要手機）。"""
from nh import *
D={}
for t in ('v1','v1e0','v2','v2u','v2e0'):
    q=json.loads((OUT/t/'teams.json').read_text('utf8')); H.update(q['cards'])
    D[t]=dict(stage=q['stage'],seed_start=q['start'],battles=q['n'],enemy_gate=q['eg'],teams=[dict(cards=[desc(x)+('（假設改動）' if isinstance(x,str) else '') for x in r['team']],strategy=r['sid'],gate=r['gate'],cost=cost(r['team']),wins=r['wins'],enemy_left=round(r['left'],2),wall_broken=r['wallbreak'],rounds=round(r['rnd'],1)) for r in summary(t,show=False)])
Path('evidence/story-20261228/results.json').write_text(json.dumps(D,ensure_ascii=False,indent=1),'utf8')
