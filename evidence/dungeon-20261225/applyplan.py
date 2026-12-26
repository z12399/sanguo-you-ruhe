"""把 assign.py（try 模式）找到的一整套改動套到最新的 plan.json 上：用完整模擬比較，真的比較省才寫入，plan.py 會自動接手。
用法：python applyplan.py <assign 的輸出檔>（讀「換 N 樣：卡[新←舊] …」那一行）"""
import json, re, shutil, sys, time
import rogsim as R, plan, plansearch, assign, climb

if __name__ == '__main__':
    x = [y for y in open(sys.argv[1], encoding='utf-8') if '最好：' in y and '換' in y][-1]; ch = {n: i for n, i, _ in re.findall(r'(\S+?)\[([^\[\]←]*)←([^\[\]]*)\]', x.split('樣：')[1])}; t0 = time.time(); say = assign.say
    s = plansearch.load(); a0 = dict(s.a); m = assign.Meter(); G = assign.gather(s, m); T = [(l, t, sid) for l, v in G.items() for _, (t, sid) in v]; base = assign.real(s, a0, T); old = s.cur(); j = assign.real(s, {**a0, **{n: i for n, i in ch.items() if n in a0}}, T); new = s.cur()
    say('完整模擬：現在的計畫 %.2f → 套用後 %.2f 次；' % (base, j) + ' '.join('%s %.0f→%.0f' % (plan.name(l), 100 * old[l][0], 100 * new[l][0]) for l in sorted(new, key=lambda l: new[l][0]) if l in old and (new[l][0] < .9 or abs(new[l][0] - old[l][0]) > .04)))
    if j < base - .1:
        shutil.copy(plan.F, plan.F.with_name('plan-before-assign.json')); N = s.need(); bad = [x for x in N if x[0] == '銘' and x[3] < plan.LI]
        for x in bad: s.a[x[2]] = s.now.get(x[2], '')
        s.J0 = json.load(open(plan.F, encoding='utf-8')).get('J0', base); s.refresh(); s.log.append('assign %.1f→%.1f' % (base, j)); s.save([x for x in N if x not in bad]); s.save(keep=s.keeps()); say('寫入 plan.json：%.2f 次，缺 %d 樣：' % (s.J(s.cur(), s.a), len(N) - len(bad)) + '、'.join('%s %.2f' % ('＋' + x[1] if x[0] == '卡' else '%s[%s]' % (x[2], x[1]), x[3]) for x in N[:24] if x not in bad))
    say('%.0f 秒' % (time.time() - t0))
