# 複驗：全新種子 4,096 場；兵法起始 3～6 回合對照 1,024 場
from lib import *
F=[('176_3',[59,174,86,103,109,229,122,211],11),('176_3',[59,174,86,103,109,211,229,122],11),('173_3',[69,143,220,119,111,277,175,211],5),('173_3',[94,220,119,111,277,175,211,69],5),('190_2',[206,145,150,187,52,152,109,229],0)]
for i,(k,b,s) in enumerate(F):
    if s:
        run('g2_%d'%i,k,[(b,s,g) for g in (3,4,5,6)],48000000+i*10000,1024); o=summary('g2_%d'%i,show=False); g=max(o,key=lambda r:r['wins'])['gate']
        print(k,'起始回合',[(r['gate'],round(100*r['rate'],1)) for r in o])
    else: g=0
    run('v2_%d'%i,k,[(b,s,g)],49000000+i*10000,4096); r=summary('v2_%d'%i,show=False)[0]
    print('%s %.1f%%±%.1f 勝%d/4096 達標%d 兵%d起%d 統%d 平均%.1f場 九成%s場 | %s'%(k,100*r['rate'],100*r['ci'],r['anywin'],r['wins'],s,g,cost(b),1/r['rate'],need90(r['rate']),team(b)),flush=True)
