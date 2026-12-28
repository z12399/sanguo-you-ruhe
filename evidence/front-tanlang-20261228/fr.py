"""第一格（貪狼）換人：闖天關敵陣對照。隊伍取自網站 smash-matchup.json。"""
import sys,os,json,random,re,shutil,socket,subprocess as sp,time
from pathlib import Path
os.chdir('E:/sanguo-you-ruhe');sys.stdout.reconfigure(encoding='utf-8')
sys.path[:0]=['outputs/ev29/lib','src']
import smash_matchup as M
G,X=M.G,M.X
import importlib.util as iu
_s=iu.spec_from_file_location('ev','outputs/ev28/ev.py');ev=iu.module_from_spec(_s);_s.loader.exec_module(ev)
CS=json.load(open('outputs/ev29/cards26.json',encoding='utf8'))['cards']
def own(nm,ins=None,star=None,lv=None):
    """持有卡；ins 給了就換成該銘文（查衝突、重算統率）；lv 改等級重算面板"""
    a=ev.nz(nm);k=[x for x in CS if ev.nz(x['name'])==a or ev.nz(x['tw'])==a]
    if ins is not None:
        z=[x for x in k if ev.nz(x['ins_tw'] or '').strip('!')==ev.nz(ins).strip('!') and (star is None or x['card']['stars']==star)]
        base=max(z or k,key=lambda x:(x['card']['stars'],x['card']['level']))
    else: base=max(k,key=lambda x:(x['card']['stars'],x['card']['level']))
    c=dict(base['card'],skin=0,rune=0);c['inscription']=ev.INS[ev.nz(ins)] if ins else c['inscription']
    if lv: 
        h=G.panel(c['id'],lv);c.update(level=lv,attack=h[0],hp=h[1],evolve={60:4,70:5,80:6}.get(lv,6))
    if not ev.fits(c['id'],c['stars'],c['inscription'],0): return None
    r=ev.IR.get(c['inscription'],0)
    return c,int(ev.CBE[c['id']].get('cost'))+(0,0,0,1,1,2,2,3,3,4)[r],nm
LV={'沙摩柯':77}
SID=ev.SID
D=json.load(open('outputs/ev29/sm.json',encoding='utf8'))
def teams(fl):
    out={}
    for g in D['groups']:
        for v in g.values():
            for q in (v if isinstance(v,list) else [v]):
                if isinstance(q,dict) and q.get('team') and any(c['name']=='童淵' for c in q['team']):
                    r=q['rates']
                    if fl>=150 and r[8] is None or fl<150 and r[7] is None: continue
                    out[g['id']]=([own(c['name'],c['ins'],c['star'],LV.get(c['name'])) for c in q['team']],q['strategy'],q['gate'])
    return out
_n={}
def line(i,tag,T,sid,gate,gid,fl,s):
    node=_n.get(gid) or _n.setdefault(gid,X.smash_level(gid));up,_=X.enemy_cards(node,random.Random(s*1000003+7),{},fl+39,None)
    info={'name':'smash','playerid':0,'level':70,'icon':int(node.get('icon')),'hp':3000*(fl-22),'strategystartturn':int(node.get('AI')),'serverid':0,'card':up,
          'strategy':{'uid':0,'id':int(node.get('StrategyID')),'level':int(node.get('StrategyLevel')),'exp':0,'locked':0}}
    st={'info':info,'pos':-1,'hp':0,'base':0,'max_turns':80};b=G.payload(st,[dict(c[0]) for c in T],sid,gate,s,lvl=60,wall=45000)
    return G.case_line(i,str(tag),st,b,b['playerinfodown']['card'],up)
def ready():
    while 1:
        o=sp.run(ev.ADB+['shell',"dumpsys battery | grep -E 'level|temperature'"],capture_output=True,text=True).stdout;v=re.findall(r': (\d+)',o)
        with socket.socket() as k: k.settimeout(.3);h=k.connect_ex(('127.0.0.1',8777))==0
        if len(v)==2 and int(v[0])>=40 and int(v[1])<430 and not h: return
        print('等手機',v,'助手開著' if h else '',flush=True);time.sleep(30)
def sim(J,n,seed0):
    """J=[(隊,兵法名,首放,敵陣,關)] → 勝率%"""
    R=[0]*len(J);per=max(1,3000//n)
    for a in range(0,len(J),per):
        ready();P=J[a:a+per];tag='frt_'+str(time.time_ns());o=Path('outputs/ev29/run')/tag;o.mkdir(parents=True)
        shutil.copytree('outputs/phone-native/db-r3/config',o/'config');shutil.copy('outputs/phone-native/db-r3/boot.txt',o)
        (o/'cases.tsv').write_text('\n'.join(line(j*n+q,j,T,SID[s],g,gid,fl,seed0+q) for j,(T,s,g,gid,fl) in enumerate(P) for q in range(n))+'\n',encoding='utf8',newline='\n')
        sp.run(ev.ADB+['push',str(o),ev.DEST+tag],check=True,stdout=sp.DEVNULL,stderr=sp.DEVNULL)
        r=sp.run(ev.ADB+['shell',f'cd {ev.DEST} && nice -n 19 ./sgrun libMyGame.so {tag} -j 4'],capture_output=True,text=True,timeout=900).stdout
        sp.run(ev.ADB+['shell','rm','-r',ev.DEST+tag],check=True);shutil.rmtree(o)
        z=[json.loads(l) for l in r.splitlines() if l.startswith('{')];assert len(z)==n*len(P),(len(z),r[-200:])
        for q in z: assert 'error' not in q,q;R[a+q['index']//n]+=q['down_win']
    return [100*x/n for x in R]
cost=lambda T:sum(c[1] for c in T)
okk=lambda T:all(T) and len({c[0]['id'] for c in T})==len(T)<=8 and cost(T)<=166
