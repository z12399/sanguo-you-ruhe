"""e7.py：週二早南華推拿版，手機端指定手操回合清單。UI 第 r 回合＝內部 2r-1"""
exec(open('E:/sanguo-you-ruhe/outputs/bw28/mg.py',encoding='utf8').read())
n=int(ARG[0]);b,_,_,_=current('1001');nh2=pick2('南華','推拿5');h=b[:3]+[nh2]+b[4:]
RS0=RUN_SRC
def man(tag,a,rs,off=1):
    global RUN_SRC
    TS=[2*r-off for r in rs];RUN_SRC=RS0.replace("['id']=SIDL[j][0];",f"['id']=SIDL[j][0];raw['turnofstrategy']={TS};");assert 'turnofstrategy' in RUN_SRC
    r=multi(tag+'_'.join(map(str,TS)),'1001',[(a,8,3)],n,484_000_000)[0];RUN_SRC=RS0;return r
c=multi('e7c','1001',[(b,3,4)],n,484_000_000)[0];print('自動 石膚4',pr(c,c,n))
print('推拿 復生31自動近似',pr(multi('e7g','1001',[(h,8,31)],n,484_000_000)[0],c,n));print('推拿 不放',pr(multi('e7n','1001',[(h,3,60)],n,484_000_000)[0],c,n),flush=True)
E8=[4,8,12,16,20,24,28]
for nm_,rs in (('只31',[31]),('你的表 …28,31,34,39',E8+[31,34,39]),('…31,35,39',E8+[31,35,39]),('31,34,39',[31,34,39]),('只到31',E8+[31]),('31,34,37,40',[31,34,37,40]),('錯按29,32',[29,32])):
    print(nm_,pr(man('e7m',h,rs),c,n),flush=True)
