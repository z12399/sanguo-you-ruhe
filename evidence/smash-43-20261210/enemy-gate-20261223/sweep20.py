"""網站 20 組隊在敵方兵法第 3 回合起(舊假設)與第 5 回合起(實測)的勝率。site.py export|report 層"""
import json,random,shutil,sys
sys.path[:0]=['tools/phone-native','src']
from pathlib import Path
import types
class _C:
    def __init__(s,*a):pass
    def convert(s,t):return t
sys.modules['opencc']=types.SimpleNamespace(OpenCC=_C)  # 只影響卡名顯示
import export_smash as X, guild_instance as G
D=Path('outputs/phone-native/diag79');SID={'石膚':3,'鼓舞':5,'復生':8,'淨化':11,'破魔':4,'爆破':7}
mode,fl=sys.argv[1],int(sys.argv[2]);O=D/f'site{fl}'
teams=json.load(open('site/data/smash-prep.json',encoding='utf-8'))
if mode=='export':
    O.mkdir();shutil.copytree(D/'base/config',O/'config');shutil.copy(D/'base/boot.txt',O/'boot.txt')
    roster={x['instance']:x['card'] for x in json.load(open(G.ROSTER,encoding='utf-8'))['cards']}
    rows=[];meta=[]
    for t in teams:
        cards=[dict(roster['card%d'%c['instance']]) for c in t['team']]
        for c,w in zip(cards,t['team']): assert (c['stars'],c['level'])==(w['star'],w['level']),(t['id'],w,c)
        node=X.smash_level(t['id'])
        for gate in (0,5):
            for k in range(400):
                seed=77000000+k
                up,_=X.enemy_cards(node,random.Random(seed*1000003+7),{},fl+39,None)
                info={'name':'smash','playerid':0,'level':70,'icon':int(node.get('icon')),'hp':3000*(fl-22),'strategystartturn':gate,'serverid':0,
                  'strategy':{'uid':0,'id':int(node.get('StrategyID')),'level':int(node.get('StrategyLevel')),'exp':0,'locked':0},'card':up}
                st={'info':info,'pos':-1,'hp':0,'base':0,'max_turns':80}
                b=G.payload(st,cards,SID[t['strategy']],0,seed)
                rows.append(G.case_line(len(rows),f"{t['id']}/{gate}/{seed}",st,b,b['playerinfodown']['card'],up));meta.append((t['id'],gate))
    (O/'cases.tsv').write_text('\n'.join(rows)+'\n',encoding='utf-8',newline='\n');json.dump(meta,open(O/'m.json','w'))
else:
    m=json.load(open(O/'m.json'));w={}
    err=0
    for l in open(O/'phone-results.jsonl',encoding='utf-8'):
        if l[0]!='{':continue
        r=json.loads(l)
        if 'error' in r: err+=1; first=r; continue
        a=w.setdefault(tuple(m[r['index']]),[0,0]);a[0]+=r['down_win'];a[1]+=1
    print('錯誤',err,first if err else '')
    for t in teams:
        p=[x for x in t['rates'] if x[0]==fl]
        a,b=w[(t['id'],0)],w[(t['id'],5)]
        print(t['id'],t['name'],t['strategy'],'網站%.1f'%(100*p[0][1]/p[0][2]) if p else '-','舊%.1f'%(100*a[0]/a[1]),'第5回合%.1f'%(100*b[0]/b[1]),b[1])
