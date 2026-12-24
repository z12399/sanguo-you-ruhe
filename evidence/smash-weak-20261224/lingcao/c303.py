"""呂布303：前四回合能護牆／拖慢的牌，換進現用隊前三格。第150關同種子。"""
from zr1 import *
import itertools
T0,S0,W0,_=teams()['303'];idn=lambda k:M.CARDS[k]['card']['id'];roster=[k for k in list(M.CARDS) if k!='ZR']
import xml.etree.ElementTree as ET
BI={int(c.get('ID')):c for c in ET.parse(str(M.BASE/'config'/'CardBaseInfo.xml')).getroot()}
def hyp(i,ins,lv=70):
    a,h=G.panel(i,lv);c=BI[i];x=json.loads(json.dumps(M.CARDS['card226']));k=f'H{i}_{ins}';n=G.T(c.get('Name'));st=int(c.get('maxstar'))
    x['name']=x['tw']=n;x['ins_tw']=str(ins);x['cost']=int(c.get('cost'))+(2 if ins in(2201,2200,2241) else 0)
    x['card'].update(id=i,level=lv,stars=st,inscription=ins,attack=a,hp=h,uid=9000+i);M.CARDS[k]=x;return k
OWN=[2,3,4,15,22,28,39,42,45,49,52,54,55,60,61,71,73,80,128,130,151,154,124,8]
UN=[160,161,162,163,164,166,167,168,169,171,172,173,175,176,180,183,184,186,219,283,224,142]
def build():
    C=[]
    for i in OWN:
        ks=sorted((k for k in roster if idn(k)==i),key=lambda k:-(M.CARDS[k]['card']['stars']*100+M.CARDS[k]['card']['level']))[:1 if i!=22 else 1];C+=ks
    return C+[hyp(i,2201) for i in UN]
REM=[('card211',),('card298',),('card321',),('card206',),('card220',),('card298','card321'),('card211','card321')]
if __name__=='__main__':
    J=[(T0,S0,W0,303,150)];L=[('原','','')]
    for k in build():
        for r in REM:
            for p in (0,1,2):
                b=[z for z in T0 if z not in r];q=b[:p]+[k]+b[p:]
                if cost(q)<=166 and len(set(map(idn,q)))==len(q): J.append((q,S0,W0,303,150));L.append((k,'+'.join(M.CARDS[z]['tw'] for z in r),p+1))
    print(len(J),flush=True);R=M.batch(J,40,1_003_000_000);o={}
    print('原',R[0][0]*2.5)
    for l,j,r in zip(L[1:],J[1:],R[1:]): o.setdefault(l[0],[]).append((r[0]*2.5,l[1],l[2],j[0]))
    z=sorted(o.items(),key=lambda x:-max(a[0] for a in x[1]))
    for k,v in z:
        v.sort(key=lambda a:-a[0]);c=M.CARDS[k];print(c['tw'],'假設' if k[0]=='H' else f"{c['card']['stars']}★{c['card']['level']} {c['ins_tw']}",[(a,r,p) for a,r,p,_ in v[:4]],'平均',round(sum(a[0] for a in v)/len(v)))
    json.dump({k:v[:4] for k,v in o.items()},open('outputs/phone-native/diag79/c303.json','w'))
