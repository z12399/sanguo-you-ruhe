"""tr_fine 加符文與兵法覆寫：SID=5 LVL=60 GATE=4 python tr.py 情境 種子 基因..."""
import sys,os,runpy
sys.path.insert(0,'tools/phone-native');sys.path.insert(0,'src')
import export_cases_rune  # 套用符文修補
from sanguo._guild_boss import search as S
_orig=S.compose_case
def compose_case(scen,lineup,seed,max_size=None):
    r=_orig(scen,lineup,seed,max_size)
    p=r['native_replay_json']['playerinfodown']
    if os.environ.get('SID'):p['strategy']=dict(p['strategy'],id=int(os.environ['SID']),level=int(os.environ.get('LVL','60')))
    if os.environ.get('GATE'):p['strategystartturn']=int(os.environ['GATE'])
    return r
S.compose_case=compose_case
sys.argv=['tr_fine.py']+sys.argv[1:]
runpy.run_path('handoff/gpt-20261103/tools/tr_fine.py',run_name='__main__')
