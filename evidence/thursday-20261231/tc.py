"""tc.py 場景 每N回合 種子,… '隊伍|兵法|起始' … ：精簡追蹤"""
exec(open('E:/sanguo-you-ruhe/outputs/th31/tr31.py',encoding='utf8').read().split('\nif __name__==')[0])
def h_(v): return f'{v/1e8:.2f}億' if v>=1e7 else f'{v/1e4:.1f}'
def sh(p,side): return ' '.join(f"{TG.name(c['card_id'])[-2:]}{h_(c['hp'])}/{c['attack']}" for c in p[side]['field'])
def tcomp(t,a,sid,g,sd,ev,out=print):
    H,S_,last=tr(t,a,sd,sid,g,None,99,out=lambda *x:None)
    boss=5e8;pb=5e8
    for h in H:
        u=(h['turn_internal']+1)//2;p=h['players'];
        if u<4: continue
        ups=[c for c in p['up']['field'] if c['card_id']==597]
        if ups: boss=min(boss,min(c['hp'] for c in ups))
        if u%ev==0 or u>=99:
            out(f"R{u}{'我' if p is None or h['current_side']=='down' else '敵'}後 牆{p['down']['wall_hp']} {sh(p,'down')}｜手 {'、'.join(TG.name(c['card_id']) for c in p['down']['hand']+p['down']['deck'])}｜墓 {len(p['down']['grave'])} ‖ {' '.join(str(c['attack']) for c in p['up']['field'])}")
    tot=sum(x[1] for x in S_.values());out(f'  ★總 {tot/1e4:.1f}萬 結束R{(last["turn_internal"]+1)//2} 最低敵血差{(5e8-boss)/1e4:.0f}：'+'｜'.join(f'{k_} {n}次 {v/1e4:.1f}' for k_,(n,v) in sorted(S_.items(),key=lambda x:-x[1][1])[:12]))
if __name__=='__main__':
    t,ev,seeds=ARG[0],int(ARG[1]),[int(x) for x in ARG[2].split(',')]
    for L in ARG[3:]:
        line,sn,g=L.split('|');a=T31(line);print('##',' '.join(full(i) for i in a),sn,g,'統率',cost(a),'x%.2f'%mult(t,a),'合法' if ok(t,a) else '不合法',flush=True)
        for sd in seeds: print(' -種子',sd);tcomp(t,a,SIDN[sn],int(g),sd,ev);sys.stdout.flush()
