"""換銘文嚴格複驗：該卡舊銘文不能再用（只能選換過的隊，或本來就不含該卡的隊）。strict.py i/n"""
import sys
import os;a,b_=map(int,os.environ.get('SPLIT','0/1').split('/'))
import conf as C_
from conf import *
L=[('左慈','幻化','窮奇#'),('左慈','幻化','刻死#'),('呂布','幻化','饕餮#'),('呂布','幻化','刻死#'),('甄姬','悟法','刻死#'),('沙摩柯','冥陣','窮奇#'),('沙摩柯','冥陣','饕餮#'),('鞠義','衛道','合道#')]
if os.environ.get('MODE')=='up': L=[('沙摩柯','冥陣','=沙摩柯→3★'),('沙摩柯','冥陣','=沙摩柯→5★'),('沙摩柯','冥陣','=沙摩柯→2★'),('呂布','幻化','=呂布→5★'),('童淵','貪狼','=童淵 精銳'),('童淵','貪狼','=童淵 滅吳')]
D=json.load(open('outputs/phone-native/inv/up.json',encoding='utf-8'))
def sp(names,old):
    s={}
    for n in names:
        for d in D[n]:
            if old and old in d[0]: continue
            k=(tuple(d[0]),d[1],d[2],d[5],d[6]);s.setdefault(str(d[3]),{}).setdefault(k,{})[d[4]]=d[-1]
    return {g:max(v,key=lambda k:sum(v[k].values())) for g,v in s.items()}
if __name__=='__main__':
    C=json.load(open(PC,encoding='utf-8'));B0=curve(picks([]),C);sb=score(B0)
    for n,i,z in L[a::b_]:
        N=[z[1:]] if z[0]=='=' else [m for m in D if m.lstrip('六種:').startswith(n) and m.endswith('改'+z)];old=find(n,i);p=sp(['基準',*N],old)
        miss=[g for g in B0 if g not in p]
        for g in miss: p[g]=min(((tuple(d[0]),d[1],d[2],d[5],d[6]) for d in D['基準'] if str(d[3])==g),key=str)
        q=curve(p,C);s=score(q);av=lambda x,f:sum(v[f] for v in x.values())/26
        e=sorted(((sum(q[g][f]-B0[g][f] for f in (150,170,190))/3,g) for g in q),reverse=True)
        print(f'{n}→{z} {N}｜',[round(av(q,f)-av(B0,f),1) for f in FF],f'（{s[0]-sb[0]:+.1f}）｜',' '.join(f'{g}{x:+.0f}' for x,g in e[:5]),'…',' '.join(f'{g}{x:+.0f}' for x,g in e[-6:]),f'｜無可用隊 {miss}',flush=True)
