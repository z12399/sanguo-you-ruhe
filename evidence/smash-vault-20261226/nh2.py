"""南華複驗：1～5★，新種子；另加群雄核心隊（爭鋒那支）1★ 對 5★。argv: A|B"""
import nh_common as H
from nh_common import *
J=[];L=[]
def add(g,n,q,s,w,fs):
    assert cost(q)<=166,(g,n)
    for f in fs: J.append((q,s,w,int(g),f));L.append((g,n,f))
if sys.argv[1]=='A':
    for g,out,pos,ins in(('202','曹仁',8,'假死5'),('301','曹仁',6,'冥陣'),('302','甄姬',6,'假死5'),('111','文鴦',7,'城主')):
        t,s,w,_=TT[g];r=[k for k in t if M.CARDS[k]['tw']!=out];mk=lambda st,i:r[:pos-1]+[nh(st,i)]+r[pos-1:]
        add(g,'現用（不帶南華）',t,s,w,(120,150))
        if g=='111': add(g,'現用，董襲與文鴦對調',t[:5]+[t[6],t[5]],s,w,(120,150))
        for st in range(1,5): add(g,f'{st}★豪氣',mk(st,'豪氣'),s,w,(120,150))
        add(g,'4★'+ins,mk(4,ins),s,w,(120,150));add(g,'5★'+ins,mk(5,ins),s,w,(120,150));add(g,'5★推拿5',mk(5,'推拿5'),s,w,(120,150))
    n=300
else:
    fd=lambda nm,ins:next(k for k,x in M.CARDS.items() if x['tw']==nm and x['ins_tw']==ins and x['card']['level']>=60 and '#' not in k and k[:2]!='NH')
    base=[fd('童淵','貪狼!'),fd('呂布','幻化!'),fd('龐德','幻化!'),fd('貂蟬','神速'),'N',fd('沙摩柯','冥陣'),fd('華佗','冥陣')]
    for g in('111','202','204','207','301','302','303','306'):
        for st,i in((1,'豪氣'),(5,'假死5'),(5,'冥陣')): add(g,f'{st}★{i}',[nh(st,i) if z=='N' else z for z in base],11,3,(120,150))
        t,s,w,_=TT[g];add(g,'現用',t,s,w,(120,150))
    n=120
bat();print(len(J),flush=True);R=M.batch(J,n,1_150_000_000 if n==300 else 1_151_000_000)
for i in range(0,len(J),2): print(*L[i][:2],[round(r[0]/n*100) for r in R[i:i+2]])
json.dump([(l,r[0]/n*100,j[:3]) for l,r,j in zip(L,R,J)],open(f'outputs/phone-native/diag79/nh2{sys.argv[1]}.json','w'));bat()
