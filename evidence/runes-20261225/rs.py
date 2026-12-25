"""闖天關：現用隊逐卡裝一、二級符文。rs.py 場數 層 組…（不給組＝列出每組第 149／200 層原勝率）"""
import sys
from hh import *
import xml.etree.ElementTree as ET
CF='E:/sanguo-you-ruhe/outputs/live-config-20261223/config/'
_x=lambda f:ET.fromstring(open(CF+f,'rb').read())
SK={int(e.get('ID')):(int(e.get('Prototype') or 0),[c.get('Value') for c in e]) for e in _x('CardSkill.xml').iter('Skill') if (e.get('ID') or '').isdigit()}
CB={int(c.get('ID')):c for c in _x('CardBaseInfo.xml').iter() if (c.get('ID') or '').isdigit() and c.get('Pre')}
GR=[{int(s.get('id')) for s in g} for g in _x('Inscription.xml').find('ConflictSkills')]
RU=list(range(6700,6715))+list(range(6750,6765));TW=dict(zip(RU,'魏緣 蜀緣 吳緣 群緣 滅魏 滅蜀 滅吳 滅群 利刃 堅甲 強軍 撫眾 防緩 防默 防封 男緣 女緣 欺男 霸女 速行 緩行 豪氣 天罡 假死 銳兵 精甲 精銳 御下 劍魂 堅城'.split()))
def fits(c,r):
    b=CB[c['id']];p,v=SK[r]
    if c['stars']<int(b.get('maxstar') or 5) or p in(507,): return False
    if (p==500 and v[0]==(b.get('shili') or '0')) or (p==501 and v[0]==(b.get('Female') or '0')) or (p==505 and int(b.get('Pre'))+int(v[0])<1): return False
    n=b.find(f"Skills_{c['stars']}");h={SK[int(z.get('ID'))][0] for z in (n if n is not None else []) if (z.get('ID') or '').isdigit() and int(z.get('ID')) in SK}
    if c['inscription']: h.add(SK[c['inscription']][0])
    return p not in h and not any(p in g and h&g for g in GR)
def rk(z,r):
    x=json.loads(json.dumps(M.CARDS[z]));x['card']['rune']=r;q=f'R{z}_{r}';M.CARDS[q]=x;return q
if __name__=='__main__':
    n=int(sys.argv[1]);f=int(sys.argv[2]);G0=sys.argv[3:];T=teams();out='E:/sanguo-you-ruhe/outputs/claude-hh1224/rune/'
    if not G0:
        g=sorted(T);R=batch([(*T[x],int(x),fl) for x in g for fl in (149,200)],n,2_400_000_000,'hh-rs0')
        for i,x in enumerate(g): print(x,f'{R[2*i]:.0f}/{R[2*i+1]:.0f}',M.CARDS and nm(T[x][0]))
    for g in G0:
        t,s,w=T[g];J=[t];L=['原隊']
        for q,z in enumerate(t):
            for r in RU:
                if fits(M.CARDS[z]['card'],r): J.append(t[:q]+[rk(z,r)]+t[q+1:]);L.append((M.CARDS[z]['tw'],TW[r]))
        R=batch([(a,s,w,int(g),f) for a in J],n,2_500_000_000,'hh-rs'+g);json.dump([[a,b] for a,b in zip(L,R)],open(out+f's{g}.json','w',encoding='utf8'),ensure_ascii=False)
        print('##',g,f,f'原 {R[0]:.0f}｜'+'｜'.join(f'{b:.0f} {a[0]}{a[1]}' for b,a in sorted(zip(R[1:],L[1:]),reverse=True)[:12]),flush=True)
