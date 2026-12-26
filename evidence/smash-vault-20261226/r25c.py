import sys;sys.path[:0]=['tools/combo','tools/phone-native','src','outputs/phone-native/diag79']
from r25 import *
import trace_guild,combo_graph as g
from inscription_conflicts import *
model=LoadoutModel(GameCatalog(RUNTIME_MANIFEST));b=NativeBattle(trace_guild.os.environ['SANGUO_NATIVE_LIBRARY'],ROOT,manifest=RUNTIME_MANIFEST);b.load_combat_config()
I={2245:'七殺!',2256:'亂世!',2252:'神農!',2241:'幻化!',2242:'紅瞳!',2247:'青龍!',2248:'白虎!',2251:'命運!',2254:'開陽!',2255:'麒麟!',2258:'明王!'}
T=teams25();o={}
for gr,(t,s,w,p) in T.items():
    print(gr,s,w,round(p,1),cost(t),'、'.join(lab(k)+'進'+str(M.CARDS[k]['card']['evolve']) for k in t))
    for k in t: o[k]=0
for k in o:
    c=M.CARDS[k]['card'];o[k]=[i for i in I if not model.native_conflict(b,candidate_slot='inscription',card_id=c['id'],stars=c['stars'],existing_skill_id=0,candidate_skill_id=i)['native_conflict']]
    print(lab(k),c['attack'],c['hp'],'不能裝',[I[i] for i in I if i not in o[k]])
json.dump(o,open('outputs/phone-native/diag79/r25c.json','w'))
