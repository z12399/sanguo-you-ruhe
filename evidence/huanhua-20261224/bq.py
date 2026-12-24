"""魔王：現用隊（網站 origin/main）逐格換入四張幻化候選。用法 bq.py 第一輪場數 場景…"""
import sys,os,re,json,time
n1=int(sys.argv[1]);SCN=sys.argv[2:]
_s=open('E:/sanguo-you-ruhe/outputs/claude-hh-boss/hb.py',encoding='utf8').read().replace("_mine=Path('outputs/claude-hh-boss')","_mine=Path('E:/sanguo-you-ruhe/outputs/claude-hh1224/boss')").replace("'hhboss_'","'hhbq%d_'"%os.getpid())
Path0=__import__('pathlib').Path;Path0('E:/sanguo-you-ruhe/outputs/claude-hh1224/boss').mkdir(exist_ok=True)
sys.argv=['x'];exec(_s)
import opencc
t2s=opencc.OpenCC('t2s').convert;conf.setdefault(170,set());[conf.setdefault(k(_i)['id'],set()) for _i in cards];nmi=lambda i:nm.get(k(i)['id'],str(k(i)['id']));
norm=lambda s:t2s(re.sub(r'（.*?）|\s|!|！','',s))
SIDN={'雷暴':1,'援兵':2,'石膚':3,'破魔':4,'鼓舞':5,'骨刺':6,'爆破':7,'復生':8}
import importlib.util
src=open('E:/sanguo-you-ruhe/outputs/claude-hh1224/tools/phone-native/guild_instance.py',encoding='utf8').read();i0=src.index('STRATEGY = {');SIDN={v:k_ for k_,v in eval(src[i0+11:src.index('}',i0)+1]).items()}
P='site/data/targets/'  # 原本是 git show origin/main 取出的副本
insid={norm(v):k_ for k_,v in S.items() if v and k_ in rare}
def pick(name,star,lv,ins):
    z=[i for i in cards if i<400 and t2s(nmi(i))==t2s(name)];assert z,('沒有',name)
    want=0 if ins in('無','') else insid[norm(ins)]
    z.sort(key=lambda i:(k(i)['stars']!=star,k(i)['inscription']!=want,abs(k(i)['level']-lv)));i=z[0];c=k(i)
    assert c['stars']==star,(name,star,c['stars'])
    if c['inscription']==want and c['level']==lv: return i
    if lv in(60,70,80) and lv!=c['level']: return hyp(i,want,lv)
    if c['level']!=lv: print('等級不同',name,c['level'],lv)
    return i if c['inscription']==want else hyp(i,want,None)
def current(t):
    d=json.load(open(P+f'{t}.json',encoding='utf8'));L=d['lineups'];l=next((x for x in L if x.get('recommended')),L[0])
    st=l['strategy'];sid=SIDN[re.sub('（.*','',st['name'])];gate=int(re.search(r'\d+',str(st['start_turn'])).group())
    return [pick(c['name'],int(c.get('star',c.get('stars'))),int(c['level']),c['inscription']) for c in l['cards']],sid,gate,l
def cand(name,star,lv,v):
    z=[i for i in cards if i<400 and t2s(nmi(i))==t2s(name)];z.sort(key=lambda i:-k(i)['stars']);i=z[0]
    j=hyp(i,v,lv)
    if k(i)['stars']!=star:
        key=('star',j)
        nc=dict(cards[j]['card'],stars=star);cards[j]=dict(cards[j],card=nc)
    return j
C4={'盧植':(4,70),'諸葛亮':(5,70),'法正':(5,70),'馬騰':(5,70),'沙摩柯':(1,70)}
if __name__=='__main__':
    for t in SCN:
        b,sid,gate,l=current(t);tpl=SC[t][0];SC[t]=(tpl,sid,gate,b)
        A=[b];lab2=['原隊'];names=[t2s(nmi(i)) for i in b]
        for n,(s,lv) in C4.items():
            j=cand(n,s,lv,2241)
            for q in range(len(b)):
                if t2s(n) in names and names[q]!=t2s(n): continue
                r=b[:q]+b[q+1:]
                for p in sorted({q,1,4,len(r)}):
                    if p>len(r): continue
                    a=r[:p]+[j]+r[p:]
                    if a not in A and valid(a): A.append(a);lab2.append(f'{n} 換{nmi(b[q])}→{p+1}')
            if len(b)<8 and t2s(n) not in names:
                for p in range(len(b)+1):
                    a=b[:p]+[j]+b[p:]
                    if valid(a): A.append(a);lab2.append(f'{n} 加入→{p+1}')
        R=go('q'+t,t,A,n1,61000000+1000*int(t));m=[statistics.mean(v) for _,v,_ in R]
        print('##',t,l['name'],l['strategy']['name'],gate,f'{len(A)}組 原隊 {m[0]/1e4:.1f} 萬｜網站寫',l['result'][:70])
        for n in C4:
            z=sorted([(x,la) for x,la in zip(m,lab2) if la.startswith(n)],reverse=True)[:3];print('  ',n,'｜'.join(f'{x/1e4:.1f} {100*(x/m[0]-1):+.0f}% {la[len(n)+1:]}' for x,la in z),flush=True)
        json.dump([[la,x,[[k(i)['id'],k(i)['stars'],k(i)['level'],k(i)['inscription']] for i in a]] for la,x,a in zip(lab2,m,A)],open(f'bq-{t}.json','w'),ensure_ascii=False)
