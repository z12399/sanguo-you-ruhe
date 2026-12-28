"""金券到卡片的有限期換算，只有機率加總，沒有抽樣或遊戲呼叫。"""
from pathlib import Path
from collections import defaultdict
from functools import lru_cache
from math import comb
from xml.etree import ElementTree as ET
import json
import numpy as np
from scipy.stats import binom

HERE = Path(__file__).resolve().parent
E = HERE.parent
CFG = E / "client-resources/runtime-cache-google-20261031/assets/config"
NEW = E / "client-resources/runtime-cache-google-20261201/assets/config"
PACKS = json.loads((E / "live-cardshop-offers-20261101.json").read_text(encoding="utf-8-sig"))["offers"]
OWN = json.loads((E / "roster-20261226/cards.json").read_text(encoding="utf-8-sig"))["cards"]
STAR = defaultdict(int)
for c in OWN:
    i = c["card"]["id"]
    STAR[i] = max(STAR[i], c["card"]["stars"])
RARITY = {int(c.get("ID")):int(c.get("Rare")) for c in ET.parse(CFG / "CardBaseInfo.xml").iter("Card")}
PRICE = {}
for kind, price in [(16,49),(15,99),(18,299)]:
    for c in ET.parse(CFG / "ChestBox.xml").find(f'.//ChestBoxs[@type="{kind}"]'):
        PRICE[int(c.get("id"))] = price
assert PRICE[186] == 299 and PRICE[170] == 99 and len(PRICE) == 44
# 12/25 散魂頁與 12/26、27 補記。未列入表的缺口用 0 魂情境，法正材料已足。
SOUL = {25:21,75:28,80:31,155:10,156:6,157:19,163:2,166:25,168:4,171:1,173:1,179:1,77:5}
WANTED = [i for i in PRICE if STAR[i]<5 and SOUL.get(i,0)<30]
MILE = {280000:"紅瞳!",300000:"藍瞳!",320000:"王越×20",340000:"幻化!",360000:"左慈×20",
        380000:"麒麟!",400000:"于吉×20",420000:"鬥魂!",440000:"宋朝×20",460000:"七殺!",
        480000:"王平×20",500000:"貪狼!",520000:"法正×20",540000:"深淵!",560000:"董白×20",
        580000:"衛道!",600000:"諸葛恪×20",620000:"魅影!",640000:"辛憲英×20",660000:"魏緣!",
        680000:"龐德×20",700000:"蜀緣!"}
boxes = ET.parse(NEW / "RandomBox.xml").find('.//RandomBoxs[@type="300"]')
assert [(int(b.get("rate")), b[0].tag, b[0].get("id"), int(b[0].get("value"))) for b in boxes] == [
    (6,"FestivalMoney","0",2), (2,"FestivalMoney","0",4), (1,"FestivalMoney","0",8),
    (10,"FestivalMoney","1",20), (10,"Money",None,1000)]


def money(g,n):
    """元寶千數的機率。金券足夠時用二項分布，券少時保留金券餘額和元寶的聯合分布。"""
    if g >= n:
        return binom.pmf(np.arange(n+1), n, 10/29)
    state = {(g,0):1.}
    for _ in range(n):
        nxt = defaultdict(float)
        for (a,y),p in state.items():
            if not a:
                nxt[a,y] += p
                continue
            for r,j,w in [(2,0,6),(4,0,2),(8,0,1),(0,0,10),(0,1,10)]:
                nxt[a-1+r,y+j] += p*w/29
        state = nxt
    out = np.zeros(n+1)
    for (a,y),p in state.items():
        out[y] += p
    assert abs(out.sum()-1)<1e-9
    return out


def horizon(g, horizons, lifetime=False):
    """用金券餘額算提早停下的機率。0 為吸收狀態，右尾截斷的總誤差另行檢查。"""
    width = 3000
    p = np.zeros(width)
    p[g] = 1
    quantiles = {}
    records = {}
    opened = 0.
    # 除了回券投完的長期分布，也留各期末尚能自選 299 的機率。
    for t in range(1,40001 if lifetime else max(horizons)+1):
        need = 1-p[0]
        opened += need
        q = np.zeros_like(p)
        q[0] = p[0]
        for d,w in [(-1,20),(1,6),(3,2),(7,1)]:
            count = min(width-1,width-1-d)
            q[1+d:1+d+count] += p[1:1+count]*(w/29)
        p=q
        if t in horizons:
            records[t] = dict(open=opened,yuan=opened*10000/29,silver=opened*200/29,
                              gold=g-opened/29,copper=opened*20,complete=need,
                              keep299=min(1.,p[299:].sum()),keep99=min(1.,p[99:].sum()),
                              keep60=min(1.,p[60:].sum()))
        for k in (.1,.5,.9):
            if p[0]>=k and k not in quantiles:
                quantiles[k]=t
        if t>=max(horizons) and len(quantiles)==3:
            break
    assert abs(1-p.sum())<1e-8
    return dict(periods=records,exhaust_boxes=quantiles)


def first_hit(k):
    """剩餘格等權，不放回。j 是首次命中所需的內圈轉數。"""
    v={j:comb(12-j,k-1)/comb(12,k) for j in range(1,14-k)}
    assert abs(sum(v.values())-1)<1e-12
    return v


def costs(k):
    return [(45+6*j,p) for j,p in first_hit(k).items()]


def vault(budget,k):
    # budget 以百元寶計。可以跨週保留進度，當期未完成的盤不算已帶走獎品。
    out=np.zeros(budget+1)
    for fee,w in costs(k):
        out[fee:fee+1] += w
    cumulative=out.copy()
    while out.any():
        v=np.zeros_like(out)
        for fee,w in costs(k):
            v[fee:]+=out[:-fee]*w
        out=v
        cumulative+=v
    return np.cumsum(cumulative)


# 依八盤原序，1 南華，2 程昱，3 兩者都有。只收尚缺者，每種至多一次。
PLATES=(3,1,0,2,2,1,1,0)


@lru_cache(None)
def targeted(n,need=3):
    """每盤等機率取八盤之一的條件模型，無目標才選一件六階。"""
    # 回傳取得南華、取得程昱、六階件數、湊齊兩人機率、達標後尚餘預算（百元寶）。
    if not need:
        return np.array([0,0,0,1,n],float)
    if n<51:
        return np.zeros(5)
    total=np.zeros(5)
    for board in PLATES:
        match=board & need
        prizes=[k for k in [1,2] if match&k] or [0]
        for fee,w in costs(len(prizes) if match else 3):
            if n<fee:
                continue
            for prize in prizes:
                dx=np.array([prize==1,prize==2,prize==0,0,0],float)
                total+=(targeted(n-fee,need^prize)+dx)*(w/len(prizes)/len(PLATES))
    return total


def via_vault(p):
    b=np.arange(len(p))*10
    t=np.stack([targeted(int(x)) for x in b])
    a,c,s,both,bal = p @ t
    out=dict(nanhua=a,chengyu=c,either=a+c-both,both=both,star_total=a+c,
             next_ticket_reference=49*(a+c),six_fallback=s,saved_after_both=100*bal,
             raw_souls=6*(a+c))
    for k in (1,2,3):
        out[f'repeat_k{k}']=p@vault(b[-1],k)[b]
        out[f'first_k{k}']=sum(p[b>=fee].sum()*w for fee,w in costs(k))
    return out

def pool(idx, part):
    vals={q["card_id"]:q["raw_value_f32"]/100 for q in PACKS[idx][part]}
    assert abs(sum(vals.values())-1)<1e-5
    return {k:v/sum(vals.values()) for k,v in vals.items()}


def opening(idx,p,protection="base",gift="split",progress=263200):
    # 元寶包以金額機率混合，普通金券十連直接給固定包數。
    a,b=pool(idx,"cards"),pool(idx,"card_souls")
    assert 186 not in a and 186 not in b
    cost=PACKS[idx]["base_price"]
    if idx==3:
        weights=np.array([1.])
        count=np.array([int(p)//cost])
    else:
        weights=p
        count=np.arange(len(p))*1000//cost
    bonus={1:10,2:5,3:5,5:0,6:0}[idx]
    n=weights@count
    srate=sum(v for k,v in a.items() if RARITY[k]==4)
    per_s=10*srate
    if protection=="twoS":
        assert idx==2
        per_s=8*srate+2
    if protection=="nine":
        assert idx in (3,5,6)
        per_s=9*srate
    if protection=="topup":
        assert idx==2
        per_s+=2*(1-srate)**10+10*srate*(1-srate)**9
    rec=dict(packs=n,spend=n*cost,total_S=n*per_s,bonus=n*bonus,
             left=(p if idx==3 else weights@(np.arange(len(p))*1000))-n*cost,
             cards={},upgrade=0.,new=0.,reference=0.,whole_reference=0.,
             soul_reference=0.,soul_equiv=0.,rare6=0.,milestones={})
    for i in WANTED:
        r=a.get(i,0)
        soul=b.get(i,0)
        if not r and not (soul and bonus):
            continue
        assert RARITY[i]==4
        miss=(1-r)**(9 if protection=="nine" else 10)
        if protection=="twoS":
            miss=(1-r)**8*(1-r/srate)**2
        if protection=="topup":
            miss=sum(binom.pmf(m,10,srate)*(1-r/srate)**max(2,m) for m in range(11))
        p_no_card=miss**count
        card=max(0.,1-weights@p_no_card)
        total_full=r*n*per_s/srate
        draws=count*bonus if gift=="split" else count*int(bonus>0)
        size=1 if gift=="split" or bonus==0 else bonus
        stock=SOUL.get(i,0)
        need=(30-stock+size-1)//size
        soul_hit=binom.sf(need-1,draws,soul)
        hit=max(0.,1-weights@(p_no_card*(1-soul_hit)))
        # 只把一種卡的下一份列為價值上限。既有散魂不重複算入新增份數。
        added_soul=n*bonus*soul
        raw_value=card*(30-stock)/30
        part=sum(weights@(p_no_card*binom.sf((x-1)//size,draws,soul)) for x in range(1,31-stock))
        v=PRICE[i]*(raw_value+part/30)
        rec["cards"][i]=dict(full=total_full,p_full=card,soul=added_soul,p_next=hit,current=stock,price=PRICE[i])
        rec["upgrade" if STAR[i] else "new"]+=hit
        rec["reference"]+=PRICE[i]*hit
        rec["whole_reference"]+=PRICE[i]*card
        rec["soul_reference"]+=v
        rec["soul_equiv"]+=total_full+added_soul/30
    if idx!=3:
        for m,award in MILE.items():
            if m<=progress:continue
            prob=weights@(progress+count*cost>=m)
            if prob>1e-9:
                rec["milestones"][award]=prob
                if award.endswith("!"): rec["rare6"]+=prob
    return rec


def scenario(p):
    packs={i:opening(i,p) for i in (1,5,6,2)}
    alt={"wu9":opening(6,p,"nine"),"v6group":opening(2,p,gift="group"),
         "v6two":opening(2,p,"twoS"),"v6top":opening(2,p,"topup")}
    return dict(yuan=1000*(p@np.arange(len(p))),median=int(np.searchsorted(p.cumsum(),.5))*1000,
                zero=p[0],vault=via_vault(p),packs=packs,alternatives=alt)


def clean(r):
    if isinstance(r,dict):return {k:clean(v) for k,v in r.items()}
    if isinstance(r,list):return [clean(v) for v in r]
    if isinstance(r,(np.floating,float)):return round(float(r),9)
    return r


def report():
    out={"gold":{n:horizon(n,[30,49,120,360,1560],n==299) for n in (1,2,20,41,99,299)}}
    out["silver500"]={k:binom.sf(24,k,10/29) for k in [30,60,90,120]}
    out["silver130"]={k:binom.sf(6,k,10/29) for k in [30,60]}
    out["scenarios"]={f"{g}g{n}b":scenario(money(g,n)) for g,n in (
        (1,30),(2,30),(2,120),(41,120),(99,49),(99,120),(299,30),(299,49),(299,120))}
    for y in [10,20,50,100]:
        p=np.zeros(y+1)
        p[-1]=1.
        out["scenarios"][str(y)+"k"]=scenario(p)
    out["direct_gold"]={k:opening(3,k) for k in (10,290)}
    out["direct_gold9"]=opening(3,290,"nine")
    out["direct_gold_group"]=opening(3,290,gift="group")
    return clean(out)


if __name__=="__main__":
    print(json.dumps(report(),ensure_ascii=False,indent=2))
