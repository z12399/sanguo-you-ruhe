"""週日邪神：法正 5★ 重排。sd.py swap|sid|order|ins|ver 場數"""
import sys,os
ARG_=sys.argv[1:];sys.argv=['x','scan','4']
exec(open('E:/sanguo-you-ruhe/outputs/b27/w7.py',encoding='utf8').read().replace("if __name__=='__main__':","if False:"))
W,N=ARG_[0],int(ARG_[1]);t='1101';X,sid,gate,l=base(t);tpl=SC[t][0];OLD,B=X[0][1],X[1][1];F=B[1]
def line(v):
    s=sorted(v);n=len(s);return f'{statistics.mean(v)/1e4:.1f} 萬 P10 {s[n//10]/1e4:.0f} 低於500萬 {sum(x<5e6 for x in v)}/{n}'
def run(tag,G,start,s=None,g=None):
    s=s or sid;g=g or gate;SC[t]=(tpl,s,g,B);G=[x for x in G if valid(x[1])];bat();return [(n,a,v) for (n,a),(_,v,_) in zip(G,go(f'sd{tag}_{s}_{g}',t,[a for _,a in G],N,start))]
def pr(R,top=20,ref=0):
    b=R[ref][2];z=sorted(R,key=lambda r:-statistics.mean(r[2]))[:top]
    for n,a,v in [R[ref]]+z:
        d=[x-y for x,y in zip(v,b)];e=1.96*statistics.stdev(d)/len(d)**.5/1e4 if any(d) else 0;print('  ',line(v),f'對基準 {statistics.mean(d)/1e4:+.1f} ±{e:.1f}｜{n}',flush=True)
own=[i for i in cards if i<400]
if W=='swap':          # 第 2～6 格換成任何一張手上的卡（原銘文），另試每張卡加在各位置
    q0=[int(x) for x in ARG_[2].split(',')];G=[('基準：法正5★',B)];names=[t2s(nmi(i)) for i in B]
    for q in q0:
        for i in own:
            n=t2s(nmi(i))
            if n in names and names[q]!=n or i==B[q] or k(i)['stars']<1: continue
            G.append((f'第{q+1}格 {nmi(B[q])}→{lab(i)}',B[:q]+[i]+B[q+1:]))
    print('隊數',len(G),flush=True);pr(run('sw'+ARG_[2].replace(',',''),G,161_000_000),14)
if W=='sid':
    for s in SIDN.values():
        pass
    out=[]
    for n,s in SIDN.items():
        if not s or n in('封印','禁言','繳械','修葺','暈眩'): continue
        for g in(3,4,5): r=run('s',[('B',B)],162_000_000,s,g);out.append((statistics.mean(r[0][2]),n,g,line(r[0][2])))
    for x in sorted(out,reverse=True)[:12]: print('  ',x[1],f'第{x[2]}回合起',x[3],flush=True)
if W=='order':
    import itertools;G=[('基準',B)]
    for p in itertools.permutations(range(5)):
        a=[B[i] for i in p]+B[5:]
        if a!=B: G.append(('、'.join(nmi(i) for i in a[:5]),a))
    pr(run('o',G,163_000_000),10)
if W=='ins':          # 法正 5★ 換每種五、六、七階
    G=[('藍瞳!',B),('諸葛果1★隊',OLD)]
    for v in rare:
        if rare[v] in(5,6,7) and v not in conf[k(F)['id']] and v not in(2267,2268,2269,2272,2273): G.append((f'{S.get(v)} {rare[v]}階',[B[0],hyp(F,v,None)]+B[2:]))
    pr(run('i',G,164_000_000),24)
if W=='wp':           # 王平換每種五、六、七階（第 1 格是真正打到張遼的）
    G=[('補刀',B)]
    for v in rare:
        if rare[v] in(3,4,5,6,7,8) and v not in conf[k(B[0])['id']] and v not in(2267,2268,2269,2272,2273): G.append((f'{S.get(v)} {rare[v]}階',[hyp(B[0],v,None)]+B[1:]))
    pr(run('w',G,165_000_000),30)
if W=='ver':          # 新種子複驗
    nv=lambda n,c:next(v for v in rare if t2s(S.get(v) or '')==n and v not in conf[k(c)['id']])
    w_=lambda n:hyp(B[0],nv(n,B[0]),None);f_=lambda n:hyp(F,nv(n,F),None);T=lambda a,b:[a,b]+B[2:]
    G=[('法正5★藍瞳!（基準）',B),('諸葛果1★',OLD),('王平明王!',T(w_('明王!'),F)),('王平麒麟!',T(w_('麒麟!'),F)),('王平狂刺#',T(w_('狂刺#'),F)),('王平誓仇#',T(w_('誓仇#'),F)),('法正祝福!',T(B[0],f_('祝福!'))),('法正補刀',T(B[0],f_('补刀'))),('王平明王!＋法正祝福!',T(w_('明王!'),f_('祝福!'))),('王平麒麟!＋法正祝福!',T(w_('麒麟!'),f_('祝福!'))),('王平誓仇#＋法正合道#',T(w_('誓仇#'),f_('合道#'))),('諸葛果1★＋王平明王!',[w_('明王!')]+OLD[1:]),('諸葛果1★＋王平誓仇#',[w_('誓仇#')]+OLD[1:])]
    pr(run('v'+str(N),G,190_000_000),20)
if W in('kver','ksid','kord'):
    import itertools
    nv=lambda n,c:next(v for v in rare if t2s(S.get(v) or '')==n and v not in conf[k(c)['id']])
    KL=hyp(B[0],nv('麒麟!',B[0]),None);MW=hyp(B[0],nv('明王!',B[0]),None);F4=star(F,4) if k(F)['stars']!=4 else F;F4=next(i for i in own if t2s(nmi(i))=='法正' and k(i)['stars']==4)
    if W=='kver': G=[('法正5★＋王平補刀',B),('法正5★＋王平麒麟!',[KL]+B[1:]),('法正5★＋王平明王!',[MW]+B[1:]),('法正4★＋王平補刀',[B[0],F4]+B[2:]),('法正4★＋王平麒麟!',[KL,F4]+B[2:]),('諸葛果1★＋王平麒麟!',[KL]+OLD[1:]),('諸葛果1★＋王平補刀',OLD)];pr(run('kv',G,210_000_000),20)
    if W=='kord':
        C=[KL]+B[1:];G=[('基準',C)]+[('、'.join(nmi(i) for i in a[:5]),a) for a in ([C[i] for i in p]+C[5:] for p in itertools.permutations(range(5))) if a!=C];pr(run('ko',G,211_000_000),6)
    if W=='ksid':
        out=[]
        for n,s in SIDN.items():
            if not s or n in('封印','禁言','繳械','修葺','暈眩'): continue
            for g in(3,4,5): r=run('ks',[('K',[KL]+B[1:])],212_000_000,s,g);out.append((statistics.mean(r[0][2]),n,g,line(r[0][2])))
        for x in sorted(out,reverse=True)[:8]: print('  ',x[1],f'第{x[2]}回合起',x[3],flush=True)
