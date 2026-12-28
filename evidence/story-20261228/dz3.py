"""魔董卓簡單（Story 198）手機模擬：打魔王、邪神傷害最高的現有隊，能打掉 5 億裡的多少。python dz3.py 每隊場數"""
import os; os.environ['PROCS']='2'
from nh import *
n=int(sys.argv[1]) if len(sys.argv)>1 else 32; import nh; nh.FIELDS=[0,500000000,500000000,80]
hyp('WPQ',223,inscription=next(i for i in rare if SK.get(i)=='麒麟!')); hyp('NHF',210,inscription=2284,evolve=6); hyp('SBD',188,inscription=next(i for i in rare if SK.get(i)=='补刀'))
def stage(level=130):
    r=json.loads(json.dumps(raw(K))); u=r['playerinfoup']; t=u['card'][0]
    u['card']=[dict(t,id=500,level=200,stars=5,inscription=0,rune=0,skin=0)]
    u['level']=level; u['name']='tower-198-1'; u['strategy']['id']=1; u['strategy']['level']=60
    k=[k for k,v in u.items() if v==999999]; assert len(k)==1,(k,{a:b for a,b in u.items() if a!='card'}); u[k[0]]=9999999
    return r
RAW['198_1']=stage()
B=[('宋朝吞噬六卡',[183,58,188,143,189,210]),('宋朝吞噬六卡（南華飛軍、宋朝補刀，要花資源）',[183,58,'SBD',143,189,'NHF']),
 ('宋朝輪流餵',[188,226,39,211,191,254,152,213]),('宋朝輪流餵二',[188,39,226,213,94,191,211,230]),
 ('王平麒麟!隊',['WPQ',160,215,151,202,52,54]),('童淵左慈藍瞳曹沖',[145,213,115,211,229,175,42,67]),('董白隊',[94,193,192,215,202,258]),('南華真人那隊',[226,145,213,224,187,298,211,229])]
if __name__=='__main__':
    V=[];N=[]
    for m,a in B:
        for s in (8,1,3,5,7,11): V.append((a,s,3)); N.append(m)
    run('dz3',"198_1",V,975000000,n); st_,n,R=load('dz3'); out=[]
    print(R[0][1][0])
    for (v,rs),m in zip(R,N):
        d=[5e8-max(0,x['primary_hp_end']) for x in rs]; out.append(dict(team=m,cards=[desc(x) for x in v[0]],strategy=v[1],battles=n,mean=statistics.mean(d),best=max(d),rounds=statistics.mean(x['ui_round'] for x in rs),wins=sum(x['primary_hp_end']<=0 for x in rs)))
    Path('evidence/story-20261228/dongzhuo.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')
    for m,_ in B:
        o=max((x for x in out if x['team']==m),key=lambda x:x['mean']); print('%s 兵%d 平均%.1f萬 最高%.1f萬(%.2f%%) 回%.1f 勝%d/%d'%(m,o['strategy'],o['mean']/1e4,o['best']/1e4,o['best']/5e6,o['rounds'],o['wins'],n))
