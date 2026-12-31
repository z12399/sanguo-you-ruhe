"""u3.py i：晚場複製王隊的敏感度：升星、換銘文、換兵法、調順序"""
exec(open('E:/sanguo-you-ruhe/outputs/th31/lib31.py',encoding='utf8').read())
def main_():
    i0=int(ARG[0]);t='1013';F,E,T,H,M,Z,Q=T31('法正4 藍瞳!／辛憲英3／田豐1／夏侯涓4 天罡／王悅4 豪氣／左慈5 幻化!／糜氏3');n=[0];lab={}
    def up(j,**kw): n[0]+=1;x=89990000+n[0];cards[x]=dict(cards[j],card=dict(k(j),hp=0.,attack=0.,**kw));return x
    base=[F,E,T,H,M,Z,Q];L=[]
    def add(name,a,s='鼓舞',g=4):
        lab[(tuple(a),SIDN[s],g)]=name;L.append((a,SIDN[s],g))
    add('原隊',base)
    for st in (4,5): add(f'辛憲英{st}★',[F,up(E,stars=st)]+base[2:])
    add('法正5★',[up(F,stars=5)]+base[1:]);add('王悅 神農!',base[:4]+[find('王悅4 神農!'),Z,Q]);add('王悅 推拿5',base[:4]+[find('王悅4 推拿5'),Z,Q]);add('夏侯涓 多重5',[F,E,T,find('夏侯涓4 多重5'),M,Z,Q])
    add('4、5 對調',[F,E,T,M,H,Z,Q]);add('3、4 對調',[F,E,H,T,M,Z,Q]);add('1、2 對調',[E,F,T,H,M,Z,Q]);add('不帶糜氏',base[:6]);add('左慈1★ 推拿5',base[:5]+[find('左慈1/70 推拿5'),Q])
    for s,g in (('術鏡',4),('骨刺',5),('雷暴',5),('鼓舞',3),('鼓舞',6),('石膚',4),('淨化',5),('破魔',3)): add(f'{s}{g}',base,s,g)
    R=rank(f'u3{i0}',t,L,128,995_000_000+i0*128)
    json.dump([[lab[(tuple(r[1]),r[2],r[3])],list(r[4])] for r in R],open(OUT31+f'u3-{i0}.json','w',encoding='utf8'),ensure_ascii=False)
main_()
