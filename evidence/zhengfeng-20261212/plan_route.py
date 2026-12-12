"""爭鋒整條路線串接模擬：上一關打完的血量帶進下一關（sgrun_zf，原生 initPlayersExpedition）。

每關比較：原陣容、少帶一張（讓受傷的卡休息）、以及（尚未用過時）全隊恢復後的原陣容。
選「勝且無陣亡」最高的方案，取該方案勝且無陣亡場次中「全隊剩血總和」居中的一場，當作下一關的延續狀態。

延續規則（實機截圖核對，待更多驗證）：戰後值≤0 視為陣亡；存活卡延續 min(戰後值, 原始滿值)。
陣亡卡從陣容移除且同名卡不能再用。全隊恢復第 1 次免費，本程式最多用 1 次。

用法（專案根目錄，Git Bash）：
  python evidence/zhengfeng-20261212/plan_route.py 名稱 路線(魏国路线/蜀国路线/吴国路线) 起關 迄關 陣容(card鍵,逗號) [場數=128] [門檻%=90]
結果：outputs/smash/plan-名稱.json 與螢幕表格。
"""
import json, os, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
os.chdir(ROOT)
name, route, s0, s1, lineup = sys.argv[1:6]
NS = int(sys.argv[6]) if len(sys.argv) > 6 else 128
TH = float(sys.argv[7]) if len(sys.argv) > 7 else 90.0
PY = 'E:/sanguo-you-ruhe-local/venv-native/Scripts/python.exe'
ENV = dict(os.environ, MSYS_NO_PATHCONV='1', PYTHONPATH='src', PYTHONIOENCODING='utf-8', ANDROID_SERIAL='R5CT120ZJLY')
LEVELS = json.load(open('evidence/zhengfeng-20261212/expedition-levels.json', encoding='utf-8'))
lineup = lineup.split(',')
carry = {}          # 卡牌 id → [攻擊, 血量]（只記受損的）
dead = set()        # 陣亡卡牌 id
heal_left = 1
key_id = {}         # card 鍵 → 卡牌 id（第一次匯出後得知）
log = []


def simulate(stage, variants):
    x = [y for y in LEVELS if y['route'] == route and y['stage'] == stage][0]
    tag = f'zfp-{name}-{stage}'
    spec = {'level_ids': [int(x['level_id'])], 'seeds': list(range(9001, 9001 + NS)), 'enemy_level': None,
            'enemy_evolve': None, 'enemy_wall': int(x['wall']), 'player_wall': 45000, 'expedition': True,
            'variants': variants}
    sp = f'outputs/smash/{tag}.json'
    json.dump(spec, open(sp, 'w', encoding='utf-8'), ensure_ascii=False)
    out = f'outputs/phone-native/{tag}'
    shutil.rmtree(out, ignore_errors=True)
    subprocess.run([PY, 'evidence/zhengfeng-20261212/export_zf.py', sp, out], env=ENV, check=True, capture_output=True)
    subprocess.run(['sh', 'evidence/zhengfeng-20261212/run_zf.sh', out, '-j', '6'], env=ENV, check=True, capture_output=True)
    meta = {m['index']: m for m in map(json.loads, open(f'{out}/meta.jsonl', encoding='utf-8'))}
    res = {}
    for line in open(f'{out}/phone-results.jsonl', encoding='utf-8'):
        if not line.startswith('{'):
            continue
        r = json.loads(line)
        m = meta[r['index']]
        v = res.setdefault(m['variant'], {'n': 0, 'win': 0, 'clean': [], 'dead': {}})
        v['n'] += 1
        v['win'] += r['down_win']
        died = [c[0] for c in r['cards'] if c[1] <= 0 or c[7]]
        for c in died:
            v['dead'][c] = v['dead'].get(c, 0) + 1
        if r['down_win'] and not died:
            state = {c[0]: [min(c[4], c[5]), min(c[1], c[3]), c[5], c[3]] for c in r['cards']}
            v['clean'].append((sum(s[1] for s in state.values()), state))
        for k, cid in zip(m['lineup'], [c[0] for c in m['down_start']]):
            key_id[k] = cid
    return x, res


for stage in range(int(s0), int(s1) + 1):
    alive = [k for k in lineup if key_id.get(k) not in dead]
    cv = {str(key_id[k]): carry[key_id[k]] for k in alive if key_id.get(k) in carry}
    variants = {'原陣容': {'lineup': alive, 'sid': 11, 'lvl': 60, 'gate': 0, 'carry': cv}}
    if cv and len(alive) > 1:
        for k in alive:
            if key_id.get(k) in carry:
                rest = [y for y in alive if y != k]
                variants[f'休{k}'] = {'lineup': rest, 'sid': 11, 'lvl': 60, 'gate': 0,
                                      'carry': {a: b for a, b in cv.items() if a != str(key_id[k])}}
        if heal_left:
            variants['全隊恢復'] = {'lineup': alive, 'sid': 11, 'lvl': 60, 'gate': 0, 'carry': {}}
    x, res = simulate(stage, variants)
    rank = sorted(res.items(), key=lambda kv: (-len(kv[1]['clean']), kv[0] == '全隊恢復'))
    best, r = rank[0]
    # 原陣容已達門檻就不用恢復／休息
    base = res['原陣容']
    if len(base['clean']) / base['n'] * 100 >= TH:
        best, r = '原陣容', base
    clean = len(r['clean']) / r['n'] * 100
    row = {'stage': stage, 'enemy': x['name'], 'choice': best, 'win': round(r['win'] / r['n'] * 100, 1),
           'clean': round(clean, 1), 'death_rate': {str(c): round(n / r['n'] * 100, 1) for c, n in r['dead'].items()},
           'others': {k: round(len(v['clean']) / v['n'] * 100, 1) for k, v in res.items() if k != best},
           'carry_in': cv}
    if best == '全隊恢復':
        heal_left -= 1
        carry = {}
    if not r['clean']:
        row['stop'] = '沒有任何勝且無陣亡的場次；需要換陣容'
        log.append(row)
        print(json.dumps(row, ensure_ascii=False), flush=True)
        break
    r['clean'].sort(key=lambda t: t[0])
    _, state = r['clean'][len(r['clean']) // 2]
    carry = {cid: [s[0], s[1]] for cid, s in state.items() if s[0] < s[2] or s[1] < s[3]} | \
            {cid: v for cid, v in carry.items() if cid not in state}
    row['carry_out'] = {str(c): v for c, v in carry.items()}
    log.append(row)
    print(f"第{stage}關 {x['name']}：{best} 勝{row['win']}% 勝且無陣亡{row['clean']}% 陣亡率{row['death_rate']} 其他{row['others']}", flush=True)
    if clean < 50:
        print('勝且無陣亡低於 50%，停止；這關需要換陣容或研究', flush=True)
        break
json.dump({'route': route, 'lineup': lineup, 'ns': NS, 'threshold': TH, 'stages': log,
           'card_ids': key_id}, open(f'outputs/smash/plan-{name}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
