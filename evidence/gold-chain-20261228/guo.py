"""諸葛果自選與寶庫。以百元寶為單位做有限卷積，不使用抽樣。"""
import json
import numpy as np
from scipy.stats import binom
from calc import PRICE, SOUL, STAR, costs, money, pool, clean, horizon

START = 299
TARGET = 155
assert STAR[TARGET] == 1 and SOUL[TARGET] == 10 and PRICE[TARGET] == 99
assert all(TARGET not in pool(i,t) for i in (1,2,5,6) for t in ("cards","card_souls"))
assert TARGET not in pool(3,"card_souls")
GAPS = [(max(0,30*(4-i)-SOUL[TARGET])+3)//4 for i in range(5)]
assert GAPS == [28,20,13,5,0]


def first_cost(b,p):
    """至第一次帶走諸葛果 ×4 的總費用分布。超出 b 的部分對期限內得獎貢獻為零。"""
    f = np.zeros(b+1)
    for fee,weight in costs(1):
        if fee <= b:
            f[fee] += p*weight
    misses = costs(3)
    for x in range(51,b+1):
        f[x] += (1-p)*sum(w*f[x-fee] for fee,w in misses if x>=fee)
    return f


def have_gold(n,threshold):
    """給定 K 次元寶，其餘 n−K 箱的回金分布。起始金券足夠，沒有中途斷券。"""
    assert n<=START
    ret = np.array([10,0,6,0,2,0,0,0,1])/19
    f = np.array([1.])
    out = np.zeros(n+1)
    need = max(0,threshold+n-START)
    for m in range(n+1):
        out[n-m] = f[need:].sum()
        f = np.convolve(f,ret)
    return out


def joint(p,n=120):
    """固定開滿 n 箱。先用所得元寶追寶庫，再看剩餘金券足以補幾張。"""
    by_y = money(START,n)
    k = np.arange(n+1)*10
    b = int(k[-1])
    one = first_cost(b,p)
    mass = np.array([1.])
    cdf = [np.ones(n+1)]
    for _ in range(28):
        mass = np.convolve(mass,one)[:b+1]
        cdf.append(mass.cumsum()[k])
    hits = np.array(cdf)
    assert np.all(np.diff(hits,axis=0)<1e-12)
    each = {i:have_gold(n,99*i) for i in range(5)}
    # 精確分組。缺 4 張時不能又把同一個結果算入缺 3 張。
    paid = {}
    for i,t in enumerate(GAPS):
        band = hits[t] - (hits[GAPS[i-1]] if i else 0)
        paid[i] = by_y @ (band*each[i])
    assert abs(by_y@have_gold(n,299)-horizon(299,[n])['periods'][n]['keep299'])<1e-9
    return dict(p=p,boxes=n,p_one=by_y@hits[1],mean_souls=4*sum(by_y@hits[1:].T),
                p_five=by_y@hits[5],p_keep297=by_y@each[3],
                p_five_and_297=by_y@(hits[5]*each[3]),p_keep396=by_y@each[4],
                can_finish=sum(paid.values()),finish_by_min_cards=paid,
                saved_reference=99*sum(by_y@hits[x] for x in GAPS[:-1]))


def guo_report():
    out = dict(routes={},sensitivity={},fixed={},gold_packs={})
    for i,t in enumerate(GAPS):
        y = 53550*t
        out["routes"][i] = dict(gold=99*i,still_need=max(0,110-30*i),wins=t,
                                 yuan=y,other_six=7*t,weeks_equiv=y*29/300000)
    for den in (4,8,16):
        out["sensitivity"][den]=dict(mean_one=8400+(den-1)*6450,**joint(1/den))
    for y in [10000,20000,50000,100000]:
        f = first_cost(y//100,1/8)
        out["fixed"][y]=dict(p_one=f.sum())
    for buys in range(4):
        packs = (START-buys*99)//10
        r = pool(3,"cards")[TARGET]
        out["gold_packs"][buys] = dict(packs=packs,left=START-99*buys-10*packs,
            mean_extra=packs*10*r,any_extra=binom.sf(0,packs*10,r),
            p_max_star=binom.sf(3-buys,packs*10,r))
    first = first_cost(1200,1/8)
    five = np.array([1.])
    for _ in range(5):
        five = np.convolve(five,first)[:1201]
    out["p_five_after_spending_297"] = money(2,120) @ five.cumsum()[::10]
    return clean(out)


if __name__=="__main__":
    print(json.dumps(guo_report(),ensure_ascii=False,indent=2))
