"""共用：週日邪神 1101，B＝現用隊（王平5★第1、孫尚香第2）"""
import sys;_a=sys.argv[:];sys.argv=['x','none','1101','8']
exec(open('E:/sanguo-you-ruhe/outputs/claude-hh1224/rw1.py',encoding='utf8').read())
sys.argv=_a
WP,SSX,ZK,LS,LK=B[:5];PAD=B[5:]
def one(n,**q):
    z=[i for i in cards if i<400 and t2s(nmi(i))==t2s(n) and all(k(i)[a]==v for a,v in q.items())];z.sort(key=lambda i:(-k(i)['stars'],-k(i)['level']));return z[0]
_st={}
def star(i,s):
    if k(i)['stars']==s: return i
    if (i,s) not in _st: j=94000000+len(_st);cards[j]=dict(cards[i],card=dict(k(i),stars=s));_st[i,s]=j
    return _st[i,s]
def ins(i,name): return hyp(i,next(v for v in rare if S.get(v)==name and v not in conf[k(i)['id']]),None)
R6=[v for v in rare if rare[v]==6 and v not in(2267,2268,2269,2272,2273)]
def run(tag,G,N,start,s=None,g=None):
    s=s or sid;g=g or gate;SC[t]=(tpl,s,g,B)
    for n,a in G: assert valid(a),(n,[lab(i) for i in a],sum(cards[i]['cost'] for i in a))
    return go(f'zg{tag}_{s}_{g}',t,[a for _,a in G],N,start)
