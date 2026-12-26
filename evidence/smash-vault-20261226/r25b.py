import sys;sys.path[:0]=['tools/combo','tools/phone-native','src','outputs/phone-native/diag79']
from r25 import *
import trace_guild
from inscription_conflicts import *
model=LoadoutModel(GameCatalog(RUNTIME_MANIFEST));b=NativeBattle(trace_guild.os.environ['SANGUO_NATIVE_LIBRARY'],ROOT,manifest=RUNTIME_MANIFEST);b.load_combat_config()
used={M.CARDS[k]['card']['id'] for t,*_ in teams25().values() for k in t};c=[]
for k,x in sorted(M.CARDS.items(),key=lambda a:-a[1]['card']['hp']):
    if x['card']['evolve']>=5 and x['card']['level']>=60 and x['card']['id'] not in used and x['tw'] not in('馬騰','諸葛恪') and x['card']['id'] not in[M.CARDS[z]['card']['id'] for z in c]: c.append(k)
c=c[:6];o={k:[i for i in(2245,2256,2252) if not model.native_conflict(b,candidate_slot='inscription',card_id=M.CARDS[k]['card']['id'],stars=M.CARDS[k]['card']['stars'],existing_skill_id=0,candidate_skill_id=i)['native_conflict']] for k in c}
for k in c: print(lab(k),M.CARDS[k]['card']['hp'],o[k])
json.dump(o,open('outputs/phone-native/diag79/r25b.json','w'))
