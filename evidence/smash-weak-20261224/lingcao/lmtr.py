"""上場時間：第 3～7 回合結束時我方場上。argv 種子起 數"""
from tr303 import *
import c303 as C
C.M=M
def tl(q,s0,n,sid=5,w=5):
    cards=[M.card(k)[0] for k in q];o={}
    for s in range(s0,s0+n):
        S=play(cards,sid,w,s);last={}
        for a in S: last[(a['turn_internal'],)]=a
        for (t,),a in last.items():
            if t%2==0 and t<=14: o.setdefault(t//2,[]).append((len(a['players']['down']['field']),a['players']['down']['wall_hp'],' '.join(T.name(c['card_id']) for c in a['players']['down']['field'])))
    for r in range(2,8):
        v=o.get(r,[])
        if v: print(' R',r,'平均在場',round(sum(x[0] for x in v)/len(v),1),'平均牆',round(sum(x[1] for x in v)/len(v)),'例',v[0][2])
if __name__=='__main__':
    lk=C.hyp(42,2201)
    for n,q in (('現用',teams()['303'][0]),('呂蒙體魄',['card101','card187','card119','card229','card213','card220','card211','card206']),('呂蒙神速',[lk,'card187','card119','card229','card213','card220','card211','card206']),('陳武先',['card187','card101','card119','card229','card213','card220','card211','card206'])):
        print(n);tl(q,1_011_000_000,8)
