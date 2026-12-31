"""自動測試：照遊戲規則隨機出題，透過網頁同一套介面從開局走到第 N 關（全部照助手的建議做，勝敗照手機算出來的勝率抽）。
用法：python selfplay.py <埠> <走到第幾關> [每次計算最多等幾秒] [keep] [real] [think=12]。只用在測試版的埠（8778），會清掉那邊的進度。
keep＝從那邊現在的進度接著走；real＝每一場另外用沒用過的亂數打 640 場當「真正的勝率」，勝敗照它抽，順便看助手報的勝率準不準（要設 SG_WORK，紀錄在 WORK/selfplay.jsonl）；
wait＝第 51 關起「用得到的銘文」還沒列好時最多等幾秒，不給就直接點五個重算；both＝照清單選之前，另外用五個重算一次來比（只看，不照做）；
think＝每次選和每次打之前停幾秒，像真人在點選和打關，背景規劃才有時間先算，量出來的等待時間才像實際。"""
import json, random, sys, time, urllib.request
PORT, END = int(sys.argv[1]), int(sys.argv[2]); LIM = float(sys.argv[3]) if len(sys.argv) > 3 else 60; THINK = next((float(a[6:]) for a in sys.argv if a.startswith('think=')), 0); WAIT = next((int(a[5:]) for a in sys.argv if a.startswith('wait=')), 0); BOTH = 'both' in sys.argv; assert PORT != 8777
B = 'http://127.0.0.1:%d/api/' % PORT


def call(p, d=None):
    r = urllib.request.Request(B + p, json.dumps(d).encode() if d is not None else None, {'Content-Type': 'application/json'} if d is not None else {})
    try: return json.loads(urllib.request.urlopen(r, timeout=60).read())
    except urllib.error.HTTPError as e: raise SystemExit('%s %s → %s' % (p, d, e.read().decode()))


def wait(lim=LIM):
    t = time.time(); s = call('state')
    while s['job'] and s['job']['state'] == 'run':
        if s['job']['secs'] > lim and not s['job']['stopping'] and not s['phone'].get('hard'): call('do', dict(act='stop'))      # 手機在充電保護時不算時間、也不按「不等了」，充好電它會自己接著算
        time.sleep(.7); s = call('state')
    if s['job'] and s['job']['state'] == 'error': raise SystemExit('計算出錯：' + s['job']['error'])
    return s, time.time() - t


def truth(s):
    """這一隊真正的勝率：另外一批亂數，不受「挑分數最高的」影響。"""
    t = s['team']; r = R.run([(tuple(know.enc((c, i)) for c, i in t['team']), t['sid'], 0, s['stage'], s['foe'])], 640, seed0=3000 + random.randrange(1000), tag='sp')[0]; return r['win'] / r['n']


def calib(L):
    n = len(L); a, b = sum(x['p'] for x in L) / n, sum(x['q'] for x in L) / n; print('助手報的平均 %.2f%%、另外打的平均 %.2f%%（%d 關）；差最多的：' % (100 * a, 100 * b, n), '、'.join('第%d關 %.0f→%.0f%%' % (x['stage'], 100 * x['p'], 100 * x['q']) for x in sorted(L, key=lambda x: x['q'] - x['p'])[:5]), flush=True)


if __name__ == '__main__':
    sys.path.insert(0, 'engine'); REAL = 'real' in sys.argv; Q = []
    if REAL: import rogsim as R, know
    s = call('state'); T = {}; say = lambda *a: print(time.strftime('%H:%M:%S'), *a, flush=True); names = call('boot'); nm = lambda c: names['cards'][c]['t']
    if s['job'] and s['job']['state'] == 'run': call('do', dict(act='stop')); wait()
    if 'keep' not in sys.argv: s = call('do', dict(act='new'))
    while s['stage'] <= END:
        ph = s['phase']; t0 = time.time()
        if ph in ('open20', 'card', 'ins'):
            time.sleep(THINK); o = s['opts'] or call('practice')['opts']; s = call('state'); q = s.get('scan'); n_ = 0
            while ph == 'ins' and q and q['left'] and n_ < WAIT: time.sleep(1); n_ += 1; s = call('state'); q = s.get('scan')      # 照人的做法：清單還沒好就等一下
            if ph == 'ins' and q and not q['left']:             # 第 51 關起：由上往下找，第一個出現在五個裡的就裝；都沒有就不選
                x = next((x for x in q['rows'] if x[0] in o), None); T.setdefault('看清單', []).append(n_)
                if BOTH: s = call('do', dict(act='opts', opts=o)); s = call('do', dict(act='calc')); s, t = wait(LIM); r = s['rec']; b = r['rows'][0]; g = {y['ins']: y['gain'] for y in r['rows']}; say('  重算：%s（%.0f 秒）；清單挑的在重算裡是 %.2f' % ('、'.join('%s→%s %.2f' % (y['ins'], y['to'] and nm(y['to']), y['gain']) for y in r['rows'][:3]), t, g[x[0]] if x else 0))
                if x: say('第%d關前 銘文 照清單 %s → %s，少用 %.2f（清單 %d 個、等了 %d 秒%s）' % (s['stage'], x[0], nm(x[1]), x[2], len(q['rows']), n_, '；還在算 ' + '、'.join(map(nm, q['wait'])) if q['wait'] else '')); s = call('do', dict(act='takeins', ins=x[0], to=x[1]))
                else: say('第%d關前 銘文 清單 %d 個都沒出現，不選（等了 %d 秒%s）' % (s['stage'], len(q['rows']), n_, '；還在算 ' + '、'.join(map(nm, q['wait'])) if q['wait'] else '')); s = call('do', dict(act='noins'))
                continue
            s = call('do', dict(act='opts', opts=o)); s = call('do', dict(act='calc')); s, t = wait(200 if ph == 'open20' else LIM); r = s['rec']; b = r['rows'][0]; T.setdefault(ph, []).append(t)
            if ph == 'ins' and r.get('skip'): T.setdefault('不選', []).append(t); say('第%d關前 銘文 不選（最好的 %s → %s 只少用 %.2f），平均 %.1f%%（%.0f 秒）' % (s['stage'], b['ins'], b['to'] and nm(b['to']), b['gain'], 100 * r['avg'], t)); s = call('do', dict(act='noins'))
            elif ph == 'ins': say('第%d關前 銘文 %s → %s，少用 %.2f，平均 %.1f%%（%.0f 秒）' % (s['stage'], b['ins'], b['to'] and nm(b['to']), b['gain'], 100 * r['avg'], t)); s = call('do', dict(act='takeins', ins=b['ins'], to=b['to']))
            else: say('第%d關前 選卡 %s（%.0f 秒）%s%s' % (s['stage'], '、'.join(map(nm, b['cards'])), t, '眼前 %.2f 後段 %.2f 擠卡池 %.2f 接下來10關 %.1f%%；不擠會拿 %s；' % (b['near'], b['late'], b['pool'], 100 * b['sure'], '、'.join(map(nm, b['plain']))) if ph == 'card' else '', b.get('why', '')[:200])); s = call('do', dict(act='take8' if ph == 'open20' else 'takecards', cards=b['cards']))
        elif ph == 'foe':
            l = call('practice')['lid']; s = call('do', dict(act='foe', lid=l)); s, t = wait(); T.setdefault('foe', []).append(t); say('第%d關 %s %.1f%% 兵法%s 統%d/%d（%.0f 秒）' % (s['stage'], nm(names['foes'][str(l)]['name']), 100 * s['team']['p'], names['sid'][str(s['team']['sid'])], s['team']['cost'], s['cap'], t))
        elif ph == 'fight':
            time.sleep(THINK); v = s.get('adv')
            if v and v['do'] == 'refresh' and s['left']['refresh']: say('  建議刷新（這隊 %.0f%%）' % (100 * s['team']['p'])); s = call('do', dict(act='refresh')); continue
            q = truth(s) if REAL else s['team']['p']; w = random.random() < q
            if REAL:
                Q.append(dict(t=time.strftime('%H:%M:%S'), stage=s['stage'], lid=s['foe'], p=s['team']['p'], q=round(q, 4), win=w, left=s['left'], team=s['team']['team'], sid=s['team']['sid'])); open(R.WORK / 'selfplay.jsonl', 'a', encoding='utf-8').write(json.dumps(Q[-1], ensure_ascii=False) + '\n')
                if s['stage'] % 20 == 0: calib(Q)
            s = call('do', dict(act='win' if w else 'lose'))
        elif ph == 'lost':                                      # 輸了只能重置，刷新救不了
            if not s['left']['reset']: say('重置用完了，停在第 %d 關' % s['stage']); break
            say('  輸了（這隊 %.0f%%），按重置' % (100 * s['team']['p'])); s = call('do', dict(act='reset'))
    if Q: calib(Q)
    say('到第 %d 關；剩重置 %d、刷新 %d；各種計算平均秒數 %s' % (s['stage'], s['left']['reset'], s['left']['refresh'], {k: round(sum(v) / len(v)) for k, v in T.items()}))
