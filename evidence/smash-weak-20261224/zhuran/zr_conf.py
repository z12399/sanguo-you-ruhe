import sys,json;sys.path[:0]=['tools/combo','tools/phone-native','src','outputs/phone-native/diag79']
import smash_matchup,trace_guild,combo_graph as g
from inscription_conflicts import *
from sanguo._guild_boss import search as S
cat=g.Catalog();model=LoadoutModel(GameCatalog(RUNTIME_MANIFEST));b=NativeBattle(trace_guild.os.environ['SANGUO_NATIVE_LIBRARY'],ROOT,manifest=RUNTIME_MANIFEST);b.load_combat_config()
ok=[];bad=[]
for i in S.obtainable_inscriptions():
    c=model.native_conflict(b,candidate_slot='inscription',card_id=163,stars=5,existing_skill_id=0,candidate_skill_id=int(i))['native_conflict']
    (bad if c else ok).append([int(i),cat.skills[str(i)].get('Name')])
json.dump({'ok':ok,'bad':bad},open('outputs/phone-native/diag79/zr_conf.json','w',encoding='utf-8'),ensure_ascii=False)
print('可裝',len(ok),' '.join(f'{n}{i}' for i,n in ok));print('衝突',' '.join(f'{n}{i}' for i,n in bad))
