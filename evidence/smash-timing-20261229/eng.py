"""闖天關投資評估引擎：平行匯出＋手機執行。job=(隊tuple, 兵法, 首放, 敵陣, 關, 我方城牆, 兵法等級)。"""
import sys,json,os,shutil,subprocess,random,re,time,hashlib
sys.path[:0]=['tools/phone-native','src','outputs/phone-native/diag79']
sys.argv=[sys.argv[0]]+sys.argv[1:]
from pathlib import Path
from multiprocessing import Pool
import smash_matchup as M
G,X=M.G,M.X
CARDS={x['instance']:x for x in json.load(open('evidence/roster-20261226/cards.json',encoding='utf-8'))['cards']}
for x in CARDS.values(): x['card']['skin']=0
def setlv(x,lv):
    a,h=G.panel(x['card']['id'],lv);x['card'].update(level=lv,attack=a,hp=h)
for x in CARDS.values():
    if x['tw']=='沙摩柯' and x['ins_tw']=='冥陣': setlv(x,77)
VAR={}
def var(k,**m):
    """改等級/星/銘文/符文/統率差 的假設卡；鍵可跨程序重建。"""
    if not m: return k
    return k+'|'+json.dumps(m,sort_keys=True)
def new(cid,ins,lv=70,st=1): return f'N{cid}|'+json.dumps({'ins':ins,'lv':lv,'st':st},sort_keys=True)
IC=lambda i:G.INS_COST[G.INS_RARE[i]-1] if i and G.INS_RARE.get(i,0)>0 else 0
_c={}
def get(k):
    if k in _c: return _c[k]
    if '|' not in k: x=CARDS[k]
    else:
        b,m=k.split('|',1);m=json.loads(m)
        if b[0]=='N':
            i=int(b[1:]);c=G.CARD[i];x=json.loads(json.dumps(CARDS['card226']));x['tw']=G.NAME[i];x['ins_tw']=''
            r=G.INS_RARE.get(m['ins'],0) if m['ins'] else 0
            x['cost']=int(c.get('cost'))+IC(m['ins'])
            x['card'].update(id=i,stars=m['st'],inscription=m['ins'],rune=0,uid=9000+i);setlv(x,m['lv'])
        else:
            x=json.loads(json.dumps(CARDS[b]))
            if 'lv' in m: setlv(x,m['lv'])
            if 'st' in m: x['card']['stars']=m['st']
            if 'rune' in m: x['card']['rune']=m['rune']
            if 'ins' in m:
                x['cost']+=IC(m['ins'])-IC(x['card']['inscription'])
                x['card']['inscription']=m['ins'];x['ins_tw']=G.INS_NAME.get(m['ins'],'無銘文')
            x['cost']+=m.get('dc',0)
    _c[k]=x;return x
cost=lambda t:sum(get(k)['cost'] for k in t)
cid=lambda k:get(k)['card']['id']
def lab(k):
    x=get(k);c=x['card'];return f"{x['tw']} {c['stars']}★{c['level']}（{x['ins_tw'] or c['inscription']}{'＋符'+str(c['rune']) if c['rune'] else ''}）"
def ok(t,cap=166): return len(set(map(cid,t)))==len(t)<=8 and cost(t)<=cap
_n={}
def _rows(a):
    j,job,n,seed0,start=a
    t,sid,gate,gid,fl,wall,lvl=job;noimm=isinstance(gid,str);gid=int(gid);cs=[dict(get(k)['card']) for k in t];node=_n.get(gid) or _n.setdefault(gid,X.smash_level(gid));o=[]
    for q in range(n):
        s=seed0+q;up,_=X.enemy_cards(node,random.Random(s*1000003+7),{},fl+39,None)
        if noimm:
            for c in up:
                if int(c.get('inscription') or 0) in (2200,2207): c['inscription']=0
        info={'name':'smash','playerid':0,'level':70,'icon':int(node.get('icon')),'hp':3000*(fl-22),'strategystartturn':int(node.get('AI')),'serverid':0,'card':up,
              'strategy':{'uid':0,'id':int(node.get('StrategyID')),'level':int(node.get('StrategyLevel')),'exp':0,'locked':0}}
        st={'info':info,'pos':-1,'hp':0,'base':0,'max_turns':80};b=G.payload(st,cs,sid,gate,s,lvl=lvl,wall=wall)
        o.append(G.case_line(start+q,str(j),st,b,b['playerinfodown']['card'],up))
    return '\n'.join(o)+'\n'
POOL=None;CONF=None
def bat():
    o=subprocess.run(['adb','-s','PHONE_SERIAL','shell','dumpsys','battery'],capture_output=True,text=True).stdout
    return int(re.search(r'level: (\d+)',o).group(1)),int(re.search(r'temperature: (\d+)',o).group(1))
def hot():
    """機身溫度狀態（4 以上＝嚴重）與可用記憶體 MB；讀不到就當作不能跑。"""
    try:
        o=subprocess.run(['adb','-s','PHONE_SERIAL','shell','dumpsys thermalservice | grep "Thermal Status"; grep MemAvailable /proc/meminfo'],capture_output=True,text=True,timeout=30).stdout
        return int(re.search(r'Status: (\d)',o)[1]),int(re.search(r'MemAvailable:\s+(\d+)',o)[1])//1024
    except Exception: return 9,0
def helper():
    import socket
    with socket.socket() as c: c.settimeout(.5);return c.connect_ex(('127.0.0.1',8777))==0
def leave():
    print('探地牢助手開了，讓出手機',flush=True)
    subprocess.run([ADB,'-s','PHONE_SERIAL','shell',f'for p in $(pidof sgrun); do grep -q {DN} /proc/$p/cmdline 2>/dev/null && kill $p; done; sleep 1; rm -rf /data/local/tmp/sg/{DN}-*'],timeout=60);os._exit(3)
def watch():
    import threading
    def f():
        while 1:
            if helper(): leave()
            time.sleep(2)
    threading.Thread(target=f,daemon=True).start()
def busy():
    '''別的對話的模擬在跑就等'''
    return bool(subprocess.run(['adb','-s','PHONE_SERIAL','shell','pidof sgrun sgbatch'],capture_output=True,text=True,timeout=30).stdout.strip())
LAST=[0]
def idle():
    '''在手機上每 0.2 秒看一次，別的對話沒在跑才往下走（承諾：不插隊）'''
    time.sleep(max(0,6-(time.time()-LAST[0])))  # 自己兩批之間至少空 6 秒
    subprocess.run([ADB,'-s','PHONE_SERIAL','shell','n=0; while [ $n -lt 12 ]; do if pidof sgrun sgbatch >/dev/null; then n=0; else n=$((n+1)); fi; sleep 0.2; done'],check=True,timeout=7200)  # 連續約 2.5 秒沒人用才開跑，讓競技場先拿到空檔
def guard():
    n=0
    while 1:
        if helper(): leave()
        v,t=bat();h,m=hot()
        if v>=(40 if n==0 else 42) and t<=(420 if n==0 else 395) and h<=3 and m>=500: return
        if n==0: print('暫停：電量',v,'溫度',t,'機身狀態',h,'可用記憶體',m,flush=True)
        n+=1;time.sleep(60)
ADB=shutil.which('adb') or 'adb'
KP=int(os.environ.get('KP','1'));DN=os.environ.get('DN','inv-run')
def _adb(*a,out=None):
    subprocess.run([ADB,'-s','PHONE_SERIAL',*a],check=True,stdout=out or subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=600)
def _shard(x):
    d,k=x
    with open(d/'phone-results.jsonl','wb') as f: _adb('shell',f'cd /data/local/tmp/sg && nice -n 15 ./sgrun libMyGame.so {d.name} -j 4',out=f)
    _adb('shell',f'rm -rf /data/local/tmp/sg/{d.name}')
def _boot(d):
    '''假設設定檔（CONF）只在自己的暫存副本用，校驗碼跟著換；正式設定檔不動'''
    b=(M.BASE/'boot.txt').read_bytes()
    if CONF:
        for f in CONF.iterdir():
            x,y=(M.BASE/'config'/f.name).read_bytes(),f.read_bytes()
            if x!=y:
                h=hashlib.sha256(x).hexdigest().encode();assert b.count(h)==1;b=b.replace(h,hashlib.sha256(y).hexdigest().encode()).replace(b' %d '%len(x),b' %d '%len(y)) if len(x)!=len(y) else b.replace(h,hashlib.sha256(y).hexdigest().encode())
    (d/'boot.txt').write_bytes(b)
def _run(J,n,seed0):
    """分成 KP 個父程序（單一父程序逐場 fork 是瓶頸），總子程序數仍是 6。"""
    from concurrent.futures import ThreadPoolExecutor
    rows=POOL.map(_rows,[(i,j,n,seed0,i*n) for i,j in enumerate(J)],chunksize=4);D=[]
    for k in range(KP):
        d=Path(f'outputs/phone-native/inv/{DN}-{k}')
        if d.exists(): shutil.rmtree(d)
        d.mkdir(parents=True);shutil.copytree(CONF or M.BASE/'config',d/'config');_boot(d)
        (d/'cases.tsv').write_text(''.join(rows[k::KP]),encoding='utf-8',newline='\n');D.append((d,KP))
    for d,_ in D: _adb('shell',f'rm -rf /data/local/tmp/sg/{d.name}');_adb('push',str(d),'/data/local/tmp/sg/')
    idle()
    with ThreadPoolExecutor(KP) as ex: list(ex.map(_shard,D))
    LAST[0]=time.time()
    w=[0]*len(J);c=[0]*len(J)
    for d,_ in D:
        for l in open(d/'phone-results.jsonl',encoding='utf-8'):
            if l[0]!='{': continue
            o=json.loads(l);assert 'error' not in o,o
            j=o['index']//n;w[j]+=o['down_win'];c[j]+=1
    assert all(x==n for x in c),'場數不齊'
    return [100*x/n for x in w]
def sim(J,n,seed0,cap=166):
    """J 可省略城牆、兵法等級。同批同種子。"""
    global POOL
    if POOL is None: POOL=Pool(8);watch()
    J=[(tuple(j[0]),)+tuple(j[1:5])+((j[5],j[6]) if len(j)>5 else (45000,60)) for j in J]
    for j in J: assert ok(j[0],cap),[lab(k) for k in j[0]]
    R=[];step=max(1,int(os.environ.get("CH","12000"))//n)
    for a in range(0,len(J),step):
        guard()
        for z in range(4):
            try: R+=_run(J[a:a+step],n,seed0);break
            except (subprocess.CalledProcessError,AssertionError) as e:
                if z==3: raise
                print('重試',str(e)[:80],flush=True);time.sleep(8)
    return R
def find(name,ins,star=None):
    z=ins.strip('!');k=[k for k,x in CARDS.items() if x['tw']==name and x['ins_tw'].strip('!')==z and (star is None or x['card']['stars']==star)]
    assert k,(name,ins);return max(k,key=lambda k:(CARDS[k]['card']['stars'],CARDS[k]['card']['level']))
