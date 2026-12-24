import sys;sys.path[:0]=['tools/combo','tools/phone-native','src','outputs/phone-native/diag79']
import smash_matchup,trace_guild,combo_graph as g
from inscription_conflicts import *
cat=g.Catalog();model=LoadoutModel(GameCatalog(RUNTIME_MANIFEST));b=NativeBattle(trace_guild.os.environ['SANGUO_NATIVE_LIBRARY'],ROOT,manifest=RUNTIME_MANIFEST);b.load_combat_config()
for c,n in((169,'凌操'),(180,'孫魯育'),(160,'紫虛'),(142,'魔孟獲'),(186,'徐芸'),(42,'呂蒙')):
    r={}
    for i in(2201,2200,2241,2205,2164,2054,2208,2250,2212):
        try:r[cat.skills[str(i)].get('Name')]='x' if model.native_conflict(b,candidate_slot='inscription',card_id=c,stars=5,existing_skill_id=0,candidate_skill_id=i)['native_conflict'] else 'ok'
        except Exception as e:r[i]=repr(e)[:60]
    print(n,r)
