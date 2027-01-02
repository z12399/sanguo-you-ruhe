"""軍團第 6 關、週六／週日邪神：現用隊只換兵法（四種水晶兵法 Lv60 × 第 3～6 回合起）"""
import sys,os,json,time,statistics as st
os.chdir('E:/sanguo-you-ruhe');os.environ['SG_ROSTER']='E:/sanguo-you-ruhe/outputs/th31/ro/evidence/roster-20270102/cards.json'
sys.path[:0]=['outputs/th31','outputs/ev28','outputs/th31/w0102'];from yld import yield_phone
which=sys.argv[1];X={12:'修葺',13:'禁言',14:'繳械',15:'封印'};F=f'outputs/th31/w0102/misc-{which}.json';O=[]
def save(nm,d,hp): O.append(dict(name=nm,n=len(d),mean=st.mean(d),p10=sorted(d)[len(d)//10],kill=sum(x>=hp for x in d)/len(d)));json.dump(O,open(F,'w',encoding='utf8'),ensure_ascii=False)
if which=='g6':
    import gi_main as M
    M.STRATEGY.update(X);M.SID.update({v:k for k,v in X.items()})
    B='王越 重生5／辛憲英 自愈5／陳武 神速／孫匡 傳送／龐德 幻化／宋朝 豪氣／甄姬 悟法／南華 豪氣';V=[('復生',4)]+[(s,g) for s in X.values() for g in(3,4,5,6)]
    for a in range(0,len(V),4):
        yield_phone()
        for (s,g),r in zip(V[a:a+4],M.run('hhbq'+str(time.time_ns())[-9:],[(f'{s}{g}','g6',B,s,g) for s,g in V[a:a+4]],192,770000000,jobs=3,quiet=True)): save(f'{s}{g}',r['damage'],r['hp'])
else:
    import ev as E
    E.SID.update({v:k for k,v in X.items()})
    w=dict(sat='六',sun='日')[which]
    B=dict(sat=['曹沖 天罡','張郃 神速','宋朝 豪氣','文鴛 推拿5','王越 重生5','南華 豪氣 *1'],sun=['王平 麒麟!','法正 藍瞳!','諸葛恪 鬥魂!','魯肅 蜀緣!','陸抗 悟法!','甘寧 冥陣 @60','太史享 *3 @60','孫權 豪氣 @60'])[which];V=[dict(sat=('復生',3),sun=('淨化',3))[which]]+[(s,g) for s in X.values() for g in(3,4,5,6)]
    for a in range(0,len(V),4):
        yield_phone()
        for (s,g),z in zip(V[a:a+4],E.run(w,[(f'{s}{g}',B,(s,g)) for s,g in V[a:a+4]],32,780000000,j=3)): assert z[2],z[3];save(f'{s}{g}',z[2],500_000_000)
b=O[0]['mean'];print('##',which,f"現用 {O[0]['name']} {b/1e4:.0f}萬 擊殺{O[0]['kill']:.0%}",' '.join(f"{o['name']}:{100*(o['mean']/b-1):+.0f}%/{o['kill']:.0%}" for o in O[1:]),flush=True)
