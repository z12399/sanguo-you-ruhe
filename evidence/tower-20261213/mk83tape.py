"""對帳：用攻略回放自己的亂數帶重跑該場（實戰皆為勝），看模擬是否也判勝。"""
import json, sys
V = {}
for fl, files in ((83, (1, 2, 3, 4)), (82, (1,))):
    for i in files:
        s = json.load(open(f'E:/sanguo-you-ruhe-local/private/tower{fl}-r{i}.json', encoding='utf-8'))['state']
        d = s['players']['down']
        V[f'{fl}-r{i}'] = {'lineup': ['card82'], 'down_cards': [dict(c['card'], skin=0) for c in d['cards']], 'player_wall': d['initial_wall_hp'],
                           'player_level': 76, 'sid': d['strategy']['id'], 'lvl': d['strategy']['level'], 'gate': d['strategy_round_gate'], 'tape': s['random']['tape'], 'floor': fl}
for fl in (83, 82):
    json.dump({'floor': fl, 'seeds': [1], 'player_wall': 45000, 'enemy_gate': 5, 'variants': {k: x for k, x in V.items() if x['floor'] == fl}},
              open(f'evidence/tower-20261213/vtape{fl}.json', 'w', encoding='utf-8'), ensure_ascii=False)
print({k: (len(x['tape']), x['sid'], x['gate'], x['player_wall']) for k, x in V.items()})
