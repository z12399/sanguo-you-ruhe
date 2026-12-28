"""邪神培養路線：任意組「卡/星/等級/銘文/符文」，手機原生執行。
卡的寫法：'甄姬 悟法!' ｜ '宋朝 補刀 @80 +銳兵' ｜ '呂綺玲 天罡 @80 *5'；@等級、+符文、*星級。"""
import sys,os,json,re,random,hashlib,shutil,subprocess as sp,statistics as st,time
from pathlib import Path
os.chdir('E:/sanguo-you-ruhe');sys.stdout.reconfigure(encoding='utf-8');sys.path.insert(0,'outputs/ev28')
from dump import *
O=Path('outputs/ev28/run');O.mkdir(exist_ok=True)
os.environ['MSYS_NO_PATHCONV']='1';_a=os.environ['LOCALAPPDATA'].replace('\\','/')+'/Android/Sdk/platform-tools/adb.exe'
ADB=[_a,'-s',next(l.split()[0] for l in sp.run([_a,'devices'],capture_output=True,text=True).stdout.splitlines()[1:] if l.endswith('device') and not l.startswith('emulator'))];DEST='/data/local/tmp/sg/'
TPL={'六':'outputs/phone-native/db-r3','日':'outputs/cx18/g21template'}
SID={'雷暴':1,'援兵':2,'石膚':3,'破魔':4,'鼓舞':5,'骨刺':6,'爆破':7,'復生':8,'毀滅':9,'術鏡':10,'淨化':11}
t2s=opencc.OpenCC('t2s').convert;nz=lambda s:t2s(s).replace('粽','糉').strip()
NAME={};[NAME.setdefault(nz(CBE[i].get('Name') or CBE[i].get('name')),i) for i in sorted(CBE) if i in guide]
IR={int(e.get('id')):int(e.get('rare')) for e in rd('Inscription.xml').iter('Inscription') if e.get('id')}
RR={int(e.get('id')):int(e.get('rare')) for e in rd('Rune.xml').iter('Rune')}
INS={nz(SKE[v].get('Name')):v for v in IR if v in SKE};RUN={nz(SKE[v].get('Name')):v for v in RR}
GR=[{int(s.get('id')) for s in g} for g in rd('Inscription.xml').find('ConflictSkills')]
PRO=lambda s:int(SKE[s].get('Prototype'))
par=lambda s:[int(p.get('Value')) for p in SKE[s] if p.tag.startswith('param')]
def fits(i,s,ins,run):
    have={PRO(x) for x in skills(i,s) if x in SKE};b=CBE[i]
    for v in (ins,run):
        if not v: continue
        p=PRO(v);a=par(v)
        if p==500 and str(a[0])==(b.get('shili') or '0') or p==501 and str(a[0])==(b.get('Female') or '0') or p==505 and int(b.get('Pre'))+a[0]<1: return False
        if p in have or any(p in g and have&g for g in GR): return False
        have.add(p)
    return True
OWN={}
def mk(t,strict=True):
    q=t.split();n=NAME[nz(q[0])];ins=run=0;lv=70;s=int(CBE[n].get('maxstar') or 5)
    for x in q[1:]:
        if x[0]=='@': lv=int(x[1:])
        elif x[0]=='+': run=RUN[nz(x[1:])]
        elif x[0]=='*': s=int(x[1:])
        else: ins=INS[nz(x)]
    ev={60:4,70:5,80:6,90:7}[lv]
    if run: ev=max(ev,{1:6,2:7,3:7}[RR[run]])
    if strict and not fits(n,s,ins,run): return None
    c=dict(id=n,level=lv,exp=0,stars=s,bless=0,inscription=ins,rune=run,skin=0,evolve=ev,lucky=0,attack=0.,hp=0.,locked=1)
    cost=int(CBE[n].get('cost'))+(0,0,0,1,1,2,2,3,3,4)[IR.get(ins,0)] if ins else int(CBE[n].get('cost'))
    if run: cost+=(1 if RR[run]==3 else 0)-(par(run)[0] if PRO(run)==507 else 0)
    return c,cost
def bat():
    while 1:
        o=sp.run(ADB+['shell','dumpsys battery'],capture_output=True,text=True).stdout;v=int(re.search(r'level: (\d+)',o)[1]);t=int(re.search(r'temperature: (\d+)',o)[1])
        if v>=25 and t<430: return v
        print('電量',v,'溫度',t/10,'等',flush=True);time.sleep(120)
def tape(seed): r=random.Random(seed);return [r.randint(1,100) for _ in range(256)]
_T={}
def tpl(w):
    if w not in _T: l=open(TPL[w]+'/cases.tsv',encoding='utf8').readline().rstrip('\n').split('\t');_T[w]=(l[3:7],json.loads(l[-1]))
    return _T[w]
def run(w,V,n,seed,hp=500_000_000,j=3,keep=False,raw=False):
    """V: [(名稱, [卡字串], (兵法,起始回合))]；回傳 [(名稱, 隊, [傷害], [結束回合])]，統率超過或衝突的標 None"""
    pos,gate,chp,mt=tpl(w)[0];d=tpl(w)[1];up=d['playerinfoup'];J=[];out=[]
    for nme,T,(sn,g) in V:
        C=[mk(x) for x in T];bad=[x for x,c in zip(T,C) if c is None]
        if bad: out.append((nme,T,None,'衝突 '+'、'.join(bad)));continue
        co=sum(c[1] for c in C)
        if len({c[0]['id'] for c in C})<len(C): out.append((nme,T,None,'同名'));continue
        out.append([nme,T,len(J),co]);J.append(([c[0] for c in C],SID[sn],g))
    if J:
        bat();tag='ev'+str(time.time_ns());o=O/tag;o.mkdir();shutil.copytree(TPL[w]+'/config',o/'config');shutil.copy(TPL[w]+'/boot.txt',o)
        with (o/'cases.tsv').open('w',encoding='utf8',newline='\n') as f:
            for a,(C,s,g) in enumerate(J):
                p=d['playerinfodown'];p['card']=[dict(c,uid=h+1) for h,c in enumerate(C)];p['strategy'].update(id=s,level=60);p['strategystartturn']=g;F=[pos,hp,chp,mt]
                for side in('down','up'):
                    cs=d['playerinfo'+side]['card'];F.append(len(cs))
                    for c in cs: F.extend(c[b] for b in 'id level stars inscription rune skin'.split())
                for h in range(n):
                    d['randinfo']['vectorrandom']=tape(seed+h);b=json.dumps(d,ensure_ascii=False,separators=(',',':'));print(a*n+h,f'v{a}/{seed+h}','attributed/replay/'+hashlib.sha256(b.encode()).hexdigest()+'.json',*F,b,sep='\t',file=f)
        sp.run(ADB+['push',str(o),DEST+tag],check=True,stdout=sp.DEVNULL,stderr=sp.DEVNULL)
        r=sp.run(ADB+['shell',f'cd {DEST} && ./sgrun libMyGame.so {tag} -j {j}'],capture_output=True,text=True,timeout=1500).stdout
        sp.run(ADB+['shell','rm','-r',DEST+tag],check=True)
        R=sorted([json.loads(l) for l in r.splitlines() if l.startswith('{')],key=lambda x:x['index']);assert len(R)==n*len(J),(len(R),n*len(J),r[-300:])
        er=[x for x in R if 'error' in x];assert not er,er[0]
        if not keep: shutil.rmtree(o)
    Z=[]
    for x in out:
        if x[2] is None: Z.append((x[0],x[1],None,x[3]));continue
        z=R[x[2]*n:x[2]*n+n];Z.append((x[0],x[1],[hp-max(q['primary_hp_end'],0) for q in z],[q['ui_round'] for q in z],x[3])+((z,) if raw else ()))
    return Z
def show(Z,top=99,ref=None):
    for x in [x for x in Z if x[2] is None]: print('   ×',x[0],x[3])
    G=[x for x in Z if x[2] is not None]
    if ref is None: G.sort(key=lambda x:-st.mean(x[2]))
    for x in G[:top]:
        v=sorted(x[2]);n=len(v);print(f'  {st.mean(v)/1e4:9.0f} 萬 P10 {v[n//10]/1e4:7.0f} 擊殺 {sum(q>=499_999_999 for q in v)}/{n} 回合 {st.mean(x[3]):.0f} 統{x[4]}｜{x[0]}',flush=True)
