"""比對手機 sgrun 輸出與 Python（strat.py 格式）參考結果，逐場要求完全相同。

用法：python tools/phone-native/compare.py 匯出目錄 手機結果.jsonl 參考.jsonl [參考2.jsonl ...]
以 (lineup, seed, sid, lvl, gate, turns) 對應；primary_known 與 ui_round 必須逐場相等。
手機端回報 lethal_unverified>0 或 error 的場次一律算不符。結束碼：全部相符為 0。
"""
import json
import sys
from pathlib import Path


def key(row):
    return (tuple(row['lineup']), row['seed'], row.get('sid'), row.get('lvl', 60), row.get('gate'),
            json.dumps(row.get('turns')))


def main():
    export, phone_path, refs = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:]
    meta = {m['index']: m for m in map(json.loads, (export / 'meta.jsonl').read_text(encoding='utf-8').splitlines())}
    phone = {}
    for line in phone_path.read_text(encoding='utf-8').splitlines():
        if line.startswith('{'):
            row = json.loads(line)
            phone[row['index']] = row
    reference = {}
    for path in refs:
        for line in Path(path).read_text(encoding='utf-8').splitlines():
            row = json.loads(line)
            if 'error' not in row:
                reference.setdefault(key(row), row)
    same = differ = missing = 0
    for index, m in sorted(meta.items()):
        p, r = phone.get(index), reference.get(key(m))
        if r is None:
            missing += 1
            continue
        if p is None or 'error' in p or p.get('lethal_unverified'):
            differ += 1
            print('不符', m['variant'], m['seed'], 'phone=', p, 'ref=', r.get('primary_known'), r.get('ui_round'))
            continue
        ok = (p['primary_known'], p['ui_round']) == (r['primary_known'], r['ui_round'])
        same += ok
        differ += not ok
        print('相同' if ok else '不符', m['variant'], m['seed'], 'phone', p['primary_known'], p['ui_round'],
              'ref', r['primary_known'], r['ui_round'], 'ms', p.get('ms'))
    print(f'相同 {same}，不符 {differ}，參考缺 {missing}，共 {len(meta)}')
    sys.exit(0 if differ == 0 and same > 0 else 1)


if __name__ == '__main__':
    main()
