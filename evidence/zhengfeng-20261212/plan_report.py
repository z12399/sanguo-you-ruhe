"""把 plan_route.py 的結果（outputs/smash/plan-*.json）整理成給使用者看的表格。

用法：python plan_report.py 輸出md 輸出json plan檔1 [plan檔2 …]（系統 python，需要 opencc）
卡名、銘文轉繁體，不顯示 card 鍵或卡牌 id。
"""
import json
import sys

from opencc import OpenCC

T = OpenCC('s2t').convert
ROUTE = {'魏国路线': '魏國路線', '蜀国路线': '蜀國路線', '吴国路线': '吳國路線'}
md_path, json_path, *plans = sys.argv[1:]


def label(cand, k):
    return T(cand['labels'][k]).replace('!', '')


def short(cand, k):
    return label(cand, k).split()[0]


md, out = [], []
for p in plans:
    P = json.load(open(p, encoding='utf-8'))
    cand = P['candidates']
    id_key = {v: k for k, v in P['card_ids'].items()}
    route = ROUTE[P['route']]
    md.append(f'## {route}\n')
    md.append(f"每關模擬 {P['ns']} 場；兵法一律淨化 Lv60（模擬預設第 3 回合起施放）。"
              f"「勝且無陣亡」低於 {P['threshold']:.0f}% 的關卡要有大退重打的準備。\n")
    used = []
    for st in P['stages']:
        if st['lineup_name'] not in used:
            used.append(st['lineup_name'])
    md.append('### 用到的陣容\n')
    lineups = {}
    for n in used:
        keys = cand['lineups'][n]
        lineups[n] = [label(cand, k) for k in keys]
        md.append(f"- **{n}**（統率 {cand['cost'][n]}）：{'、'.join(lineups[n])}")
    md.append('\n### 每關打法\n')
    md.append('| 關 | 敵將 | 陣容 | 打法 | 勝率 | 勝且無陣亡 | 可能陣亡 |')
    md.append('|---|---|---|---|---|---|---|')
    rows = []
    for st in P['stages']:
        choice = st['choice']
        if choice.startswith('休'):
            choice = '休息 ' + short(cand, choice[1:])
        elif choice.startswith('恢復換') or choice.startswith('換'):
            choice = ('全隊恢復後' if choice.startswith('恢復') else '') + '換陣容'
        elif choice == '原陣容':
            choice = '照原陣容'
        deaths = '、'.join(f"{short(cand, id_key[int(c)])} {r}%" for c, r in
                           sorted(st['death_rate'].items(), key=lambda kv: -kv[1]) if int(c) in id_key)
        flag = ' ⚠' if st['clean'] < P['threshold'] else ''
        md.append(f"| {st['stage']} | {T(st['enemy'])} | {st['lineup_name']} | {choice} | {st['win']}% | "
                  f"{st['clean']}%{flag} | {deaths or '—'} |")
        rows.append({'stage': st['stage'], 'enemy': T(st['enemy']), 'lineup': st['lineup_name'], 'action': choice,
                     'win': st['win'], 'clean': st['clean'], 'deaths': deaths, 'stop': st.get('stop')})
    last = P['stages'][-1]
    if last.get('stop'):
        md.append(f"\n第 {last['stage']} 關：{last['stop']}。")
    md.append(f"\n全隊恢復剩餘免費次數：{P['heal_left']}\n")
    out.append({'route': route, 'ns': P['ns'], 'threshold': P['threshold'], 'lineups': lineups, 'stages': rows,
                'heal_left': P['heal_left']})
open(md_path, 'w', encoding='utf-8').write('\n'.join(md) + '\n')
json.dump(out, open(json_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
