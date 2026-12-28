"""只用一張金券直到耗盡，或開足固定箱數後再付自選。"""
import json
import numpy as np
from scipy.optimize import brentq
from scipy.stats import binom
from calc import clean, pool, first_hit, targeted, vault


def reward_pgf(s):
    """1 張券循環至斷券，所得千元寶次數 K 的 E[s**K]。"""
    return brentq(lambda f:(10*s+10+6*f**2+2*f**4+f**8)/29-f,0,1,xtol=1e-14)


def prefix(k):
    """保留 0..k 次元寶的機率。先求常數項，再逐次用原方程比係數。"""
    f = np.zeros(k+1)
    f[0] = reward_pgf(0)
    slope = 29-12*f[0]-8*f[0]**3-8*f[0]**7
    for i in range(1,k+1):
        a = np.convolve(f[:i+1],f[:i+1])[:i+1]
        b = np.convolve(a,a)[:i+1]
        c = np.convolve(b,b)
        f[i] = (10*(i==1)+6*a[i]+2*b[i]+c[i])/slope
    assert f.sum()<1 and min(f)>=0
    return f


def until_empty(k=120):
    f = prefix(k)
    tail = 1-f.sum()
    # 收任一六階的第一盤最慢第十轉取得，超過前綴的預算必能完成。
    first6 = sum(w*(1-f[:(45+6*j+9)//10].sum()) for j,w in first_hit(3).items())
    # 只補南華與程昱。超出前綴的機率先套用第 k 千的結果作下界，再用全取作上界。
    table = np.array([targeted(b*10)[:4] for b in range(k+1)])
    rows = np.array([table[:,0],table[:,1],table[:,3],table[:,0]+table[:,1]-table[:,3]])
    lo = rows@f+tail*rows[:,-1]
    hi = rows@f+tail
    assert np.max(hi-lo)<0.0001
    # 反覆收六階的期望，續盤多一件所需費用為 51..105 百元寶。
    # r(b)=E[N(b)]-b/E[費用] 在 b>=105 時是過去 r 的凸組合，據此夾住尾項。
    b = 10*k
    renew = vault(b,3)
    offset = (renew-np.arange(b+1)/64.5)[-105:]
    base = f@renew[::10]+(100-10*f@np.arange(k+1))/64.5
    assert tail*np.ptp(offset)<0.001
    r = pool(6,"cards")[75]
    return dict(p_zero=f[0],p_below_10k=f[:10].sum(),p50_k=int(np.searchsorted(f.cumsum(),.5)),
                p_silver500=1-f[:25].sum(),  # 銀券和元寶項等權，次數的邊際分布相同
                p_wu=1-reward_pgf((1-r)**20),p_six=first6,
                mean_six=[base+tail*min(offset),base+tail*max(offset)],
                p_soul_lo=lo.tolist(),p_soul_hi=hi.tolist(),tail=tail)


def later(start,n):
    """從零銀券起，先開滿再自選。給定無回券的箱數，元寶與銀券各半。"""
    assert start>=n
    gold = np.array([1.])
    both = only = 0.
    for m in range(n+1):
        # m 箱有回券，回券有 2、4、8 三種數量。
        enough = gold[max(0,258+n-start):].sum()*binom.pmf(m,n,9/29)
        only += enough
        both += enough*binom.sf(24,n-m,0.5)
        gold = np.convolve(gold,np.array([0,0,6,0,2,0,0,0,1])/9)
    return dict(gold258=only,gold258_silver500=both)


def report_one():
    return clean(dict(single=until_empty(),later={n:later(299,n) for n in (30,49,60,90,120)}))


if __name__=="__main__":
    print(json.dumps(report_one(),ensure_ascii=False,indent=2))
