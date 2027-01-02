"""1/2 持卡版的魔王模擬：在 tq.py 上換持卡快照，可指定兵法等級（SLV）與 12～16 號兵法。"""
import builtins as _bi
_oo=_bi.open
def open(f,*a,**kw):
    if 'roster-20261226' in str(f): f='E:/sanguo-you-ruhe/outputs/th31/ro/evidence/roster-20270102/cards.json'
    h=_oo(f,*a,**kw)
    if str(f).endswith(('lib31.py','tt.py','tq.py')) and not a:
        import io;s=h.read().replace("k(i)['level']==70: _sm","k(i)['level']>=70: _sm").replace("k(i)['stars']==1 and k(i)['level']==70);return hyp","k(i)['stars']==1 and k(i)['level']>=70);return hyp");h.close();return io.StringIO(s)
    return h
exec(open('E:/sanguo-you-ruhe/outputs/th31/tq.py',encoding='utf8').read().split("\ndef main_():")[0])
SIDN.update({'修葺':12,'禁言':13,'繳械':14,'封印':15,'暈眩':16});INV={v:n for n,v in SIDN.items()}
import hashlib as _hl,random as _rd,subprocess as _sp,shutil as _su,statistics as st
_TP={}
def _ad(c,to=60): return _sp.run(['adb','-s',PH,'shell',c],capture_output=True,text=True,timeout=to,stdin=_sp.DEVNULL)
def cool2():
    """電量、溫度、探地牢助手都允許才開跑（助手在算就等，連兩次空檔才上）"""
    free=0;w=0
    while 1:
        o=_ad('dumpsys battery | grep level; dumpsys thermalservice | grep -m1 "Thermal Status"; echo busy: $(ps -A -o NAME | grep -cE "^(sgbatch|sgrun|dungeon|gi_sgrun)")').stdout
        v=int(re.search(r'level: (\d+)',o)[1]);T=int(re.search(r'Thermal Status: (\d+)',o)[1]);B=int(re.search(r'busy: (\d+)',o)[1])
        free=free+1 if v>=40 and T<=2 and B==0 else 0
        if free>=2: return v,T
        w+=1
        if w%20==0: print('等手機空檔：電量',v,'溫度',T,'別人的程式',B,flush=True)
        time.sleep(1.5)
def mrun(t,V,n,start,j=3,cap=3000):
    """V=[(隊,兵法號,首放,兵法等級)]；一批同送，回傳每組逐場對王傷害（同種子）"""
    if t not in _TP:
        l=_oo(SC[t][0]+'/cases.tsv',encoding='utf8').readline().rstrip('\n').split('\t');_TP[t]=(l[3:7],json.loads(l[-1]))
    (pos,ghp,hp,mt),d=_TP[t];ch=max(1,cap//n);out=[]
    tapes=[]
    for h in range(n): r=_rd.Random(start+h);tapes.append(json.dumps([r.randint(1,100) for _ in range(256)],separators=(',',':')))
    for c0 in range(0,len(V),ch):
        cool2();loc='hhbqf_'+str(time.time_ns());o=Path0(OUT31+'run/'+loc);o.mkdir(parents=True);P_=Path0(SC[t][0]);_su.copytree(P_/'config',o/'config');_su.copy(P_/'boot.txt',o);part=V[c0:c0+ch]
        with _oo(o/'cases.tsv','w',encoding='utf8',newline='\n') as f:
            for q,(a,s,g,lv) in enumerate(part):
                p=d['playerinfodown'];p['card']=[dict(k(i),uid=h+1) for h,i in enumerate(a)];p['strategy']['id']=s;p['strategy']['level']=lv if s else 0;p['strategystartturn']=g;F=[pos,ghp,hp,mt]
                for side in('down','up'):
                    cs=d['playerinfo'+side]['card'];F.append(len(cs))
                    for c in cs: F.extend(c[b] for b in 'id level stars inscription rune skin'.split())
                F='\t'.join(map(str,F));d['randinfo']['vectorrandom']='@@';B=json.dumps(d,ensure_ascii=False,separators=(',',':'));assert B.count('"@@"')==1
                for h,tp in enumerate(tapes):
                    b=B.replace('"@@"',tp);f.write(f"{q*n+h}\tv{q}/{start+h}\tattributed/replay/{_hl.sha256(b.encode()).hexdigest()}.json\t{F}\t{b}\n")
        adb=['adb','-s',PH];D='/data/local/tmp/sg/'
        try:
            _sp.run(adb+['push',str(o),D+loc],check=True,stdout=_sp.DEVNULL,stderr=_sp.DEVNULL,stdin=_sp.DEVNULL,timeout=90)
            r=_sp.run(adb+['shell',f'cd {D} && nice -n 19 ./sgrun libMyGame.so {loc} -j {j}'],capture_output=True,text=True,timeout=240,stdin=_sp.DEVNULL).stdout
        finally: _ad('rm -r '+D+loc);_su.rmtree(o)
        R=sorted([json.loads(l) for l in r.splitlines() if l.startswith('{')],key=lambda x:x['index']);assert len(R)==n*len(part) and all('error' not in x for x in R),(len(R),r[-300:])
        for q in range(len(part)): out.append([int(ghp)-max(x['primary_hp_end'],0) for x in R[q*n:q*n+n]])
    return out
def cmp_(v,b): d=[x-y for x,y in zip(v,b)];m=st.mean(b);return 100*st.mean(d)/m,196*st.pstdev(d)/len(d)**.5/m
