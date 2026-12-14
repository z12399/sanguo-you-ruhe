"""第 84 關（花*關索，上陣女性卡 8 張）：四份攻略用自己的亂數帶重跑（對帳），並另跑隨機種子勝率。"""
import json, sys
mode = sys.argv[1]  # tape | rand
V = {}
for i in (1, 2, 3, 4):
    s = json.load(open(f'E:/sanguo-you-ruhe-local/private/tower84-r{i}.json', encoding='utf-8'))['state']
    d = s['players']['down']
    v = {'lineup': ['card82'], 'down_cards': [dict(c['card'], skin=0) for c in d['cards']], 'player_wall': d['initial_wall_hp'],
         'player_level': 76, 'sid': d['strategy']['id'], 'lvl': d['strategy']['level'], 'gate': d['strategy_round_gate']}
    if mode == 'tape':
        v['tape'] = s['random']['tape']
    V[f'r{i}'] = v
seeds = [1] if mode == 'tape' else list(range(120000, 120000 + int(sys.argv[3])))
json.dump({'floor': 84, 'seeds': seeds, 'player_wall': 45000, 'enemy_gate': 5, 'variants': V},
          open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False)
print(len(V), len(seeds))
