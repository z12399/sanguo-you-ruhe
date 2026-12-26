"""王平每回合血量：諸葛果明王第2（崩） vs 推拿第2 vs 明王第1。"""
_s=open('E:/sanguo-you-ruhe/outputs/claude-hh1224/zgt2.py',encoding='utf8').read();exec(_s.split("    n,t=TM[sys.argv[1]]")[0].replace("if __name__=='__main__':","if 1:"))
n,t=TM[sys.argv[1]];sn=start(bt,cold,t,120000001);h={};last={}
while not sn['battle_end']:
    sn=bt.step();ui=(sn['turn_internal']+1)//2
    for x in sn['players']['down']['field']: h[T.name(x['card_id']),ui]=(x['hp'],x['max_hp'])
print('==',n)
for w in('王平','諸葛果','諸葛恪','陸抗'): print('  ',w,' '.join(f"R{u}:{h[w,u][0]}/{h[w,u][1]}" if (w,u) in h else f'R{u}:陣亡' for u in range(14,41,3)))
