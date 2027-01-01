exec(open('E:/sanguo-you-ruhe/outputs/bw28/core.py',encoding='utf8').read())
_ww=json.load(open(OUTD+'sw-fin14.json',encoding='utf8'))[0];a=[x[0] for x in _ww['team']];cards[224]['card'].update(level=70,hp=0.,attack=0.)
q=next(j for j,i in enumerate(a) if '王越' in full(i));V=[('原隊',a,8,3),('拿掉王越',a[:q]+a[q+1:],8,3)]
R=sim('zc5','1014',[a,a[:q]+a[q+1:]],2048,650000000,8,3);m=mult('1014',a)
for nme,v in zip(('原隊','拿掉王越'),R): print(nme,f'{statistics.mean(v)*m/100:.0f}分 中位 {statistics.median(v)*m/100:.0f}',flush=True)
v=sim('zc5b','1014',[a],2048,650000000,1,3)[0];print('兵法換成雷暴',f'{statistics.mean(v)*m/100:.0f}分 中位 {statistics.median(v)*m/100:.0f}')
