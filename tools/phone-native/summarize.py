"""彙整手機結果：python summarize.py <匯出目錄> [對照變體] [--sort net|mean|p10|early]

有王終局生命時（新版 sgrun）預設以淨扣排序，並與毛扣並列；舊結果沒有終局生命時退回毛扣。
淨扣定義見 phone_rows.py。錯誤、致死未驗的場次在最後一欄計數。"""
import os
import statistics as st
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import phone_rows  # noqa: E402

d = sys.argv[1]; ctrl = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith('--') else None
sortkey = None
if '--sort' in sys.argv:
    sortkey = sys.argv[sys.argv.index('--sort') + 1]
sys.stdout.reconfigure(encoding='utf-8')
rows, problems = phone_rows.load(d)
has_net = bool(rows) and all(r['net'] is not None for r in rows)
key = 'net' if has_net else 'gross'
sortkey = sortkey or ('net' if has_net else 'mean')
by = {}
for r in rows:
    if r['lethal_unverified'] and not has_net:
        continue  # 毛扣未驗且沒有淨扣可用：不計入，下面列為錯誤
    by.setdefault(r['variant'], {})[r['seed']] = r
base = by.get(ctrl, {})
out = []
for v, s in by.items():
    x = sorted(a[key] for a in s.values()); e = [a['ui_round'] for a in s.values()]; n = len(x)
    row = dict(v=v, n=n, mean=st.mean(x), net=st.mean(x), p10=x[n // 10], p25=x[n // 4], med=x[n // 2], end=st.mean(e),
               early=sum(b <= 24 for b in e) / n, gross=st.mean(a['gross'] for a in s.values()),
               bad=sum(problems[v].values()) - problems[v]['no_hp'])
    if base and v != ctrl:
        dd = [s[k][key] - base[k][key] for k in s if k in base]
        row['diff'] = st.mean(dd); row['ci'] = 1.96 * st.stdev(dd) / len(dd) ** .5; row['win'] = sum(t > 0 for t in dd) / len(dd)
    out.append(row)
out.sort(key=lambda r: (-r['early'] if sortkey == 'early' else r[sortkey]), reverse=True)
label = '淨扣' if has_net else '毛扣'
print(f'評分：{label}' + ('' if has_net else '（舊結果沒有王終局生命；王會回血的關卡不可用）'))
print(f"{'變體':<22}{'n':>5}{label + '平均':>10}{'P10':>10}{'P25':>10}{'中位':>10}{'毛扣平均':>10}{'結束':>6}{'≤24崩':>7}  對照差")
for r in out:
    dd = f"{r['diff']:+,.0f} ±{r['ci']:,.0f} 勝{r['win']:.0%}" if 'diff' in r else ''
    print(f"{r['v']:<22}{r['n']:>5}{r['mean']:>10,.0f}{r['p10']:>10,}{r['p25']:>10,}{r['med']:>10,}{r['gross']:>10,.0f}{r['end']:>6.1f}{r['early']:>7.0%}  {dd}{'  錯誤' + str(r['bad']) if r['bad'] else ''}")
