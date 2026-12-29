"""A 卡以下（含 A）模式：假設對手七種隊型 × 三個練度，我方依連動鏈排隊；兵法一起比。
我方寫法同 guild_instance.team：'~70' 表示要先升到 70 級，'+銘文' 表示要換銘文，'^4' 表示要升星。"""
import sys, pickle
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'pvp-20261228'))
from opp import *

RARE_OK = lambda c: int(G.CARD[c['id']].get('Rare')) <= 3
TIERS = {'A': (70, 76), 'B': (80, 80), 'C': (90, 90)}
# 假設對手：滿星、六階為主。隊型依設定檔的將緣與技能排，不是真實玩家。
FOE = {
    '泛用控場': ([('盧植', '幻化'), ('陳武', '神速'), ('鮑三娘', '斬殺5'), ('曹衝', '藍瞳'), ('華雄', '豪氣'), ('凌統', '神速'), ('漢獻帝', '天罡'), ('張讓', '還魂')], '鼓舞', 3),
    '群雄毒陣': ([('漢獻帝', '神速'), ('盧植', '幻化'), ('張讓', '命運'), ('趙忠', '還魂'), ('張寶', '悟法'), ('陳武', '神速'), ('鮑三娘', '悟法'), ('凌統', '明王')], '復生', 3),
    '魏國成長': ([('曹衝', '藍瞳'), ('于禁', '悟法'), ('曹真', '豪氣'), ('鍾會', '悟法'), ('王元姬', '神速'), ('夏侯霸', '明王'), ('夏侯淵', '劍心'), ('蔡瑁', '麒麟')], '復生', 4),
    '物理爆發': ([('陳武', '神速'), ('夏侯霸', '麒麟'), ('凌統', '明王'), ('王悅', '麒麟'), ('華雄', '豪氣'), ('潘鳳', '明王'), ('關銀屏', '橫掃5'), ('鮑三娘', '緩速')], '鼓舞', 3),
    '吳國弱點': ([('陳武', '神速'), ('凌統', '明王'), ('蔣欽', '明王'), ('步練師', '悟法'), ('張昭', '神速'), ('諸葛瑾', '命運'), ('程普', '麒麟'), ('孫魯班', '明王')], '鼓舞', 3),
    '召喚站場': ([('馬良', '悟法'), ('曹真', '虎符'), ('步練師', '虎符'), ('馬雲祿', '明王'), ('劉封', '明王'), ('陳武', '神速'), ('鮑三娘', '緩速'), ('張讓', '群魂')], '復生', 3),
    '蜀國續航': ([('王桃', '悟法'), ('夏侯涓', '悟法'), ('王悅', '麒麟'), ('鮑三娘', '悟法'), ('張星彩', '明王'), ('關銀屏', '豪氣'), ('曹衝', '紅瞳'), ('陳武', '神速')], '援兵', 3),
    '同隊鏡像': ([('曹真', '推拿5'), ('曹衝', '藍瞳'), ('于禁', '悟法'), ('鍾會', '豪氣'), ('張讓', '命運'), ('陳武', '神速'), ('鮑三娘', '悟法'), ('王悅', '豪氣')], '雷暴', 3),
}


def foes(tiers='ABC', only=None):
    return {(t, k): squad(*(lambda f: (f[0],))(v), *TIERS[t], v[1], v[2]) for t in tiers for k, v in FOE.items() if not only or k in only}


def side(team, s, g):
    a = mine(team, s, g)
    bad = [G.NAME[c['id']] for c in a['cards'] if not RARE_OK(c)]
    assert not bad, bad
    return a


def go(teams, strs, n, seed0, tag, tiers='ABC', mode='arena', show=30, only=None):
    F = foes(tiers, only); J, K = [], []
    for nm, t in teams.items():
        for s, g in strs:
            a = side(t, s, g)
            for k, u in F.items():
                J.append((a, u, mode)); K.append((nm, s, g, k))
    print(len(J) * n, '場', flush=True)
    R = run(J, n, seed0, tag, procs=6)
    S = {}
    for k, r in zip(K, R):
        S.setdefault(k[:3], {})[k[3]] = r['win'] / n * 100
    pickle.dump(S, open(WORK / (tag + '.pkl'), 'wb'))
    ks = list(FOE) if not only else list(only)
    print('總  ' + ' '.join(tiers) + '｜' + ' '.join(ks))
    for k, d in sorted(S.items(), key=lambda x: -sum(x[1].values()))[:show]:
        av = lambda f: sum(v for q, v in d.items() if f(q)) / max(1, sum(1 for q in d if f(q)))
        print('%4.0f %s｜%s %s %s%d' % (av(lambda q: 1), ' '.join('%4.0f' % av(lambda q: q[0] == t) for t in tiers),
              ' '.join('%4.0f' % av(lambda q: q[1] == x) for x in ks), k[0], k[1], k[2]))
    return S
