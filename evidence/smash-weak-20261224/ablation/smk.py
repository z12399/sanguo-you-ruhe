"""孫堅301／呂布303／呂布302：沙摩柯各位置、張郃第1格、李儒；第 100 關同種子。"""
import sys,json;sys.path[:0]=['tools/phone-native','src']
import smash_matchup as M
W=json.load(open('evidence/smash-weak-20261224/result.json',encoding='utf-8'))['groups']
Z='card159';S='card298';LR='card111'
idn=lambda k:M.CARDS[k]['card']['id'];ok=lambda q:len(set(map(idn,q)))==len(q)<=8 and sum(M.CARDS[z]['cost'] for z in q)<=166
nm=lambda t:'、'.join(M.CARDS[k]['tw'] for k in t)
J=[];L=[]
for g in('301','303','302'):
    w=W[g];t=w['team'];V=[('原',t)]
    if S in t:
        V.append(('去沙',[x for x in t if x!=S])); b=[x for x in t if x!=S]
        V+=[(f'沙第{k+1}',b[:k]+[S]+b[k:]) for k in range(len(b)+1)]
    else:
        for i in range(len(t)):
            b=t[:i]+t[i+1:];V+=[(f'沙換{M.CARDS[t[i]]["tw"]}第{k+1}',b[:k]+[S]+b[k:]) for k in(1,i,7)]
    for i in range(len(t)):
        b=t[:i]+t[i+1:];V.append((f'張郃首換{M.CARDS[t[i]]["tw"]}',[Z]+b))
        V.append((f'李儒換{M.CARDS[t[i]]["tw"]}',t[:i]+[LR]+t[i+1:]))
    for n,q in V:
        if ok(q): J.append((q,w['sid'],w['gate'],int(g),100));L.append((g,n,nm(q)))
N=100;R=M.batch(J,N,930_000_000)
for g in('301','303','302'):
    o=sorted([i for i in range(len(J)) if L[i][0]==g],key=lambda i:-R[i][0]);print('==',g)
    for i in o:
        if i in o[:7] or L[i][1] in('原','去沙') or L[i][1].startswith('沙第'): print('  ',R[i][0],L[i][1],'牆破',M.LOSS[i][0],L[i][2] if i in o[:7] else '')
