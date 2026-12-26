"""追蹤指定隊伍（不必在隊庫裡）。用法：<venv>/python.exe -X utf8 trace_team.py <關數> <敵陣> <種子[,種子]> "<卡[銘文]、卡…>" <兵法編號> [回合範圍]"""
import re, sys
import rogsim as R, trace_live as L
if __name__ == '__main__':
    T, l = int(sys.argv[1]), int(sys.argv[2]); team = [(m[0], m[1]) for m in (re.match(r'([^\[]+)(?:\[(.*)\])?$', x).groups('') for x in sys.argv[4].split('、'))]; sid = int(sys.argv[5]); lo, hi = map(int, sys.argv[6].split('-')) if len(sys.argv) > 6 else (1, 99)
    D = R.deck(team); print(R.ROG[l].get('name'), l, '第%d關' % T, R.show(D), '兵法', sid, '敵', R.show(R.enemy_versions(l)[int(sys.argv[3].split(',')[0]) % len(R.enemy_versions(l))]))
    for s in map(int, sys.argv[3].split(',')): L.show(L.fight(D, sid, T, l, s, s % len(R.enemy_versions(l))), lo, hi)
