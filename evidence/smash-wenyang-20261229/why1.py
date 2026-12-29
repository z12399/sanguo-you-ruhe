"""董襲 vs 文鴦：同隊同種子。gid 為字串＝敵方豪氣/天罡銘文拿掉"""
import sys,json;sys.path.insert(0,'outputs/phone-native/inv')
from eng import *
if __name__=='__main__':
    Z=json.load(open('outputs/phone-native/inv/six6d.json',encoding='utf-8'))['基準']
    D,W=find('董襲','神速'),find('文鴦','七殺');J=[];L=[]
    for g,v in Z.items():
        t,s,w=v['j'][:3];names=[G.NAME[cid(k)] for k in t]
        if '于吉' not in names or '董襲' not in names or '文鴦' in names: continue
        rest=[k for k in t if k!=D]
        wt=[W if k==D else k for k in t]
        if cost(wt)>166: print('超統率',g,cost(wt));continue
        for tag,tt in (('董襲',t),('文鴦',wt),('都不帶',rest)):
            for gid in (int(g),str(g)): J.append((tt,s,w,gid,180));L.append((g,tag,isinstance(gid,str)))
    R=sim(J,200,771000);O={}
    for l,r in zip(L,R): O.setdefault(l[0],{})[l[1]+('_無抗' if l[2] else '')]=r
    json.dump(O,open('outputs/phone-native/inv/why1.json','w',encoding='utf-8'),ensure_ascii=False)
    K=['董襲','文鴦','都不帶','董襲_無抗','文鴦_無抗','都不帶_無抗'];print('敵陣',*K)
    for g,o in O.items(): print(g,*[o[k] for k in K])
    print('平均',*[round(sum(o[k] for o in O.values())/len(O),1) for k in K])
