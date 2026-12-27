"""拿這週某一關的真實持牌重排一次，比較當時的勝率。隊庫從空的開始（最壞情況）。用法：python foetest.py <關數> [找幾秒]"""
import sys
import rogsim as R, names as N, know, picks, replay
s = int(sys.argv[1]); secs = float(sys.argv[2]) if len(sys.argv) > 2 else 40; K = know.Know(); K.F = R.WORK / ('know-foe%d.json' % s); K.T.clear(); K.eff.clear()
own, dep, e = replay.at(s); prev = [(c, own.get(c, '')) for c in dep['deck']]
for x in replay.LOG:
    if x['stage'] == s and 'opts' in x:
        if 'cards' in x: [own.setdefault(c, '') for c in x['cards']]
        elif x.get('to'): own[x['to']] = x['ins']
f = next(x for x in replay.LOG if x['stage'] == s and 'deck' in x); print('第 %d 關 %s（%d）：當時 %.1f%%（%d 張卡）' % (s, N.foe(f['lid']), f['lid'], 100 * f['p'], len(own)), flush=True)
r = replay.go('foe', '', picks.FOE_STEPS, lambda j: picks.lineup(j, K, own, s, f['lid'], prev, secs)); b = r['best']
print('   %.1f%% 兵法%s 統%d/%d %s' % (100 * b['p'], N.SID[b['sid']], b['cost'], r['cap'], '、'.join(N.ci(*x) for x in b['team']))); print('  ', r['why'])
