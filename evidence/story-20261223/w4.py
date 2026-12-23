from w2 import *
def pre(x): return int(CB[cid(x)].get('Pre'))-(1 if SK.get(C(x)['card']['inscription'])=='神速' else 0)
if __name__=='__main__':
    print('B',[(desc(x),CB[cid(x)].get('Pre'),pre(x)) for x in B])
    F=sorted([x for x in cards if pre(x)<=2],key=lambda x:(pre(x),-C(x)['card']['level']))
    seen=set(); L=[]
    for x in F:
        q=(cid(x),C(x)['card']['inscription'],C(x)['card']['level']//10)
        if q in seen: continue
        seen.add(q); L.append(x)
    print(len(L)); print([(pre(x),desc(x),cost([x])) for x in L if pre(x)<=1])
    part=int(sys.argv[1]); V=[(B,3,3)]
    for x in L:
        if x in B: continue
        for drop in (277,175,100,220):       # 周瑜、司馬徽、袁術、董襲
            c=[y for y in B if y!=drop]
            for p in (0,1):
                t=c[:p]+[x]+c[p:]
                if valid(K,t): V.append((t,3,3))
    V=[V[0]]+V[1:][part::2]; print(len(V))
    run('w4_%d'%part,K,V,71200000,32); show('w4_%d'%part,14)
