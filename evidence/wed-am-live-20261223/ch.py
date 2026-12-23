from tr import *
from collections import Counter
b=T.engine(); cold=b.checkpoint(); f=1; tot=Counter(); tg=Counter(); 
seeds=[210000000+i for i in range(8)]
for sd in seeds:
    if not f:
        b.restore(cold)
        for l in(b.skill_emissions,b.damage_entries,b.strategy_emissions): l.clear()
    f=0
    r=play(b,V['沙冥陳祝'],sd)
    own=[w for w in b.skill_emissions if w['source_card_id'] in CARDS and '陈宫' in nm(w['source_card_id'])]
    if sd==seeds[0] and own: print(own[0]); print({k:v for k,v in r['rnd'][6]['players']['up']['field'][0].items() if k in('card_id','hp','attack','buffs')})
    for w in own: tot[T.skill(w['skill_id'])]+=1
    on=[u for u in r['rnd'] if any('陈宫' in nm(c['card_id']) for c in r['rnd'][u]['players']['down']['field'])]
    print(sd,'陳宮在場回合',on)
    for u in on+[on[-1]+1] if on else []:
        print('  R',u,'敵',' '.join(f"{nm(c['card_id'])}[{c['hp']} a{c['attack']}]" for c in r['rnd'][u]['players']['up']['field']))
print(tot)
