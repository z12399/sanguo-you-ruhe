"""trs.py 場景 sw名 名次 種子…：摘要：左慈死亡回合、我方魔孫堅首次出現、最多隻數、終局淨扣"""
_src=open('E:/sanguo-you-ruhe/outputs/bw28/trc.py',encoding='utf8').read().split("if __name__=='__main__':\n  print")[0];exec(_src)
for sd in map(int,ARG[3:]):
    sn,_=trace(t,a,sd,w['sid'],w['gate']);first=None;mx=0;ev=[];boss=5e8;lz=[];pre=False;tl={}
    for x in sn:
        u=x['turn_internal']/2;F=x['players']['down']['field'];n=sum(c['card_id']==598 for c in F);mx=max(mx,n);tl[u]=n
        z=any(c['card_id']==64 for c in F)
        if z!=pre: lz.append(('+' if z else '-')+str(u));pre=z
        for c in x['players']['up']['field']:
            if c['card_id']==598: boss=c['hp']
    ch=[];p=0
    for u,n in sorted(tl.items()):
        if n!=p: ch.append(f'{u}:{n}');p=n
    print(sd,'淨扣',round((5e8-boss)/1e4),'結束',sn[-1]['turn_internal']/2,'左慈',lz[:8],'我方魔孫堅隻數',ch,flush=True)
