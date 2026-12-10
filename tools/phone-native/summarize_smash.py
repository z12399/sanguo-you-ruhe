"""彙整闖天關一般對戰結果：每個變體的勝率（Wilson 95% 區間）、超時率、平均結束回合、勝場剩餘城牆。

用法：python tools/phone-native/summarize_smash.py 匯出目錄 [--by enemy|variant] [參考 ref-results.jsonl]
--by enemy：依 meta 的敵陣抽選（RandomCard／銘文）再細分。給參考檔時逐場比對 down_win、final_turn、steps、雙方城牆。
"""
from collections import defaultdict
import json
import math
from pathlib import Path
import sys


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def main():
    args = sys.argv[1:]
    by = None
    if '--by' in args:
        i = args.index('--by'); by = args[i + 1]; del args[i:i + 2]
    out = Path(args[0])
    meta = {m['index']: m for m in map(json.loads, (out / 'meta.jsonl').read_text(encoding='utf-8').splitlines())}
    rows = [json.loads(x) for x in (out / 'phone-results.jsonl').read_text(encoding='utf-8').splitlines() if x.startswith('{')]
    errors = [r for r in rows if 'error' in r or r.get('mode') != 'normal']
    groups = defaultdict(list)
    for r in rows:
        if r in errors:
            continue
        m = meta[r['index']]
        key = m['variant'] + ' @' + str(m['level_id'])
        if by == 'variant':
            key = m['variant']
        if by == 'enemy':
            key += ' | ' + json.dumps(m['enemy_picks'], ensure_ascii=False)
        groups[key].append(r)
    print('%-40s %6s %7s %15s %6s %6s %8s' % ('變體', '場數', '勝率', '95%區間', '超時', '均回合', '勝場城牆'))
    for key, rs in groups.items():
        n = len(rs); k = sum(r['down_win'] for r in rs)
        lo, hi = wilson(k, n)
        to = sum(r['time_over'] for r in rs)
        wins = [r['wall_down'] for r in rs if r['down_win']]
        print('%-40s %6d %6.1f%% %6.1f–%5.1f%% %6d %6.1f %8s' % (key, n, 100 * k / n, 100 * lo, 100 * hi, to,
              sum(r['ui_round'] for r in rs) / n, round(sum(wins) / len(wins)) if wins else '-'))
    if errors:
        print('沒有結果的場次：', len(errors), errors[:3])
    if by == 'variant':  # 另印敵陣 × 變體勝率矩陣
        table = defaultdict(lambda: [0, 0])
        for r in rows:
            if r in errors:
                continue
            m = meta[r['index']]
            cell = table[(m['level_id'], m['variant'])]
            cell[0] += r['down_win']; cell[1] += 1
        variants = list(dict.fromkeys(meta[r['index']]['variant'] for r in rows if r not in errors))
        print('\n敵陣 ' + ' '.join('%8s' % v[:6] for v in variants))
        for level_id in sorted({k[0] for k in table}):
            print('%4d ' % level_id + ' '.join('%7.0f%%' % (100 * table[(level_id, v)][0] / table[(level_id, v)][1])
                                              if table[(level_id, v)][1] else '       -' for v in variants))
    if len(args) > 1:
        ref = {r['index']: r for r in map(json.loads, Path(args[1]).read_text(encoding='utf-8').splitlines())}
        phone = {r['index']: r for r in rows}
        keys = ('down_win', 'time_over', 'final_turn', 'steps', 'wall_down', 'wall_up')
        bad = [i for i in ref if any(phone.get(i, {}).get(k) != ref[i][k] for k in keys)]
        print('逐場比對：%d 場，%d 場不符 %s' % (len(ref), len(bad), bad[:10]))


if __name__ == '__main__':
    main()
