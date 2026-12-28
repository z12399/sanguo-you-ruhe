"""同一筆金券的整體比較。只計算分布和期望，沒有抽樣與遊戲呼叫。"""
from collections import Counter
from functools import lru_cache
import sys
from xml.etree import ElementTree as ET
from math import ceil
import json
import numpy as np
from scipy.signal import lfilter, fftconvolve
from scipy.stats import binom
from calc import HERE, E, CFG, NEW, PRICE, STAR, RARITY, SOUL, PACKS, pool, costs, clean

START = 263200
Y = 10000
NAMES = dict(zip(PRICE,("甄姬 左慈 王越 于吉 宋朝 南華 王平 法正 董白 諸葛恪 辛憲英 龐德 朱然 程昱 孟達 張溫 "
    "呂布 諸葛果 張仲景 曹植 鄧艾 關平 卑彌呼 賀齊 戲志才 郝昭 凌操 沙摩柯 曹節 伏皇后 黃承彦 曹彰 周處 臧霸 關興 沮授 曹嬰 禰衡 文欽 "
    "呂綺玲 黃舞蝶 張寧 孫魯育 徐芸").split()))
assert len(NAMES)==44 and NAMES[155]=='諸葛果' and NAMES[170]=='沙摩柯' and NAMES[186]=='徐芸'
assert ET.tostring(ET.parse(NEW/'Rewards.xml').find('BuyCardReward'))==ET.tostring(ET.parse(CFG/'Rewards.xml').find('BuyCardReward'))
MILESTONES = ET.parse(NEW/'Rewards.xml').find('BuyCardReward')
TIER = {int(n.get('id')):int(n.get('rare')) for n in ET.parse(CFG/'Inscription.xml').iter('Inscription') if n.get('rare')}
# 本來即可合成或已滿星的進度不重複計。保留龐德的吞噬用途，最多認列到四星。
BASE = {i:min(5,STAR[i]+SOUL.get(i,0)//30) for i in PRICE}
ROOM = {i:(4 if i==157 else 5)-BASE[i] for i in PRICE}
assert ROOM[80]==0 and ROOM[157]==3
# 指定拿某一種，每盤最多一格。缺目標時收三格六階中最先轉到的那一格。
APPEAR={155:1/8,75:4/8,166:3/8,157:1/8}
SIZE={155:4,75:6,166:6,157:6}
LADDER=json.loads((E/'smash-ladder-20261228/ladder-summary.json').read_text(encoding='utf8'))
assert [LADDER[k]['steady'] for k in ('基準','徐芸','合道','合道+沙3','果5','合道+果5')]==[163,174,172,176,184,188]


@lru_cache(None)
def awards(spend,start=START):
    if start<START:
        raise ValueError("僅適用已核實的 263,200 元寶進度之後。")
    out=Counter()
    for row in MILESTONES:
        x=int(row.get('param1'))
        if start<x<=start+spend:
            out['steps']+=1
            for a in row:
                t=a.tag
                k=int(a.get('id',0))
                v=int(a.get('value'))
                if t=='CardPiece':
                    out[k]+=v
                    out['soul']+=v
                elif t=='Inscription':
                    out['tier'+str(TIER[k]) if k else 'chaos']+=v
                elif t=='Crystal':
                    out['crystal']+=v
                else:
                    raise ValueError(t)
    return out


def truncated(n,p,limit,size=1):
    """前 limit 格保留精確值，最末格收所有更大結果。"""
    count=ceil(limit/size)
    out=np.zeros(limit+1)
    if not n or not p:
        out[0]=1
    else:
        out[:limit:size]=binom.pmf(np.arange(count),n,p)
        out[-1]=binom.sf(count-1,n,p)
    return out


def combine(a,b,limit):
    c=np.convolve(a,b)
    d=c[:limit+1].copy()
    d[-1]+=sum(c[limit+1:])
    return d


def add_fixed(p,n,limit):
    d=np.zeros(limit+1)
    np.add.at(d,np.minimum(np.arange(len(p))+n,limit),p)
    return d


@lru_cache(None)
def draws(idx):
    cards=pool(idx,'cards')
    gift={1:10,2:5,3:5,4:5,5:0,6:0}[idx]
    if idx==4:
        # V8 歷史表的 23 個可見目標只占 23/24。餘量不擅自分攤。
        souls={v['card_id']:v['raw_value_f32']/100 for v in PACKS[4]['card_souls']}
        assert abs(sum(souls.values())-23/24)<1e-6
    else:
        souls=pool(idx,'card_souls') if gift else {}
    return cards,souls,gift,sum(v for k,v in cards.items() if RARITY[k]==4)


def hit_pdf(k):
    fees=np.zeros(118)
    for v,w in costs(k):fees[v]=w
    return fees


@lru_cache(None)
def kernels(b,p):
    # M = (1-p)*C3*(delta + M)。M[x] 是未取到目標之前，花到 x 時恰領六階的機率。
    miss=(1-p)*hit_pdf(3)
    den=np.r_[1.,-miss[1:]]
    m=lfilter(miss,den,np.r_[1.,np.zeros(b)])
    hit=lfilter(p*hit_pdf(1),den,np.r_[1.,np.zeros(b)])
    return np.cumsum(m),hit


def conv_budget(a,b):
    return np.maximum(0,fftconvolve(a,b)[:len(a)])


@lru_cache(None)
def vault_plan(b,goals,pguo=1/8):
    """依序追各種卡魂，達標後改收六階。單位是百元寶，未帶走的不計。"""
    done=np.r_[1.,np.zeros(b)]
    six=0.
    gains={}
    for i,h in goals:
        assert i not in gains
        m,hit=kernels(b,pguo if i==155 else APPEAR[i])
        chances=[]
        for _ in range(h):
            six+=float((done*m[::-1]).sum())
            done=conv_budget(done,hit)
            chances.append(min(1.,float(done.sum())))
        # 缺前面的目標時，後面的也有可能完全沒開始。
        pmf=np.maximum(0,-np.diff([1.]+chances+[0.]))
        assert abs(pmf.sum()-1)<1e-7
        gains[i]=pmf/pmf.sum()
    six+=float((done*kernels(b,0)[0][::-1]).sum())
    return gains,six


def evaluate(budget,title,*,buy=(),gold=0,goldidx=3,hd=0,rune=0,rune2=0,
             upgrade=False,idx=0,draw_y=None,goals=(),progress=START,group=False,
             pguo=1/8,nine=False,rule=''):
    chosen=Counter(buy)
    assert all(0<=n<=ROOM[i] for i,n in chosen.items())
    coin=sum(PRICE[x] for x in buy)+gold*PACKS[goldidx]['base_price']+hd*60+rune*10+rune2*40
    boxes=budget-coin
    assert boxes>=0
    total=boxes*Y
    silver=boxes*200-hd*500-rune2*200
    needed=boxes*580+rune*100
    charge=628000 if upgrade else 0
    available=total-charge
    n=((available if draw_y is None else draw_y)//PACKS[idx]['base_price']) if idx else 0
    pay=n*PACKS[idx]['base_price']
    assert 0<=pay<=available
    extra=available-pay if (draw_y is not None or not idx) else 0
    extra=extra//100*100  # 寶庫以百元寶為單位，超級十連的零頭另留。
    m=awards(pay,progress)
    got,six=vault_plan(extra//100,tuple(goals),pguo)
    packs=[(k,j)for k,j in ((goldidx,gold),(idx,n)) if j]
    raw_s=sum(j*(9 if nine and k in (3,4,5,6) else 10)*draws(k)[3]for k,j in packs)
    out=dict(title=title,budget=budget,chosen=dict(chosen),goldpacks=gold,goldidx=goldidx,hd=hd,
        rune=rune,rune2=rune2,upgrade=upgrade,idx=idx,ypacks=n,y_spend=pay,v_spend=extra,
        y_unspent=available-pay-extra,gold_for_boxes=boxes,silver=silver,copper=needed,weeks=boxes*29/30,
        awards={str(i):v for i,v in m.items()},tier6=m['tier6']+six,v_six=six,tier8=m['tier8'],
        cards=10*sum(j for k,j in packs)+len(buy),s_cards=raw_s+len(buy),
        souls=sum(j*draws(k)[2]for k,j in packs)+m['soul'],new=0.,up=0.,equiv=0.,spare=0.,full_ok=0.,
        five=0.,details={},rule=rule,v_soul={},milestone_souls=m['soul'])
    for i,v in got.items():
        out['v_soul'][i]=SIZE[i]*(np.arange(len(v))@v)
        out['souls']+=out['v_soul'][i]
    for i in PRICE:
        h=ROOM[i]
        if h==0:continue
        full=np.zeros(h+1)
        full[chosen[i]]=1
        soul=np.zeros(30*h+1)
        soul[min(30*h,SOUL.get(i,0)%30+m[i])]=1
        if i in got:
            q=np.zeros(30*h+1)
            np.add.at(q,np.minimum(np.arange(len(got[i]))*SIZE[i],30*h),got[i])
            soul=combine(soul,q,30*h)
        for k,j in packs:
            rate,frags,bonus,_=draws(k)
            a=9 if nine and k in (3,4,5,6) else 10
            if i in rate: full=combine(full,truncated(j*a,rate[i],h),h)
            if i in frags:
                g=bonus if group else 1
                soul=combine(soul,truncated(j*bonus//g,frags[i],30*h,g),30*h)
        complete=np.bincount(np.arange(len(soul))//30,weights=soul,minlength=h+1)
        f=combine(full,complete,h)
        assert abs(f.sum()-1)<1e-7,(title,i,f.sum())
        gain=np.arange(h+1)@f
        if gain<1e-12:continue
        new=1-f[0] if BASE[i]==0 else 0.
        out['new']+=new
        out['up']+=gain-new
        out['equiv']+=gain*PRICE[i]
        out['full_ok']+=np.arange(h+1)@full
        if BASE[i]+h==5:out['five']+=f[-1]
        out['details'][i]=dict(name=NAMES[i],start=BASE[i],gain=gain,p_new=new,p_end=f[-1],price=PRICE[i])
    out['spare']=out['s_cards']-out['full_ok']
    out['p_guo']=out['details'].get(155,{}).get('p_end',0.)
    out['total']=out['new']+out['up']
    assert -1e-7<=out['spare'] and 0<=silver+870
    return clean(out)


def lineup(b):
    # 各條路的整體配置，元寶包全買時剩餘的尾款保留。混合路使用同一筆元寶。
    pure=((155,28),)
    many=((155,28),(166,21),(75,16),(157,12))
    broad=((166,1),(75,1),(157,2),(155,28))
    d={}
    def add(k,t,**kw):d[k]=evaluate(b,t,**kw)
    if b>=299:add('xu','自選徐芸',buy=[186],rule='徐芸 1★70 神速約 174 關')
    if b>=99:
        n=min(4,b//99)
        add('buy','自選諸葛果 ×'+str(n)+'，其餘收六階',buy=[155]*n,
            rule={3:'諸葛果 4★ 豪氣約 172 關',4:'諸葛果 5★ 豪氣約 184 關'}.get(n,''))
    if b>=297:add('spread','自選凌操、沮授、諸葛果，其餘收六階',buy=[169,182,155])
    if b>=49:add('low','用 49 張金券自選 ×'+str(min(5,b//49))+'，其餘收六階',buy=[166,163,171,173,75][:min(5,b//49)])
    if b>=10:add('gold','普通金券十連，其餘收六階',gold=b//10)
    add('six','寶庫只收六階')
    add('multi','寶庫依序補四人，再收六階',goals=broad)
    add('focus','寶庫先追諸葛果，再收六階',goals=pure,rule='諸葛果滿星後改豪氣約 184 關')
    add('all','寶庫依序補四人至各自上限',goals=many)
    add('basic','普通元寶十連',idx=1)
    add('wei','魏蜀十連',idx=5)
    add('wu','吳群十連',idx=6)
    if b>=60:
        add('hd','合道＋寶庫先追諸葛果',hd=1,goals=pure,rule='合道約 172 關，諸葛果滿星後兩者約 188 關')
        add('collection','合道＋寶庫依序補四人',hd=1,goals=broad,rule='合道約 172 關，另有滿星諸葛果的雙項紀錄約 188 關')
        add('hdall','合道＋寶庫依序補四人至各自上限',hd=1,goals=many,rule='合道與諸葛果滿星後約 188 關，其他卡未合測')
    if b>=70:
        add('hdgold','合道＋金券十連，其餘收六階',hd=1,gold=(b-60)//10,rule='單看合道約 172 關，抽卡結果未合測')
    if b>=144:
        add('hd8','合道＋金券十連＋吳群到八階，餘額收六階',hd=1,gold=(b-134)//10,idx=6,draw_y=737000,rule='單看合道約 172 關。抽卡和八階信仰沒有合測')
    if b>=130:
        add('hd7','合道＋金券十連 7 包＋寶庫',hd=1,gold=7,goals=pure,rule='合道與諸葛果滿星後約 188 關。其他卡未合測')
    if b>=159:
        add('sha2','合道＋沙摩柯 2★＋寶庫',hd=1,buy=[170],goals=pure,rule='前兩項約 174 關，後續未合測')
        add('guo2','合道＋諸葛果 2★＋寶庫',hd=1,buy=[155],goals=((155,20),),rule='合道與諸葛果滿星後約 188 關')
    if b>=258:
        add('sha3','合道＋沙摩柯 3★＋吳群',hd=1,buy=[170]*2,idx=6,rule='前兩項約 176 關，後續未合測')
        add('guo3','合道＋諸葛果 3★＋寶庫',hd=1,buy=[155]*2,goals=((155,13),),rule='合道與諸葛果滿星後約 188 關')
    if b>=110:
        add('run','合道＋一級符文箱 ×5＋寶庫',hd=1,rune=5,goals=pure,rule='合道與滅吳約 177 關，須先抽到。其餘未合測')
        add('some','合道＋普通金券十連 5 包＋寶庫',hd=1,gold=5,goals=pure,rule='合道與諸葛果滿星後約 188 關。抽卡部分未合測')
    if b>=260:add('r2','合道＋二級符文箱 ×5＋寶庫',hd=1,rune2=5,goals=pure)
    if b>=246:add('four','四顆七階自選＋寶庫',hd=4,goals=pure)
    if b>=63:add('stun','暈眩升至 60 級＋寶庫',upgrade=True,goals=pure,rule='單用暈眩約 166 關，其餘未合測')
    if b>=74:add('split','吳群抽到八階獎勵，其餘進寶庫',idx=6,draw_y=737000,goals=pure)
    if b>=134:add('mix','合道＋吳群抽到八階＋寶庫',hd=1,idx=6,draw_y=737000,goals=pure,rule='合道與諸葛果滿星後約 188 關。其餘未合測')
    if b>=184:add('wide','合道＋金券十連 5 包＋吳群到八階＋寶庫',hd=1,gold=5,idx=6,draw_y=737000,goals=pure)
    add('v6','VIP6 超級元寶十連',idx=2)
    if b>=30:add('v8','VIP8 金券超級抽，其餘收六階',gold=b//30,goldidx=4)
    if b>=134:add('mix6','VIP6 合道＋超級十連到八階＋寶庫',hd=1,idx=2,draw_y=2888*256,goals=pure)
    return d


def report_portfolio():
    out={b:lineup(b) for b in [1,10,49,60,99,159,258,299,396,456]}
    r=out[299]
    assert r['wu']['awards']['steps']==43 and r['wu']['tier6']==21 and r['wu']['tier8']==1
    assert r['wu']['awards']['crystal']==30000 and r['wu']['awards']['chaos']==5650
    assert r['mix']['v_spend']==1653000 and r['mix']['tier8']==1
    assert r['xu']['new']==1 and r['xu']['equiv']==299
    assert r['hd8']['goldpacks']==16 and r['hd8']['v_spend']==53000
    assert r['hd8']['tier8']==1 and r['hd8']['awards']['tier6']==14
    assert r['hd8']['silver']==15300 and r['gold']['goldpacks']==29
    assert 0.739<r['mix']['p_guo']<0.740 and r['all']['new']>.9999
    assert r['wu']['awards']['soul']==365 and r['basic']['equiv']==98
    assert r['gold']['new']>9.5 and r['gold']['total']>22
    assert abs(r['six']['tier6']-463.07712277)<1e-6
    assert abs(evaluate(299,'check',hd=1,goals=((155,28),),pguo=1/16)['p_guo']-.144366229)<1e-7
    assert abs(evaluate(299,'check',hd=1,idx=6,draw_y=737000,goals=((155,28),),pguo=1/16)['p_guo']-.00187779)<1e-7
    assert abs(evaluate(299,'check',gold=29,group=True)['total']-22.3389)<.0001
    assert abs(evaluate(299,'check',gold=29,nine=True)['total']-20.2143)<.0001
    assert awards(2990000,1000000)['tier8']==0
    assert r['v6']['new']>3.9 and r['v6']['up']>23
    assert r['six']['v_six']>463 and r['six']['v_six']<464
    assert abs(r['wu']['up']-5)<0.0001 and r['wu']['new']==1
    for level,plans in out.items():
        for k,p in plans.items():
            assert p['v_spend']+p['y_spend']+628000*p['upgrade']+p['y_unspent']==p['gold_for_boxes']*Y
            assert 0<=p['p_guo']<=1
            assert abs(p['equiv']-sum(x['price']*x['gain'] for x in p['details'].values()))<1e-4
    return out


if __name__=='__main__':
    out=report_portfolio()
    path=HERE/'portfolio.json'
    html=HERE.parents[1]/'docs/gold-portfolio-20261228.html'
    start='<script id="portfolio" type="application/json">'
    before,body=html.read_text(encoding='utf8').split(start)
    raw,after=body.split('</script>',1)
    saved=json.dumps(out,ensure_ascii=False,separators=(',',':'))
    if '--write' in sys.argv:
        path.write_text(saved+'\n',encoding='utf8',newline='\n')
        html.write_text(before+start+saved+'</script>'+after,encoding='utf8',newline='\n')
        raw=saved
    assert json.loads(raw)==json.loads(saved)==json.loads(path.read_text(encoding='utf8'))
    print(f"通過核對。{len(out)} 種預算，{sum(map(len,out.values()))} 組結果。")
