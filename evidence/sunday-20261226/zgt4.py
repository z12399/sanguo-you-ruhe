"""逐回合列出我方回合對王與虎豹騎的每一下傷害，對照各格攻擊。用法 zgt4.py 隊 回合…"""
_s=open('E:/sanguo-you-ruhe/outputs/claude-hh1224/zgt2.py',encoding='utf8').read();exec(_s.split("    n,t=TM[sys.argv[1]]")[0].replace("if __name__=='__main__':","if 1:"))
n,t=TM[sys.argv[1]];want=set(map(int,sys.argv[2:]));sn=start(bt,cold,t,120000001);print('==',n)
while not sn['battle_end']:
    pre=sn['players'];m,k_=len(bt.damage_entries),len(bt.skill_emissions);sn=bt.step();ui=(sn['turn_internal']+1)//2
    if ui in want and len(bt.damage_entries)>m:
        ix={x['native_instance']:f"{'敵' if s=='up' else '我'}{i+1}{T.name(x['card_id'])}" for s in('up','down') for i,x in enumerate(pre[s]['field'])}
        d=[(ix.get(x['target_instance']),x['requested_signed32']) for x in bt.damage_entries[m:]]
        print(f"R{ui} t{sn['turn_internal']} p{sn['phase']} 我方攻擊",[(T.name(x['card_id']),round(x['attack'])) for x in pre['down']['field']],'\n    技能',[f"{T.name(x['source_card_id'])}:{T.skill(x['skill_id'])}" for x in bt.skill_emissions[k_:]],'\n    傷害',d[:24])
