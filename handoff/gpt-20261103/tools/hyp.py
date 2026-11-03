"""Paired hypothesis test: python hyp.py <boss> <out> <json {name:[genes]}>; first entry is the base."""
import sys, json
sys.path.insert(0, 'src')
sys.stdout.reconfigure(encoding='utf-8')
from sanguo._guild_boss.search import Search, split_gene, catalog
from sanguo._guild_boss.ladder import stats, paired, is_real

import os
SEEDS = list(range(int(os.environ.get('HYP_START', 2000)), int(os.environ.get('HYP_START', 2000)) + int(os.environ.get('HYP_N', 15))))
SPECIAL = {153, 155, 164}
FORCE = ['3']
LEGION = .35  # inferred from 1.50 - 3 hits*5%; additive form is an assumption

def hits(s, lineup):
    cards = s.cards
    total = 0
    for g in lineup:
        i = s.info(g)['id']
        total += (cards[i].get('shili') == FORCE[0]) + (i in SPECIAL)
    return total

if __name__ == '__main__':
    boss, out, spec = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3], encoding='utf-8'))
    path = {'1015': 'outputs/search-1015-run001/scenario-size8.json', '1100': 'outputs/search-1100-run001/scenario-size8.json', '1101': 'models/guild-boss1101-mainline-growth-scenario-v1.json'}.get(boss, f'models/boss-rotation-special{boss}-scenario-20261102-v2.json')
    s = Search(path, out, processes=6, max_size=8, log=lambda *r: None)
    s.cards = catalog()[0]
    rate = {'1000': .05, '1010': .08, '1001': .05, '1011': .08}.get(boss, 0)
    if boss in ('1001', '1011'):
        SPECIAL.clear(); SPECIAL.update({159, 172, 183, 186}); FORCE[0] = '0'
    lines = {k: tuple(v) for k, v in spec.items()}
    for k, l in lines.items():
        if not s.valid(l):
            print('INVALID', k, l, sum(s.info(g)['cost'] for g in l))
    good = {k: l for k, l in lines.items() if s.valid(l)}
    s.evaluate('hyp', list(good.values()), SEEDS)
    base = next(iter(good.values()))
    for k, l in good.items():
        st = stats(s.scores[l], s.rounds[l]); v = paired(s.scores[base], s.scores[l])
        h = hits(s, l); mult = 1 + LEGION + h * rate
        base_h = 1 + LEGION + hits(s, base) * rate
        print(k, 'mean', st['mean'], 'p10', st['p10'], 'min', st['min'], 'max', st['max'], 'reach', st['reach_round40_rate'], 'end', st['mean_end_round'],
              '| vs', v['mean'], '+-', v['half_width'], 'real' if is_real(v) else 'noise', 'wins', sum(s.scores[l][x] > s.scores[base][x] for x in SEEDS),
              '| cost', sum(s.info(g)['cost'] for g in l), 'hits', h, 'score', round(st['mean'] * mult / 100), 'vsBaseScore%', round((st['mean'] * mult) / (s.mean(base) * base_h) * 100 - 100, 1), s.errors.get(l, ''))
    s.stream.close(); s.pool.close(); s.pool.join()
