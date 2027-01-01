"""zc4.py：晚場現用隊傷害來源。電腦追蹤 N 場，看每回合王掉血時王越是否出手"""
exec(open('E:/sanguo-you-ruhe/outputs/bw28/trc.py',encoding='utf8').read().split("t=ARG[0];_x=0")[0].split("t=ARG[0];w=json")[0])
from multiprocessing import Pool
_ww=json.load(open(OUTD+'sw-fin14.json',encoding='utf8'))[0];a=[x[0] for x in _ww['team']];cards[224]['card'].update(level=70,hp=0.,attack=0.)
WY=next(k(i)['id'] for i in a if '王越' in full(i));B=598
def one(z):
    lv5,sd=z;b=a
    if lv5:
        import copy
        c=copy.copy(k(197));c.update(stars=5,hp=0.,attack=0.);cards[93000005]=dict(cards[197],card=c);b=[93000005 if i==197 else i for i in a]
    sn,_=trace('1014',b,sd,_ww['sid'],_ww['gate']);by={}
    for x in sn: by.setdefault(x['turn_internal'],[]).append(x)
    pv=None;tot=wy=0;hits=[];mx=0
    atk=0
    for q,X in sorted(by.items()):
        f=lambda x,s:x['players'][s]['field']
        h=[c['hp'] for c in f(X[-1],'up') if c['card_id']==B]
        if not h: continue
        on=any(c['card_id']==WY for x in X for c in f(x,'down'));mx=max(mx,sum(c['card_id']==B for c in f(X[-1],'down')))
        if pv is not None and pv>h[0]:
            d=pv-h[0];tot+=d
            big=atk and d>=1.9*atk
            if big: wy+=d;hits.append((q/2,round(d/1e4),round(atk/1e4,1),on))
        pv=h[0];atk=next(c['attack'] for c in f(X[-1],'up') if c['card_id']==B)
    return lv5,sd,tot,wy,mx,hits
if __name__=='__main__':
    R=Pool(3).map(one,[(z,650000000+i) for z in (0,1) for i in range(int(ARG[0]))])
    for z in (0,1):
        S_=[r for r in R if r[0]==z]
        print('左慈5★' if z else '左慈1★','場',len(S_),'平均總傷萬',round(statistics.mean(r[2] for r in S_)/1e4),'大掉血占總傷',round(sum(r[3] for r in S_)/sum(r[2] for r in S_)*100),'%｜中位每場次數',statistics.median(len(r[5]) for r in S_))
        for g in (1,2,3,4):
            G=[r for r in S_ if r[4]==g]
            if G: print('  我方魔孫堅最多',g,'隻',len(G),'場 平均',round(statistics.mean(r[2] for r in G)/1e4),'萬 大掉血占',round(sum(r[3] for r in G)/sum(r[2] for r in G)*100),'%')
    for r in R[:2]: print(r[1],r[5])
