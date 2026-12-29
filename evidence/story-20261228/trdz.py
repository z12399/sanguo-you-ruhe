"""魔董卓逐半回合追蹤（電腦端）：python trdz.py '[[卡],兵法,起始]' 種子 事件起-迄 到第幾回合"""
import sys, io
from tr import *
import tr
_r=lambda k:json.loads(json.dumps(RAW['198_1'] if k=='198_1' else raw(k)))
def stage(level=130):
    r=json.loads(json.dumps(raw(K))); u=r['playerinfoup']; t=u['card'][0]
    u['card']=[dict(t,id=500,level=200,stars=5,inscription=0,rune=0,skin=0)]
    u['level']=level; u['strategy']['id']=1; u['strategy']['level']=60
    k=[k for k,v in u.items() if v==999999]; u[k[0]]=9999999; return r
S1=stage()
_id=lambda w:next(i for i in rare if SK.get(i)==w)
for k,kw in {'爆':dict(inscription=_id('爆破5')),'補':dict(inscription=_id('补刀'))}.items(): hyp(k,188,**kw)
hyp('爆80',188,inscription=_id('爆破5')); H['爆80']['card'].update(level=80,evolve=6); H['爆80']['card']['attack'],H['爆80']['card']['hp']=panel(70,80)
def lv_(k,i,l): c=H[k]['card']; c['level']=l; c['attack'],c['hp']=panel(i,l); c['evolve']=max(c['evolve'],6 if l>70 else 5 if l>60 else 4)
hyp('豪80',188); lv_('豪80',70,80)
hyp('喬幻',94,inscription=2241); hyp('喬幻60',254,inscription=2241)
for k in ('喬幻','喬幻60'): H[k]['card']['evolve']=max(5,H[k]['card']['evolve'])
hyp('補80',188,inscription=_id('补刀')); lv_('補80',70,80)
hyp('昭無',176,inscription=0)
hyp('昭開',176,inscription=2254)
hyp('越2',189,stars=2); hyp('南67',210); lv_('南67',75,67)
def edit(r): r['playerinfoup']=json.loads(json.dumps(S1['playerinfoup'])); r['playerinfoup']['strategystartturn']=EG
if __name__=='__main__':
    a,s,g=json.loads(A[0]); ev=tuple(int(x) for x in A[2].split('-')) if len(A)>2 else None
    b=engine(); print('=====',A[1],team(a)); trace(b,body(a,s,g,int(A[1]),edit=edit),ev,int(A[3]) if len(A)>3 else 40)
