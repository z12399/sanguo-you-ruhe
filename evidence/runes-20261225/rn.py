"""符文：現用隊每張滿星卡裝上每一種裝得上的一、二級符文（位置、銘文、等級都不變，每張卡同時保留原銘文）。
用法 rn.py 場數 場景…　衝突規則照原生：同機制、衝突群、自身勢力／性別、速度<1。"""
import sys;_ar=sys.argv[1:];sys.argv=['x','48']
exec(open('E:/sanguo-you-ruhe/outputs/claude-hh1224/bq3.py',encoding='utf8').read().replace("if __name__=='__main__':","if False:"))
import xml.etree.ElementTree as ET
CF='E:/sanguo-you-ruhe/outputs/live-config-20261223/config/'
_x=lambda f:ET.fromstring(open(CF+f,'rb').read())
SK={int(e.get('ID')):(int(e.get('Prototype') or 0),e.get('Name'),[c.get('Value') for c in e]) for e in _x('CardSkill.xml').iter('Skill') if (e.get('ID') or '').isdigit()}
CB={int(c.get('ID')):c for c in _x('CardBaseInfo.xml').iter() if (c.get('ID') or '').isdigit() and c.get('Pre')}
GR=[{int(s.get('id')) for s in g} for g in _x('Inscription.xml').find('ConflictSkills')]
RU=list(range(6700,6715))+list(range(6750,6765))
TW=dict(zip(RU,'魏緣 蜀緣 吳緣 群緣 滅魏 滅蜀 滅吳 滅群 利刃 堅甲 強軍 撫眾 防緩 防默 防封 男緣 女緣 欺男 霸女 速行 緩行 豪氣 天罡 假死 銳兵 精甲 精銳 御下 劍魂 堅城'.split()))
def full(i): c=k(i);return c['stars']>=int(CB[c['id']].get('maxstar') or 5)
def fits(i,r):
    c=k(i);b=CB[c['id']];p,_,v=SK[r]
    if p==500 and v[0]==(b.get('shili') or '0'): return False
    if p==501 and v[0]==(b.get('Female') or '0'): return False
    if p==505 and int(b.get('Pre'))+int(v[0])<1: return False
    n=b.find(f"Skills_{c['stars']}");have={SK[int(z.get('ID'))][0] for z in (n if n is not None else []) if (z.get('ID') or '').isdigit() and int(z.get('ID')) in SK}
    if c['inscription']: have.add(SK[c['inscription']][0])
    return p not in have and not any(p in g and have&g for g in GR)
_rc={}
def withrune(i,r,lv=None):
    if (i,r,lv) in _rc: return _rc[i,r,lv]
    j=97000000+len(_rc);c=dict(k(i),rune=r)
    if lv: c.update(level=lv,hp=0.,attack=0.)
    d={6711:-3,6762:-6}.get(r,0);cards[j]=dict(cards[i],card=c,cost=cards[i]['cost']+d);_rc[i,r,lv]=j;return j
if not globals().get('NORUN'):
    n=int(_ar[0])
    for t in _ar[1:]:
        b,sid,gate,l=current(t);tpl=SC[t][0];SC[t]=(tpl,sid,gate,b);A=[b];L=[('原隊','')]
        for q,i in enumerate(b):
            if not full(i): continue
            for r in RU:
                if fits(i,r) and r not in(6711,6762): A.append(b[:q]+[withrune(i,r)]+b[q+1:]);L.append((nmi(i),TW[r]))
        t0=time.time();R=go('rn'+t,t,A,n,140_000_000);m=[statistics.mean(v) for _,v,_ in R];B=R[0][1]
        se=[statistics.stdev([x-y for x,y in zip(v,B)])/n**.5 for _,v,_ in R]
        json.dump([[a,c,x,s] for (a,c),x,s in zip(L,m,se)],open(f'E:/sanguo-you-ruhe/outputs/claude-hh1224/rune/{t}.json','w',encoding='utf8'),ensure_ascii=False)
        z=sorted(zip(m,se,L),key=lambda x:-x[0]);o=[x for x in z if x[0]>m[0]][:14]
        print('##',t,'可裝：'+'、'.join(nmi(i) for i in b if full(i)),f'{len(A)}組×{n} 原隊 {m[0]/1e4:.1f}萬 {time.time()-t0:.0f}秒｜'+'｜'.join(f'{100*(x/m[0]-1):+.0f}±{196*s/m[0]:.0f}% {a}{c}' for x,s,(a,c) in o),flush=True)
