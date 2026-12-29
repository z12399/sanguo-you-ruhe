import json,glob
R={};bad=0
for f in glob.glob('outputs/phone-native/inv/e2-*.txt'):
    s=open(f,encoding='utf-8').read().strip().splitlines()
    if s and s[-1][0]=='{': o=json.loads(s[-1]);R.setdefault(o['卡'],[]).append(o)
    else: bad+=1
med=lambda v:sorted(v)[len(v)//2]
for k,v in R.items():
    f=[o['首次上場內部回合中位'] for o in v];on=[o for o in v if o['首次上場內部回合中位'] is not None]
    e=[(a['敵方場上總血 前→後'],a['上場當回合敵方場上卡 前→後']) for a in on]
    print(k,'場',len(v),'沒上場',len(v)-len(on),'首次(內部回合)中位',med([x for x in f if x]),'範圍',min(x for x in f if x),max(x for x in f if x),'第一次上場時于吉在場',sum(o['于吉在場'][0] for o in on),'/',len(on),'平均上場次數',round(sum(o['每場上場次數'] for o in v)/len(v),2),'當回合敵血 平均前後',[round(sum(x[0][i] for x in e)/len(e)) for i in (0,1)],'敵卡',[round(sum(x[1][i] for x in e)/len(e),1) for i in (0,1)])
print('未完成',bad)
