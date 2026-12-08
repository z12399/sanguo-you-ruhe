"""手機結果共用讀取：把 meta.jsonl、phone-results.jsonl、cases.tsv 併成每場一列。

淨扣＝這場王的起始生命 − max(終局生命, 0)。起始生命由匯出時寫進 cases.tsv 的
第 6 欄（export_case 的 native_tuple card_hp）逐場讀取，不再寫死；可用 hp_override 覆寫。
分數吃淨扣是使用者提供的判斷（2026-12-04 週五孫堅），伺服器公式仍未知。
"""
import json

CARD_HP_COLUMN = 5  # cases.tsv：index, label, replay path, position, gate, card_hp, max_turns, ...


def card_hp_by_index(directory):
    hp = {}
    with open(directory + '/cases.tsv', encoding='utf-8') as stream:
        for line in stream:
            if not line.strip():
                continue
            fields = line.split('\t', CARD_HP_COLUMN + 2)
            hp[int(fields[0])] = int(fields[CARD_HP_COLUMN])
    return hp


def load(directory, hp_override=None):
    """回傳 (rows, problems)。rows 每列含 variant, seed, gross, net, dip, ui_round, killed, start_hp。

    problems 依變體記錄沒有結果的場次：missing（手機沒回傳）、error（執行錯誤）、
    lethal_unverified（致死路徑，毛扣未驗）、no_hp（舊版執行器沒輸出終局生命，無法算淨扣）。
    """
    meta = [json.loads(line) for line in open(directory + '/meta.jsonl', encoding='utf-8')]
    results = {}
    for line in open(directory + '/phone-results.jsonl', encoding='utf-8'):
        try:
            row = json.loads(line)
        except ValueError:
            continue  # 截斷的行（例如手機中斷）：該場算 missing，不讓整份彙整失敗
        results[row['index']] = row
    start = card_hp_by_index(directory)
    rows, problems = [], {}
    for m in meta:
        r = results.get(m['index'])
        bad = problems.setdefault(m['variant'], {'missing': 0, 'error': 0, 'lethal_unverified': 0, 'no_hp': 0})
        if r is None:
            bad['missing'] += 1
            continue
        if 'error' in r:
            bad['error'] += 1
            continue
        if r.get('lethal_unverified'):
            bad['lethal_unverified'] += 1
        hp0 = hp_override if hp_override is not None else start[m['index']]
        end = r.get('primary_hp_end')
        if end is None:
            bad['no_hp'] += 1
        low = r.get('primary_hp_min')
        rows.append({'variant': m['variant'], 'seed': m['seed'], 'gross': r['primary_known'],
                     'net': None if end is None else hp0 - max(end, 0),
                     'dip': None if low is None else hp0 - max(min(low, hp0), 0),
                     'ui_round': r['ui_round'], 'killed': end is not None and end <= 0,
                     'lethal_unverified': bool(r.get('lethal_unverified')), 'start_hp': hp0})
    return rows, problems
