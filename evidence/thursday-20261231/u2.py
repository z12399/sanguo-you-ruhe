"""u2.py：法正 5★ 對早場複製王隊的影響；5★ 時的順序與兵法備案"""
exec(open('E:/sanguo-you-ruhe/outputs/th31/lib31.py',encoding='utf8').read())
def main_():
    i0=int(ARG[0]);t='1003'
    j=find('法正4 藍瞳!');c=k(j);F5=89990001;cards[F5]=dict(cards[j],card=dict(c,stars=5,hp=0.,attack=0.))
    A=T31('花曼5/60 豪氣／田豐1／周泰5 斬殺5／王悅4 豪氣／左慈5 幻化!／糜氏3');L=[]
    for f in (j,F5):
        for s,g in (('鼓舞',4),('術鏡',4),('骨刺',5),('雷暴',5)): L.append(([f]+A,SIDN[s],g))
    for h in ('宋朝5 豪氣','高順5/60 還魂','黃忠5/60','王平5 補刀','馬岱5/60 城衛','張星彩4 還魂','關索5 假死3','鮑三娘4 緩速','王桃4 神速','廖化5/70 還魂','魏延5/60','張飛5/60','關銀屏4','夏侯涓4 多重5','孔融4','華佗5/60 豪氣'):
        L.append(([find(h)]+A,SIDN['鼓舞'],4))
    L.append((A[:1]+[F5]+A[1:],SIDN['鼓舞'],4))
    L=[x for x in L if cost(x[0])<=166];R=rank(f'u2{i0}',t,L,128,920_000_000+i0*128)
    json.dump([['5★法正' if r[1][0]==F5 else full(r[1][0]),r[2],r[3],isb(t,r[1][0]),list(r[4])] for r in R],open(OUT31+f'u2-{i0}.json','w',encoding='utf8'),ensure_ascii=False)
main_()
