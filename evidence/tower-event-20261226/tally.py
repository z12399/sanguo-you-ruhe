# 12/26 掃塔活動 10 輪實掃紀錄（人工讀結算截圖）與平常塔期望值。python tally.py [TowerInfo.xml CardBaseInfo.xml]
import json, sys, collections, os, re
import xml.etree.ElementTree as E
sys.stdout.reconfigure(encoding='utf8')
# (輪, 樓層數, 道具[元寶,混沌,銅禮券,綠,藍,紫,金], 橘框魂, 紫框魂, 是否剛好滿 20 格＝後面可能還有)
R=[
(1,81,[22,5,31,1,1,1,0],'文鴦*2 賈詡 張飛 韓當 董卓 黃忠 王異 董襲','張寶*4 黃月英 黃蓋 陳武 蔣欽 劉封 孔融 孫魯班 鐘會 馬雲祿 王桃 張星彩 關銀屏 鮑三娘 王元姬',0),
(2,83,[20,2,36,1,0,0,0],'馬騰*2 廖化 魏延 孟優 朵思大王*2 姜維 祝融*2 文鴦 花曼 甄姬 公孫瓚 周泰*2 孟獲 孫尚香*2 甘寧 趙雲','',1),
(3,83,[26,1,30,0,0,0,0],'陸抗 陳宮 孫堅 曹丕 呂蒙 關索 華佗 周瑜 張飛*2 關羽 張遼','鐘會 曹真 蔣欽 袁術 潘鳳 顏良',1),
(4,49,[12,2,21,1,0,0,1],'典韋 高順 魏延 兀突骨 董卓 張角 貂蟬 孫策 孫權 趙雲 王異','曹真 蔣欽 馬雲祿 張昭',1),
(4,34,[11,1,13,0,0,0,0],'孟優 魯肅 呂蒙 兀突骨 周泰','陳武 曹真 馬雲祿 劉封 王桃 張寶 凌統 張星彩*2',0),
(5,46,[10,1,20,0,0,0,0],'馬騰 姜維 許褚 小喬 甘寧 孫策 黃忠 趙雲 張郃','鐘會 曹真 張昭 漢獻帝 張讓 夏侯涓*2 鮑三娘',0),
(5,37,[14,1,17,0,0,0,0],'馬岱 司馬徽 孟優 姜維 文鴦 周泰 張角 小喬 孫權 諸葛亮','凌統 黃月英 夏侯惇',0),
(6,43,[14,1,14,0,0,0,0],'曹丕 兀突骨 孟獲 關羽 司馬懿 王異 張郃','鐘會 孔融*2 潘鳳*2 諸葛瑾 黃蓋 夏侯涓 張星彩',0),
(6,40,[10,3,19,0,0,0,0],'陳到 嚴顏 賈詡 姜維 太史慈 張飛 關羽','曹真*2 孔融 關銀屏 于禁',0),
(7,40,[13,2,13,0,0,0,0],'陸抗 司馬徽 魏延 嚴顏 祝融 花曼 張角 孫權 蔡文姬','王雙 曹真 馬雲祿 王桃 張讓 程普',0),
(7,43,[13,4,14,0,0,0,0],'陳到 董襲 祝融 郭嘉 曹操','鐘會 蔣欽 張昭 顏良 諸葛瑾 黃月英',0),
(8,37,[14,0,11,1,0,1,0],'陸抗 司馬徽 孟優 姜維 兀突骨 樂進 袁紹 王異','鐘會 張昭 張讓 夏侯涓 夏侯惇',0),
(8,46,[16,0,22,0,0,0,0],'司馬徽 魏延 孟優 賈詡 祝融 陸遜 周瑜 諸葛亮 張郃','曹真 劉封 張讓*2 盧植 張星彩 夏侯惇',0),
(9,44,[14,2,14,1,0,0,0],'許褚 呂蒙 甘寧 黃忠 張飛','孔融 潘鳳 盧植*4 夏侯涓 張星彩 夏侯淵',0),
(9,39,[11,1,11,0,0,0,0],'徐庶 孫堅 姜維 祝融 許褚*2 陸遜 甄姬 孟獲 董卓 華佗 小喬 張飛 張遼','潘鳳 步練師 凌統 于禁',1),
(10,41,[13,1,18,0,1,0,1],'徐庶 廖化 魏延 兀突骨 甘寧 孫策 龐統 趙雲','張昭*2 盧植 步練師 程普 夏侯涓 黃月英 夏侯淵',1),
(10,42,[13,3,16,0,0,0,0],'廖化 陸遜 兀突骨 文鴦 孟獲 貂蟬 黃忠','鐘會 蔣欽 王桃 張寶 孫魯班 程普 黃蓋 凌統 于禁',0),
]
I=['元寶','混沌','銅禮券','進階綠丹','進階藍丹','進階紫丹','進階金丹']
def P(s):
    c=collections.Counter()
    for w in s.split():
        n,_,k=w.partition('*'); c[n]+=int(k or 1)
    return c
O,U,T=collections.Counter(),collections.Counter(),[0]*7
for r in R:
    T=[a+b for a,b in zip(T,r[2])]; O+=P(r[3]); U+=P(r[4])
    print('第%d輪 %d層 道具%d 橘%d 紫%d 合計%d%s'%(r[0],r[1],sum(r[2]),sum(P(r[3]).values()),sum(P(r[4]).values()),sum(r[2])+sum(P(r[3]).values())+sum(P(r[4]).values()),' 滿格' if r[5] else ''))
F=sum(r[1] for r in R)
print('總層數',F,dict(zip(I,T))); print('橘',sum(O.values()),len(O),O.most_common()); print('紫',sum(U.values()),len(U),U.most_common())
c=[r for r in R if not r[5]]; cf=sum(r[1] for r in c)
print('未滿格樣本',cf,'層 橘/83層 %.1f 紫/83層 %.1f'%(83*sum(sum(P(r[3]).values()) for r in c)/cf,83*sum(sum(P(r[4]).values()) for r in c)/cf))
if len(sys.argv)>2:
    N={a:(b,q) for a,b,q in re.findall(r'<Card ID="(\d+)"[^>]*? Name="([^"]*)"[^>]*? Rare="(\d)"',open(sys.argv[2],encoding='utf8').read())}
    t=collections.Counter()
    for l in E.parse(sys.argv[1]).getroot().iter('Level'):
        if int(l.get('Floor'))<84:
            for x in l.find('Reward'):
                k=x.tag+(x.get('type') or '')+('R'+N[x.get('id')][1] if x.tag=='CardPiece' else '')
                t[k]+=10*float(x.get('rate') or 10000)/10000*float(x.get('value') or 1)
    print('平常塔 10 輪期望',{k:round(v,1) for k,v in t.items()})
json.dump({'floors':F,'items':dict(zip(I,T)),'orange':O,'purple':U},open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'tally.json'),'w',encoding='utf8'),ensure_ascii=False,indent=1)
