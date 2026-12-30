"""s2.py：祝福4 隊崩盤場 vs 正常場逐回合追蹤（電腦端）"""
exec(open('E:/sanguo-you-ruhe/outputs/bw28/trc.py',encoding='utf8').read().split("t=ARG[0];w=json")[0])
import pickle,contextlib
from multiprocessing import Pool
exec(open('E:/sanguo-you-ruhe/outputs/bw28/conf_load.py',encoding='utf8').read()) if os.path.exists(OUTD+'conf_load.py') else None
L,V=pickle.load(open(OUTD+'s1.pkl','rb'));v=V[1];t='1002'
cards[298]['card'].update(level=80,hp=0.,attack=0.)
b,s,g,_=current(t);b=[298 if k(i)['id']==170 else i for i in b];q=next(j for j,i in enumerate(b) if '陳宮' in full(i));b[q]=hyp(b[q],insid[norm('祝福4')])
ex=[i for i,p in enumerate(v) if p*1.45/100<1e4];ok_=[i for i,p in enumerate(v) if p*1.45/100>45000]
pick=[('崩',i) for i in ex[:14]]+[('好',i) for i in ok_[:10]]
nn=lambda i:opencc.OpenCC('s2t').convert(CB[i].get('Name')) if i in CB else str(i)
def one(z):
    kd,i=z;sn,raw=trace(t,b,630_000_000+i,s,g);last={}
    for x in sn: last[x['turn_internal']]=x
    rows=[]
    for qq,x in sorted(last.items()):
        if qq%2: continue
        p=x['players'];rows.append((qq//2,[(c['card_id'],c['hp'],c['attack']) for c in p['down']['field']],[c['card_id'] for c in p['down']['grave']],p['down'].get('wall_hp'),[(c['card_id'],c['hp'],c['attack']) for c in p['up']['field']],len(p['down'].get('hand',[]))))
    return kd,i,v[i],rows
if __name__=='__main__':
    R=[]
    PO=Pool(3)
    for r in PO.imap_unordered(one,pick):
        R.append(r);kd,i,p,rows=r
        last=rows[-1];de={}
        for a_ in rows:
            for c in a_[2]: de.setdefault(c,a_[0])
        db=[(a_[0],c[2]) for a_ in rows for c in a_[1] if c[0]==153]
        up0=rows[-1][4];hp=next((c[1] for c in up0 if c[0]==37 or nn(c[0]).endswith('花曼')),None);print(kd,i,'追蹤花曼血',hp,'手機傷',int(p),f'{p*1.45/100:.0f}分 結束{last[0]} 陣亡',' '.join(f'{nn(c)}{r_}' for c,r_ in sorted(de.items(),key=lambda z:z[1])),'| 董白攻',[a for r_,a in db if r_ in(4,6,8,10,12,14,18)],'最後在場到',db[-1][0] if db else None,flush=True)
    pickle.dump(R,open(OUTD+'s2.pkl','wb'))
