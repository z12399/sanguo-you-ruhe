exec(open('E:/sanguo-you-ruhe/outputs/ev0102/own.py',encoding='utf8').read())
N=lambda t:nz(t.split()[0])
import itertools as I
z=lambda s:[t2s(x) for x in s.split()]
BUF=z('貂蟬 呂布 大喬 陳宮 廖化 諸葛恪 司馬徽 田豐 曹仁 夏侯涓 周倉 陸遜 陸抗 孫權 劉備 陳武 魯肅');HE=z('甄姬 華佗 小喬 辛憲英 諸葛果 曹沖 盧植 孔融 王桃 孫尚香 魏延')
print('沒有',[x for x in BUF+HE if x not in OWN])
# 每張卡保留全部持有版本（不同銘文），先用每名最高等級的前 2 版
best=lambda n:sorted(OWN.get(n,[]),key=lambda t:-int(re.search(r'@(\d+)',t)[1]))[:2]
L='左慈 幻化!';W='王平 補刀';S=('援兵',5);V=[];seen=set()
for tri in I.combinations([x for x in BUF+HE if x in OWN],3):
    if not any(x in HE for x in tri): continue
    for c in I.product(*map(best,tri)):
        h=[x for x in c if N(x) in HE];b=[x for x in c if N(x) not in HE]
        for T in ([L,W,*h,*b],[L,h[0],W,*b,*h[1:]]):
            m=[mk(x) for x in T]
            if all(m) and sum(q[1] for q in m)<=166 and tuple(T) not in seen: seen.add(tuple(T));V.append(('',T,S))
k=int(sys.argv[1]);V=V[k::3];print(len(V),flush=True)
R=[]
for i in range(0,len(V),700): R+=run('六',V[i:i+700],6,500000000)
json.dump([[st.mean(x[2]),x[1],S] for x in R if x[2]],open(f'outputs/ev0102/core1-{k}.json','w',encoding='utf8'),ensure_ascii=False)
