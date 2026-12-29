"""拆原因：神速×2、準備回合、位置。同隊同種子。"""
import sys,json;sys.path.insert(0,'outputs/phone-native/inv')
import eng;from eng import *
ROOTD=Path('outputs/phone-native/inv/conf-pre')
def mk(pre):
    d=ROOTD/f'w{pre}'
    if d.exists(): return d
    shutil.copytree(M.BASE/'config',d);p=d/'CardBaseInfo.xml';b=p.read_bytes()
    m=list(re.finditer(rb'<Card ID="38" [^>]*?Pre="(\d+)"',b));assert len(m)==1 and m[0].group(1)==b'4'
    p.write_bytes(b[:m[0].start(1)]+str(pre).encode()+b[m[0].end(1):]);return d
if __name__=='__main__':
    Z=json.load(open('outputs/phone-native/inv/six6d.json',encoding='utf-8'))['基準'];GS=['202','300','302','308','309','314','315','317']
    D,W=find('董襲','神速'),find('文鴦','七殺');D0=var(D,ins=0) if 'ins' in var.__code__.co_varnames or True else D
    WS=var(W,ins=2201)
    def jobs(L): return [(([k if x==D else x for x in Z[g]['j'][0]] if k else [x for x in Z[g]['j'][0] if x!=D]),Z[g]['j'][1],Z[g]['j'][2],(str(g) if 'N' in sys.argv[1:] else int(g)),180) for g in GS for _,k in L]
    A=[('董襲神速',D),('董襲無銘文',D0),('文鴦七殺',W),('文鴦神速',WS),('空格',None)];O={}
    N=200;part=sys.argv[1]
    B=[('文鴦七殺_準備1',W),('文鴦神速_準備1',WS)]
    Q=A if part=='A' else B
    if part=='B': eng.CONF=mk(1)
    r=sim(jobs(Q),N,772000)
    for i,(g,n) in enumerate((g,n) for g in GS for n,_ in Q): O.setdefault(g,{})[n]=r[i]
    K=[a for a,_ in Q];print('敵陣',*K)
    for g in GS: print(g,*[O[g][k] for k in K])
    print('平均',*[round(sum(O[g][k] for g in GS)/len(GS),1) for k in K]);json.dump(O,open('outputs/phone-native/inv/why4'+part+'.json','w',encoding='utf-8'),ensure_ascii=False)
