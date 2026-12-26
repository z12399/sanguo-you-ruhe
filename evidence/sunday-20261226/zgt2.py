"""比較幾隊：第 1／2 格普攻打到誰、虎豹騎陣亡回合、擊寡回合、傷害來源"""
exec(open('E:/sanguo-you-ruhe/outputs/claude-hh1224/zgt.py',encoding='utf8').read())
import collections as C_
R=json.load(open('evidence/roster-20261225/cards.json',encoding='utf8'))['cards']
def c(n,ins=None,**q):
    z=[x['card'] for x in R if x['tw']==n and (ins is None or x['ins_tw']==ins) and all(x['card'][a]==v for a,v in q.items())];assert z,(n,ins);z.sort(key=lambda x:(-x['stars'],-x['level']));return dict(z[0])
WP=c('王平');S1=c('孫尚香','明王!');ZK=c('諸葛恪');LS=c('魯肅','多重5');L2=c('魯肅','蜀緣!');LK=c('陸抗','悟法!');ZG=c('諸葛果');FZ=dict(c('法正'),stars=5);PAD=[c('甘寧',level=60),c('太史享'),c('孫權',level=60)]
bt=T.engine();cold=bt.checkpoint();o=bt.oracle;SRC=[]
def hk(m,pc,size,ctx): SRC.append(m.reg_read(o.regs.UC_ARM64_REG_X2))
o.uc.hook_add(o.uc_api.UC_HOOK_CODE,hk,begin=o.BASE+0x9DD05C,end=o.BASE+0x9DD05C)
def tr(t,seed,show=False,sid=11,gate=3):
    SRC.clear();sn=start(bt,cold,t,seed,sid,gate);who={};hit=C_.defaultdict(lambda:C_.defaultdict(C_.Counter));dmg=C_.Counter();dead={};slot={};atk={};cnt={};my={}
    while not sn['battle_end']:
        for s in('down','up'):
            for z in('deck','hand','field','grave'):
                for x in sn['players'][s][z]: who[x['native_instance']]=(s,T.name(x['card_id']),x['card_id'])
        ui=(sn['turn_internal']+1)//2;F=sn['players']['up']['field'];slot[ui]=[T.name(x['card_id'])[0:3] for x in F]
        cnt[ui]=sum(1 for x in F if x['card_id']==587)
        for x in sn['players']['down']['field']: atk[T.name(x['card_id']),ui]=x['attack']
        for x in sn['players']['down']['grave']: my.setdefault(T.name(x['card_id']),ui)
        pre={s:sn['players'][s]['field'] for s in('up','down')}
        m,k_=len(bt.damage_entries),len(bt.skill_emissions);sn=bt.step();new=bt.damage_entries[m:];sk=bt.skill_emissions[k_:];ui=(sn['turn_internal']+1)//2
        for j,x in enumerate(new):
            g=who.get(x['target_instance']);q=SRC[m+j];v=min(max(x['requested_signed32'],0),max(x['hp_before'],0))
            if q:
                cf,so=o.read64(q+0x30),o.read64(q+0x38);s_=who.get(hex(so));lab=T.skill(o.read32(cf+0x48)) if cf else '?'
            else:
                pos=next(((sd,i) for sd in('up','down') for i,y in enumerate(pre[sd]) if y['native_instance']==x['target_instance']),None);s_=None;lab='普攻'
                if pos:
                    ot=pre['down' if pos[0]=='up' else 'up'];s_=who.get(ot[pos[1]]['native_instance']) if pos[1]<len(ot) else None
            if not s_ or not g: s_=s_ or ('?','?',0)
            tgt={586:'王',587:'虎'}.get(g[2],'我') if g else '?'
            dmg[s_[1],lab,tgt]+=v
            if lab=='普攻' and tgt!='我': hit[s_[1]][tgt]['24回合前' if ui<=24 else '之後']+=v
    p=sn['players'];b=next((x['hp'] for x in p['up']['field'] if x['card_id']==586),0)
    return dict(dmg=131274920-b,hit=hit,cnt=cnt,slot=slot,atk=atk,my=my,src=dmg)
if __name__=='__main__':
    TM={'a':('王平1 孫尚香2',[WP,S1,ZK,LS,LK]+PAD),'b':('孫尚香1 王平2',[S1,WP,ZK,LS,LK]+PAD),'c':('王平1 諸葛果1★推拿2',[WP,ZG,ZK,L2,LK]+PAD),'d':('諸葛果1★推拿1 王平2',[ZG,WP,ZK,L2,LK]+PAD),
        'e':('諸葛果1★明王1 王平2',[dict(ZG,inscription=2258),WP,ZK,L2,LK]+PAD),'f':('王平1 諸葛果1★明王2',[WP,dict(ZG,inscription=2258),ZK,L2,LK]+PAD),'g':('王平1 法正5★2 魯蜀緣',[WP,FZ,ZK,L2,LK]+PAD),'i':('王平1 法正4★2 魯蜀緣',[WP,dict(FZ,stars=4),ZK,L2,LK]+PAD),'j':('王平1 法正4★2 魯多重',[WP,dict(FZ,stars=4),ZK,LS,LK]+PAD),'h':('王平1 法正5★2 魯多重',[WP,FZ,ZK,LS,LK]+PAD)}
    n,t=TM[sys.argv[1]];X=[tr(t,120000000+i) for i in range(int(sys.argv[2]))];N=len(X)
    f=lambda r,k:next((u for u in sorted(r['cnt']) if u>9 and r['cnt'][u]<=k),41)
    print(f"== {n}（{N} 場）王傷 {[round(r['dmg']/1e4) for r in X]} 平均 {sum(r['dmg'] for r in X)/N/1e4:.0f}萬")
    print('  虎豹騎剩 3/2/1/0 隻的回合（平均）',[round(sum(f(r,k) for r in X)/N,1) for k in(3,2,1,0)],'我方陣亡',[r['my'] for r in X if r['my']])
    S_=C_.Counter();[S_.update(r['src']) for r in X]
    for g in('虎','王'): print('  打',g,'：',[(f'{k[0]}・{k[1]}',f'{v/N/1e4:.1f}萬') for k,v in S_.most_common() if k[2]==g][:9])
    print('  我方扣血來源',[(f'{k[0]}・{k[1]}',f'{v/N/1e4:.1f}萬') for k,v in S_.most_common() if k[2]=='我'][:6])
    for w in dict.fromkeys(T.name(x['id']) for x in t[:5]): print('  ',w,'攻擊',[(u,round(sum(r['atk'].get((w,u),0) for r in X)/N)) for u in(10,16,22,28,34,40)])
