"""手機結果彙整（含王淨扣血）：python summarize_net.py <匯出目錄> [對照] [--hp 王原始生命]

net＝這場王起始生命−max(終局生命,0)，dip＝起始生命−最低生命。起始生命逐場從 cases.tsv 讀；
--hp 只在要手動覆寫時用。王被打死的場次照算（淨扣＝起始生命），不丟掉；沒有結果的場次另列。"""
import os
import statistics as st
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import phone_rows  # noqa: E402

args = sys.argv[1:]
override = None
if '--hp' in args:
    i = args.index('--hp'); override = int(args[i + 1]); del args[i:i + 2]
d = args[0]; ctrl = args[1] if len(args) > 1 else None
sys.stdout.reconfigure(encoding='utf-8')
rows, problems = phone_rows.load(d, override)
by = {}
for r in rows:
    if r['net'] is None:
        continue
    by.setdefault(r['variant'], {})[r['seed']] = r
starts = sorted({r['start_hp'] for r in rows})
print('王起始生命：' + '、'.join(f'{x:,}' for x in starts) + ('（--hp 覆寫）' if override is not None else '（逐場讀 cases.tsv）'))
base = by.get(ctrl, {})
out = []
for v, s in by.items():
    net = sorted(a['net'] for a in s.values()); n = len(net)
    row = dict(v=v, n=n, net=st.mean(net), p10=net[n // 10], med=net[n // 2], gross=st.mean(a['gross'] for a in s.values()),
               dip=st.mean(a['dip'] for a in s.values() if a['dip'] is not None) if any(a['dip'] is not None for a in s.values()) else 0,
               end=st.mean(a['ui_round'] for a in s.values()), pos=sum(x > 0 for x in net) / n,
               kill=sum(a['killed'] for a in s.values()) / n)
    if base and v != ctrl:
        dd = [s[k]['net'] - base[k]['net'] for k in s if k in base]
        row['diff'] = st.mean(dd); row['ci'] = 1.96 * st.stdev(dd) / len(dd) ** .5 if len(dd) > 1 else 0
    out.append(row)
out.sort(key=lambda r: r['net'], reverse=True)
print(f"{'變體':<28}{'n':>5}{'淨扣平均':>12}{'淨P10':>11}{'淨中位':>11}{'有淨扣':>7}{'毛扣平均':>11}{'最深':>11}{'結束':>6}{'擊殺':>6}  對照差")
for r in out:
    dd = f"{r['diff']:+,.0f} ±{r['ci']:,.0f}" if 'diff' in r else ''
    print(f"{r['v']:<28}{r['n']:>5}{r['net']:>12,.0f}{r['p10']:>11,}{r['med']:>11,}{r['pos']:>7.0%}{r['gross']:>11,.0f}{r['dip']:>11,.0f}{r['end']:>6.1f}{r['kill']:>6.0%}  {dd}")
flagged = {v: {k: c for k, c in p.items() if c} for v, p in problems.items()}
flagged = {v: p for v, p in flagged.items() if p}
if flagged:
    print('注意：以下場次沒有計入或毛扣未驗（missing／error 沒結果；no_hp 無終局生命；lethal_unverified 只影響毛扣）')
    for v, p in flagged.items():
        print('  ', v, p)
