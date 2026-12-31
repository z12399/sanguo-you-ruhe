"""週四專用：核心＝bw28/core.py；隊伍可用文字寫：'左慈1 血咒4／曹沖 紅瞳!／…'"""
_a31=__import__('sys').argv[1:]
exec(open('E:/sanguo-you-ruhe/outputs/bw28/sweep.py',encoding='utf8').read().split("if __name__=='__main__':")[0].replace("OUTD='E:/sanguo-you-ruhe/outputs/bw28/'","OUTD='E:/sanguo-you-ruhe/outputs/bw28/'"))
ARG=_a31
OUT31='E:/sanguo-you-ruhe/outputs/th31/'
s2t=opencc.OpenCC('s2t').convert
# 沙摩柯 80
for i in list(cards):
    if i<400 and t2s(nmi(i))=='沙摩柯' and k(i)['stars']==1 and k(i)['level']==70: _sm=hyp(i,insid[norm('冥陣')],80);print('沙摩柯80',full(_sm));POOL.append(_sm)
def find(tok):
    """'名[星][/等級] 銘文'；銘文省略＝唯一或最高"""
    m=re.match(r'\s*([^\d\s/]+)(\d)?(?:/(\d+))?\s*(.*)$',tok);n,st,lv,ins=m.groups();n=t2s(n)
    if n=='沙摩柯' and not ins: return _sm
    z=[i for i in cards if i<400 and t2s(nmi(i))==n]
    if n=='曹冲' or not z: z=[i for i in cards if i<400 and t2s(nmi(i))in(n,n.replace('冲','衝'))]
    if st: z=[i for i in z if k(i)['stars']==int(st)]
    if lv: z=[i for i in z if k(i)['level']==int(lv)]
    if ins:
        y=[i for i in z if norm(S.get(k(i)['inscription'],'无') if k(i)['inscription'] else '无')==norm(ins)]
        if y: z=y
        else:
            z.sort(key=lambda i:(-k(i)['stars'],-k(i)['level']));return hyp(z[0],insid[norm(ins)])
    assert z,('沒有',tok);z.sort(key=lambda i:(-k(i)['stars'],-k(i)['level'],-(k(i)['inscription'] or 0)));return z[0]
def T31(s): return [find(x) for x in re.split('[／,]',s) if x.strip()]
def cost(a): return sum(cards[i]['cost'] for i in a)

# ---- 2026-12-31 追加：加成卡只有前段（會上場）算滿，後備算 0.35 ----
def isb(t,i):
    e,F,X,K,_=RULE[t];c=CB[k(i)['id']];return (int(c.get('shili')) in F)+((1 if c.get('Female')=='1' else 2) in X)+(k(i)['id'] in K)
def emul(t,a,nfront=6):
    e=RULE[t][0];return 1.35+e/100*sum(isb(t,i)*(1 if j<nfront else .35) for j,i in enumerate(a))
def rank2(tag,t,L,n,start,nf=6):
    R=rank(tag,t,L,n,start);return sorted([(statistics.mean(r[4])*emul(t,r[1],nf)/100,)+tuple(r[1:]) for r in R],key=lambda r:-r[0])
def dump(f,R): json.dump([(r[0],r[1],r[2],r[3],statistics.mean(r[4]),sorted(r[4])[len(r[4])//10],[full(i) for i in r[1]],sum(v<5e5 for v in r[4])/len(r[4])) for r in R],open(OUT31+f,'w',encoding='utf8'),ensure_ascii=False)
