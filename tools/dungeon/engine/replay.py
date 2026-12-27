"""拿這週（2026-12-25 起）的紀錄當考題：還原第 s 關當時的持牌和候選，看助手怎麼選。用法：python replay.py ins|cards|foe <關數> [關數…]"""
import json, sys, time
import rogsim as R, names as N, job, know, picks
LOG = json.load(open('E:/sanguo-you-ruhe/outputs/phone-native/rog/run.json', encoding='utf-8'))['log']


def at(stage, what='ins'):
    """打第 stage 關、做選擇之前的持牌。回傳 (own, 上一場的隊, 那次的紀錄)。"""
    own = {}; dep = None
    for e in LOG:
        if e['stage'] > stage: break
        if e['stage'] == stage and ('opts' in e): return own, dep, e
        if 'cards' in e:
            for c in e['cards']: own.setdefault(c, '')
        elif 'ins' in e and 'opts' in e:
            if e.get('to'): own[e['to']] = e['ins']
        elif 'deck' in e: dep = e; [own.setdefault(c, '') for c in e['deck']]
        if e['stage'] == stage and 'deck' in e: return own, dep, e
    return own, dep, None


def go(kind, title, steps, fn):
    j = job.Job(kind, title, steps); t = job.start(j, fn); last = ''
    while t.is_alive():
        v = j.view(); s = '%3d%% %d/%d %s｜%s' % (v['pct'], v['step'], v['steps'], v['name'], v['best'])
        if s[5:] != last[5:]: print('   ', s, '（%d 秒）' % v['secs'], flush=True); last = s
        time.sleep(1)
    v = j.view(); print('   ', v['state'], v['secs'], '秒', v['fights'] // 1000, '千場', v['error']); return v['result']


if __name__ == '__main__':
    K = know.Know(); K.F = R.WORK / 'know-test.json'; K.reset()
    for s in map(int, sys.argv[2:]):
        own, dep, e = at(s); prev = [(c, own.get(c, '')) for c in dep['deck']] if dep else None
        if sys.argv[1] == 'ins' and 'ins' in e:
            print('第 %d 關前：%d 張卡，候選 %s｜當時選 %s 給 %s' % (s, len(own), '、'.join(map(N.i, e['opts'])), N.i(e['ins']), N.c(e['to'])), flush=True); r = go('ins', '', picks.INS_STEPS, lambda j: picks.pick_ins(j, K, own, e['opts'], s, dep['deck'] if dep else ()))
            for x in r['rows']: print('  ', N.i(x['ins']), '→', N.c(x['to'] or '-'), x['gain'], '備選', [(N.c(c), g) for c, g in x.get('alt', [])])
            print('  ', r['rows'][0]['why'], '｜平均', r['avg'])
        elif sys.argv[1] == 'cards' and 'cards' in e:
            print('第 %d 關前：%d 張卡，候選 %s｜當時選 %s' % (s, len(own), '、'.join(map(N.c, e['opts'])), '、'.join(map(N.c, e['cards']))), flush=True); r = go('cards%d' % len(e['cards']), '', picks.CARD_STEPS, lambda j: picks.pick_cards(j, K, own, e['opts'], s, len(e['cards'])))
            for x in r['rows'][:5]: print('  ', '、'.join(map(N.c, x['cards'])), x['gain'], '（眼前 %.2f、後段 %.2f）' % (x['near'], x['late']))
            print('  ', r['rows'][0]['why'], '｜平均', r['avg']); print('   單張', [(N.c(x['card']), x['near'], x['late']) for x in r['solo']])
        if sys.argv[1] == 'foe' or 'both' in sys.argv:
            f = next(x for x in LOG if x['stage'] == s and 'deck' in x); own = {**own, **({f2: '' for f2 in f['deck'] if f2 not in own})}
            for x in LOG:
                if x['stage'] == s and 'opts' in x:
                    if 'cards' in x: [own.setdefault(c, '') for c in x['cards']]
                    elif x.get('to'): own[x['to']] = x['ins']
            print('第 %d 關 %s：當時 %.1f%%' % (s, N.foe(f['lid']), 100 * f['p']), flush=True); r = go('foe', '', picks.FOE_STEPS, lambda j: picks.lineup(j, K, own, s, f['lid'], prev)); b = r['best']
            print('   %.1f%% 兵法%s 統%d/%d %s' % (100 * b['p'], N.SID[b['sid']], b['cost'], r['cap'], '、'.join(N.ci(*x) for x in b['team']))); print('  ', r['why'])
    K.save(True)
