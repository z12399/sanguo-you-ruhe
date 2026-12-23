import json,sys
D='card194';M='new31~60+2200';H='card82';Z='card212';G='card260';J='card225~60+2260'
def sha(i=0,l=70): return f'new170@1~{l}'+(f'+{i}' if i else '')
def chen(i=2156): return f'card117+{i}'
def zhu(i=2154): return f'card73+{i}'
def team(s=0,c=None,z=2154,l=70):  # c None=華佗
    return [D,sha(s,l),M,H if c is None else chen(c),zhu(z),Z,G,J]
def spec(name,variants,seed0,n,sid):
    json.dump({'variants':{k:{'lineup':v,'sid':sid,'lvl':60,'gate':3} for k,v in variants.items()},'seeds':list(range(seed0,seed0+n))},open(f'{sys.path[0]}/{name}.json','w'))
sys.path.insert(0,'src')
from sanguo._guild_boss import io,search as S
_sc=io.read('models/boss-rotation-special1002-scenario-20261102-v2.json')
def cost(t):
    r,i,c,_=io.load_sources(_sc); res=S.apply_hypothetical(t,r,c); S.check_unique_names(res,r); S.check_inscription_conflicts(res,r)
    return sum(c[a]['cost'] for a in res)
HERE='C:/Users/DefaultUser/AppData/Local/Temp/claude/s/583142897095/scratchpad/w'
def go(name,v,seed0,n,sid=7,gate=3,cap=166):
    ok={}
    for k,t in v.items():
        try: x=cost(t)
        except Exception as e: print('skip',k,e); continue
        if x>cap: print('over',k,x); continue
        ok[k]=t
        if len(v)<25: print(k,x)
    json.dump({'variants':{k:{'lineup':t,'sid':sid,'lvl':60,'gate':gate} for k,t in ok.items()},'seeds':list(range(seed0,seed0+n))},open(f'{HERE}/{name}.json','w'))
