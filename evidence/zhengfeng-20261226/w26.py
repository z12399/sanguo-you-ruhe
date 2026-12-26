import sys,os,time
sys.path.insert(0,'evidence/zhengfeng-20261212')
import chain_mc as C
_o=C.Z.S.compose_case
SM={'id':170,'level':70,'stars':1,'bless':633,'inscription':2203,'evolve':6,'lucky':871,'attack':2815.0,'hp':10125.0}
def _cc(scen,lu,seed,n):
    r=_o(scen,['card106' if k=='SMK' else k for k in lu],seed,n)
    for k,c in zip(lu,r['native_replay_json']['playerinfodown']['card']):
        if k=='SMK': assert c['id']==78; c.update(SM)
        if k=='card230': c['stars']=5
    return r
C.Z.S.compose_case=_cc
A=['card146','card192','card214','card209','card211','card230','card106']
CC=['card146','card192','card214','card230','card212','card82']
N6=['card146','card192','card214','card209','card211','card82']
SK='SMK'
S7=['card146','card192','card214','card209',SK,'card211','card82']
T={'魏A':A,'魏C':CC,'N6':N6,'沙7':S7}
if __name__=='__main__':
    C.setup(); st=list(map(int,sys.argv[1].split(','))); N=int(sys.argv[2]); tag=sys.argv[3]
    for s in st:
        cases=[(l,9001+i,{}) for l in T.values() for i in range(N)]
        r=C.run(f'{tag}{s}','魏国路线',s,cases)
        for j,n in enumerate(T):
            w,cl,_,d=C.score(r[j*N:(j+1)*N],set())
            print(s,n,f'勝{w*100:.1f} 無陣亡{sum(cl)/N*100:.1f}',d,flush=True)
