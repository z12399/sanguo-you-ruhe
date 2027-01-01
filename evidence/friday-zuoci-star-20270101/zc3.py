"""zc1.py 場景：週五左慈 1～5★ 血咒4 Lv1 與其他等級，同種子比較；鞠義用現在的 70 級"""
exec(open('E:/sanguo-you-ruhe/outputs/bw28/core.py',encoding='utf8').read())
import pickle,copy
def _cp(c,**kw):
    c=copy.copy(c);c.update(kw);return c
t=ARG[0];n=int(ARG[1]);start=int(ARG[2])
_ww=json.load(open(OUTD+('sw-fin04.json' if t=='1004' else 'sw-fin14.json'),encoding='utf8'))[0]
a=[x[0] for x in _ww['team']];cards[224]['card'].update(level=70,hp=0.,attack=0.)

import shutil,pathlib as _pl
def team(x):
    return [y[0] for y in json.load(open(OUTD+f'sw-{x}.json',encoding='utf8'))[0]['team']]
TE={'早隊':(team('fin04'),8,5),'晚隊':(team('fin14'),8,3)}
# 1014 範本改一項
def var(name,src,rep):
    d=_pl.Path(f'E:/sanguo-you-ruhe/outputs/bw28/tpl/{name}')
    s0=_pl.Path('E:/sanguo-you-ruhe/'+SC[src][0]);
    if d.exists(): shutil.rmtree(d)
    shutil.copytree(s0,d);f=d/'cases.tsv';x=f.read_text(encoding='utf8')
    for p_,q_ in rep: assert p_ in x,(name,p_);x=x.replace(p_,q_)
    f.write_text(x,encoding='utf8',newline='');return f'outputs/bw28/tpl/{name}'
R_=[('\t2213\t6758\t','\t2213\t6763\t'),('"inscription":2213,"rune":6758','"inscription":2213,"rune":6763')]
I_=[('\t2213\t','\t2248\t'),('"inscription":2213','"inscription":2248')]
S_=[('"strategy":{"uid":0,"id":15','"strategy":{"uid":0,"id":14')]
E_={'晚場原樣':SC['1014'][0],'晚場符文改劍魂':var('r','1014',R_),'晚場銘文改白虎':var('i','1014',I_),'晚場兵法改繳械':var('s','1014',S_),'早場原樣':SC['1004'][0]}
_tp=SC['1014']
for en,pth in E_.items():
    for tn,(A_,sd,g_) in TE.items():
        SC['1014']=(pth,)+tuple(_tp[1:]);v=sim(f'zc3_{list(E_).index(en)}_{tn=="晚隊"}_{start}_{n}','1014',[A_],n,start,sd,g_)[0];z=sorted(v)
        print(f'{en} {tn} 平均傷害 {statistics.mean(v)/1e4:.0f} 萬 中位 {z[len(z)//2]/1e4:.0f} 萬',flush=True)
