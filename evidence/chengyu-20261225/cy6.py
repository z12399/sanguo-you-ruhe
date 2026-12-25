"""宴戲曹操困難（魏國 8 張）：現用隊每格換程昱 1★70，每個位置。用法 cy6.py 輪次"""
import sys,os;sys.path.insert(0,'E:/sanguo-you-ruhe/outputs/claude-hh1224/story')
os.environ['MSYS_NO_PATHCONV']='1'
import shutil as _s
from pathlib import Path as _P
os.environ['PATH']=str(_P.home()/'AppData/Local/Android/Sdk/platform-tools')+os.pathsep+os.environ['PATH']
from lib import *
W=[('乐进',5,60),('曹冲',4,60),('于禁',4,70),('贾诩',5,60),('曹仁',5,60),('左慈',4,70),('文鸯',5,70),('甄姬',5,70)];INSW=['推拿5','红瞳!','体魄5','神速','冥阵','幻化!','七杀!','悟法!']
B=[]
for (n,s,l),i in zip(W,INSW):
    z=[x for x in cards if x and nm[cid(x)]==n and C(x)['card']['stars']==s and C(x)['card']['level']==l and SK.get(C(x)['card']['inscription'],'').replace(' ','')==i]
    assert z,(n,s,l,i,[desc(x) for x in cards if nm[cid(x)]==n]);B.append(z[0])
print(team(B),cost(B))
NM={v:k for k,v in SK.items() if k in rare}
def cy(i): return hyp('程昱'+i,B[6],cost=20+(0 if i=='无' else 2),id=166,stars=1,level=70,evolve=5,inscription=0 if i=='无' else NM[i])
if __name__=='__main__':
    V=[(B,11,4)]
    for i in ('无','神速'):
        k=cy(i)
        for a in range(8):
            r=B[:a]+B[a+1:]
            for p in range(8):
                q=r[:p]+[k]+r[p:]
                if valid('176_3',q): V.append((q,11,4))
    print(len(V));run('cy6','176_3',V,95_000_000,128);top('cy6',10)
