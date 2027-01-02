exec(open('E:/sanguo-you-ruhe/outputs/ev0102/own.py',encoding='utf8').read())
import itertools as I
L='左慈 幻化!';W='王平 補刀';J='甄姬 悟法!';V=[]
for c in '張寧 伏皇后 曹植 關平 戲志才 張溫 曹嬰 關興 張仲景 孟達 辛憲英 程昱 黃承彥'.split():
    for o in '陳宮 大喬 司馬徽 諸葛恪 陸遜 司馬懿 南華 張寧 戲志才 張仲景 周泰'.split():
        if o==c: continue
        ex={'陳宮':'陳宮 祝福4 @60','大喬':'大喬 推拿3 @60','諸葛恪':'諸葛恪 鬥魂!'}.get(o,o)
        for T in([L,W,J,c,ex],[L,W,c,J,ex],[L,c,W,J,ex]):
            V.append((c+'｜'+' '.join(T),T,('援兵',5)))
R=[x for x in run('六',V,10,550000000) if x[2]];R.sort(key=lambda x:-st.mean(x[2]));seen=set()
for x in R:
    c=x[0].split('｜')[0]
    if c not in seen: seen.add(c);print(round(st.mean(x[2])/1e4),x[0],flush=True)
