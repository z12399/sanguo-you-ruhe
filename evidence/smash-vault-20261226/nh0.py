import sys;sys.path[:0]=['tools/combo','tools/phone-native','src','outputs/phone-native/diag79']
from r25 import *
import trace_guild
from inscription_conflicts import *
model=LoadoutModel(GameCatalog(RUNTIME_MANIFEST));b=NativeBattle(trace_guild.os.environ['SANGUO_NATIVE_LIBRARY'],ROOT,manifest=RUNTIME_MANIFEST);b.load_combat_config()
N={}
for x in M.CARDS.values(): N[x['ins_tw']]=x['card']['inscription']
W={n:N[n] for n in('推拿5','神速','冥陣','豪氣','假死3','重生5','天罡','還魂','城主','淨化5','修葺5','自愈5','緩速') if n in N}
W.update({'假死5':2205,'幻化!':2241,'紅瞳!':2242,'青龍!':2247,'白虎!':2248,'命運!':2251,'開陽!':2254,'麒麟!':2255,'明王!':2258,'七殺!':2245,'亂世!':2256,'神農!':2252})
o={}
for st in(1,5): o[st]={n:i for n,i in W.items() if not model.native_conflict(b,candidate_slot='inscription',card_id=75,stars=st,existing_skill_id=0,candidate_skill_id=i)['native_conflict']};print(st,'不能裝',[n for n in W if n not in o[st]])
json.dump(o,open('outputs/phone-native/diag79/nh0.json','w'))
print([(k,lab(k),x['card']['hp'],x['card']['attack'],x['cost']) for k,x in M.CARDS.items() if x['card']['id']==75])
