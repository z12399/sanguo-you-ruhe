"""練滿版：現用隊同一批卡全部 5★80（龐德維持1★），鞠義合道、童淵精銳、玩家85級城牆。各組前2配置。"""
from up import *
FF=(170,250,400,800)
def mx(k):
    x=get(k);n=x['tw'];m=dict(lv=80)
    if n!='龐德': m['st']=max(int(x['card']['stars']),{'陳武':4,'鮑三娘':4,'曹沖':4,'蔣幹':3}.get(n,5))
    if n=='鞠義' and x['ins_tw'].startswith('衛道'): m['ins']=2300+1
    if n=='童淵': m['rune']=R1['精銳']
    return var(k,**m)
if __name__=='__main__':
    from sev import S7
    J=[];K=[]
    for g in GR:
        for c in tops(g,2):
            q=tuple(var(k,**{**json.loads(mx(k).split('|',1)[1]),**({'ins':S7['合道']} if get(k)['tw']=='鞠義' else {})}) for k in c[0])
            if not ok(q,175): continue
            for f in FF: J.append((q,c[1],c[2],int(g),f,72000,60));K.append((g,f))
    R=sim(J,40,1_300_000_000,175);d={}
    for (g,f),r in zip(K,R): d[g,f]=max(d.get((g,f),0),r)
    for f in FF: v=[d[g,f] for g in GR if (g,f) in d];print(f,'平均',round(sum(v)/len(v),1),'≥95%:',sum(x>=95 for x in v),'<50%:',sum(x<50 for x in v),'/',len(v),flush=True)
    for g in GR: print(g,[round(d.get((g,f),-1)) for f in FF])
