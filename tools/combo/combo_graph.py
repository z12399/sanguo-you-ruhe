"""機制連動圖：從技能描述推出「觸發、吃什麼、吐出什麼」，把王的技能一起放進來，列出能打到王本體的鏈。

用法（專案根目錄）：
  python tools/combo/combo_graph.py models/boss-rotation-special1011-scenario-20261102-v2.json
  python tools/combo/combo_graph.py <情境> --all-cards      # 不限持有，用圖鑑滿星
  python tools/combo/combo_graph.py <情境> --out docs/xxx.md

它只做「邏輯上繞得回來」的篩選，不跑戰鬥、不打分數；標記是依中文描述的關鍵字推定（待驗證），
有疑問的鏈要回頭讀技能原文，再用手機少量驗證。設計理由見 docs/combo-graph.md。
"""
import argparse
import collections
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / 'evidence/client-resources/runtime-cache-google-20261031/assets/config'
ROSTER = ROOT / 'models/owned-roster-current-frozen-profile-20261101.json'
ENEMY_INPUTS = ROOT / 'models/boss-rotation-enemy-inputs-20261102-v2.json'
CONFLICTS = ROOT / 'models/inscription-conflicts-owned-20261208.json'  # 原遊戲衝突函式的結果（tools/combo/inscription_conflicts.py）


def conflict_table():
    if not CONFLICTS.exists():
        return {}
    data = json.load(open(CONFLICTS, encoding='utf-8'))
    return {(r['card_id'], r['stars']): {str(c['id']) for c in r['conflicts']} for r in data['cards']}


def clean(text):
    return re.sub(r'\{/?cg[^}]*\}', '', text or '').replace('\n', ' ')


# ---------------------------------------------------------------- 資料
class Catalog:
    def __init__(self):
        self.skills = {s.get('ID'): s for s in ET.parse(CONFIG / 'CardSkill.xml').getroot().iter('Skill')}
        self.cards = {int(c.get('ID')): c for c in ET.parse(CONFIG / 'CardBaseInfo.xml').getroot().iter('Card')}
        self.strategies = {int(s.get('ID')): s for s in ET.parse(CONFIG / 'Strategy.xml').getroot().iter('Strategy')}
        self.inscriptions = [e.get('id') for e in ET.parse(CONFIG / 'Inscription.xml').getroot().iter('Inscription')
                             if (e.get('id') or '').isdigit() and e.get('id') in self.skills]

    def name(self, card_id):
        return self.cards[card_id].get('Name')

    def country(self, card_id):
        return {'1': '魏', '2': '蜀', '3': '吳', '4': '群'}.get(self.cards[card_id].get('shili'), '?')

    def card_skill_ids(self, card_id, stars):
        card = self.cards[card_id]
        node = card.find('Skills_%d' % stars)
        if node is None:
            node = card.find('Skills_%s' % card.get('maxstar'))
        return [s.get('ID') for s in node.iter('Skill') if (s.get('ID') or '').isdigit()] if node is not None else []


# ---------------------------------------------------------------- 標記規則
TRIGGERS = [
    ('on_lethal', r'受到致死|致死时'),
    ('on_death', r'进入墓地时|阵亡时|阵亡后触发|死亡时'),
    ('on_enter', r'^\[ ?降临|上场时|上场和'),
    ('on_hit_physical', r'受到物理攻击|被物理攻击|受到敌人物攻|受到物理伤害'),
    ('on_hit_magic', r'受到法术|被法术攻击'),
    ('on_hit', r'受到物理和法术|受击|受到伤害'),
    ('on_enemy_death', r'有敌人阵亡|敌方.*阵亡时'),
    ('on_attack', r'攻击敌方武将时|攻击敌人时|攻击后|攻击该类敌人'),
    ('aura', r'^\[ ?光环'),
    ('turn', r'^\[ ?(将缘-)?主动|每回合'),
]

EFFECTS = [
    ('dmg_magic', r'法术伤害'),
    ('dmg_true', r'真实伤害|100%生命真实|杀死'),
    ('dmg_wall', r'对敌方城墙|对城墙造成'),
    ('revive', r'(?<!无法)(?<!被)复活'),
    ('rebirth', r'(?<!无法)重生'),
    ('summon', r'召唤'),
    ('devour_ally', r'吞噬.{0,6}(队友|己方)'),
    ('devour_enemy', r'吞噬.{0,6}敌人'),
    ('hp_copy', r'复制.{0,12}生命'),
    ('atk_copy', r'复制.{0,12}攻击'),
    ('hp_max', r'生命上限'),
    ('heal', r'恢复.{0,12}生命|回复.{0,8}生命'),
    ('atk_up', r'增加.{0,10}攻击|攻击.{0,4}(提高|增加|加成)|转化为.{0,4}攻击'),
    ('enemy_atk_down', r'降低.{0,10}攻击'),
    ('redirect', r'分担|代替.{0,4}承受|转嫁'),
    ('reflect', r'反弹.{0,6}伤害|反击|对攻击者造成'),
    ('activate_ally', r'激活.{0,10}(队友|武将).{0,6}发动攻击'),
    ('tempo', r'加速'),
    ('repeat', r'再次激活|生效2次|再释放|额外触发一次'),
    ('execute', r'斩杀'),
    ('control', r'沉默|封印|昏迷|缴械|晕眩'),
    ('amp_magic', r'法术.{0,6}伤害额外增加|强化.{0,4}伤害'),
    ('cheat_death', r'假死|不会死亡'),
    ('resist', r'抵抗.{0,40}(沉默|封印)'),
]


def scale_of(desc, effects):
    if 'reflect' in effects:
        return 'enemy_attack'
    if 'activate_ally' in effects:
        return 'ally_attack'
    if '消耗值' in desc:
        return 'hp_current'
    if re.search(r'生命上限.{0,4}(法术|真实)?伤害|%生命|最大生命|%血量|生命真实伤害|100%血量', desc):
        return 'percent'
    if re.search(r'攻击(点)?(法术|真实)?伤害|\*攻击|%攻击|攻击\*|自身攻击', desc):
        return 'attack'
    return 'fixed'


def target_of(desc):
    if re.search(r'全体敌人|所有敌人', desc):
        return 'all'
    if '正对' in desc:
        return 'facing'
    if re.search(r'生命最低|血量最低', desc):
        return 'lowest'
    m = re.search(r'([2-9])个敌人', desc)
    if m:
        return 'n%s' % m.group(1)
    if re.search(r'1个敌人|随机', desc):
        return 'one'
    return 'self_or_ally'


def recipient_of(desc):
    """增益給誰：self 只給自己（吞噬、複製多半如此），team 給隊友或全體。"""
    if re.search(r'自身增加|自身恢复|使自身', desc) and not re.search(r'全体(己方|队友)|两个友方|2个己方', desc):
        return 'self'
    if re.search(r'全体(己方|队友|卡牌)|己方卡牌|队友|己方', desc) and not re.search(r'吞噬.{0,6}队友|复制.{0,4}队友', desc):
        return 'team'
    return 'self'


def tag_skill(skill):
    desc = clean(skill.get('Description'))
    trig = [t for t, rx in TRIGGERS if re.search(rx, desc)] or ['passive']
    eff = [e for e, rx in EFFECTS if re.search(rx, desc)]
    if 'resist' in eff:  # 「抵抗沉默、斬殺」是防禦，不是我方會施放的控制或斬殺
        eff = [e for e in eff if e not in ('control', 'execute')]
    cap = re.search(r'上限值?(\d+)', desc)
    return {'id': skill.get('ID'), 'name': skill.get('Name'), 'prototype': int(skill.get('Prototype') or -1),
            'desc': desc, 'triggers': trig, 'effects': eff, 'scale': scale_of(desc, eff),
            'target': target_of(desc), 'recipient': recipient_of(desc), 'cap': int(cap.group(1)) if cap and 'dmg' in ''.join(eff) else None,
            'params': [int(p.get('Value')) for p in skill if p.tag.startswith('param') and (p.get('Value') or '').lstrip('-').isdigit()]}


# ---------------------------------------------------------------- 王的環境
def boss_environment(cat, scenario):
    enemies, env = [], {'magic_mult': 1.0, 'zero_attack': False, 'wall_to_boss': False, 'percent_cap': None,
                         'resists': set(), 'passive_seal': False, 'silence': False, 'mass_death_turn': None,
                         'boss_attack_grows_on_our_death': False, 'notes': []}
    for index, e in enumerate(scenario['enemy_card14']):
        ids = cat.card_skill_ids(e['id'], e['stars']) + [str(e['inscription']), str(e['rune'])]
        tags = [tag_skill(cat.skills[i]) for i in ids if i in cat.skills and i != '0']
        primary = e['id'] == scenario.get('expected_primary_card_id') or (index == 0 and len(scenario['enemy_card14']) == 1)
        enemies.append({'name': cat.name(e['id']), 'id': e['id'], 'hp': e['hp'], 'attack': e['attack'],
                        'primary': primary, 'skills': tags})
        for t in tags:
            d = t['desc']
            if t['prototype'] == 76 and '全体敌人' in d and t['params'][1:2] and t['params'][1] >= 5000:
                env['zero_attack'] = True; env['notes'].append(f"{cat.name(e['id'])}「{t['name']}」：我方攻擊大幅下降，靠攻擊的傷害無效")
            if t['prototype'] == 235 and primary:
                env['magic_mult'] = 1 + t['params'][0] / 100; env['notes'].append(f"「{t['name']}」：王受法術傷害 ×{env['magic_mult']:g}")
            if t['prototype'] == 342 and primary:
                env['wall_to_boss'] = True; env['notes'].append(f"「{t['name']}」：打敵方城牆＝打王")
            if t['prototype'] == 340 and primary:
                env['percent_cap'] = t['params'][0] / 100; env['resists'] |= {'devour', 'execute', 'control'}
                env['notes'].append(f"「{t['name']}」：百分比傷害每 1% 最多扣 {t['params'][0] / 100:g}，抵抗吞噬、斬殺")
            if t['prototype'] == 240 and primary:
                env['resists'] |= {'devour', 'execute', 'control'}
            if t['prototype'] == 69 and '封印' in d:
                env['passive_seal'] = True; env['notes'].append(f"「{t['name']}」：週期性封印我方被動")
            m = re.search(r'上场(\d+)回合时.*所有敌人', d)
            if m:
                env['mass_death_turn'] = int(m.group(1)); env['notes'].append(f"「{t['name']}」：王上場第 {m.group(1)} 回合全滅我方（大量死亡事件）")
            if re.search(r'(我方|敌方).{0,6}(死亡|阵亡).{0,12}攻击', d) or (t['prototype'] in (341,) and False):
                env['boss_attack_grows_on_our_death'] = True
                env['notes'].append(f"「{t['name']}」：我方死人，王的攻擊變高（反傷的燃料）")
    strat = scenario['up_bp'].get('strategy', {})
    if strat.get('id') in cat.strategies:
        s = cat.strategies[strat['id']]
        if '沉默' in clean(s.get('Description')):
            env['silence'] = True; env['notes'].append(f"敵方兵法「{s.get('Name')}」：沉默我方主動技（需淨化或豪氣）")
    return enemies, env


# ---------------------------------------------------------------- 我方卡池
def our_pool(cat, all_cards):
    pool = []
    if all_cards:
        for cid, c in cat.cards.items():
            if c.get('type') == '0' and cid < 500 and '*' not in (c.get('Name') or ''):
                pool.append({'label': c.get('Name'), 'id': cid, 'stars': int(c.get('maxstar')), 'inscription': 0, 'owned': False})
    else:
        roster = json.load(open(ROSTER, encoding='utf-8'))
        best = {}
        for row in roster['cards']:
            c = row['observed_current_Card14']
            if c['id'] == 302:
                continue
            key = (c['id'], c['inscription'])
            if key not in best or (c['stars'], c['level']) > (best[key]['stars'], best[key]['level']):
                best[key] = {'label': cat.name(c['id']), 'id': c['id'], 'stars': c['stars'], 'level': c['level'],
                             'inscription': c['inscription'], 'owned': True, 'instance': row['instance']}
        pool = list(best.values())
    out = []
    for card in pool:
        tags = [dict(tag_skill(cat.skills[i]), source='技能') for i in cat.card_skill_ids(card['id'], card['stars']) if i in cat.skills]
        if card['inscription'] and str(card['inscription']) in cat.skills:
            tags.append(dict(tag_skill(cat.skills[str(card['inscription'])]), source='銘文'))
        out.append(dict(card, country=cat.country(card['id']), skills=tags))
    return out


UNOBTAINABLE = {'剑魂', '急迫', '捷径', '天雷', '绝杀'}  # 使用者 2026-11-02：七、八階與六階最下面五個拿不到


def inscription_modules(cat):
    """可換上的銘文，當成可以裝到任何卡上的零件。只留拿得到的（六階以下，扣掉上面五個），同名取最高階。"""
    rare = {e.get('id'): int(e.get('rare') or 0) for e in ET.parse(CONFIG / 'Inscription.xml').getroot().iter('Inscription')}
    best = {}
    for i in cat.inscriptions:
        t = tag_skill(cat.skills[i])
        base = re.sub(r'[0-9!#*+]+$', '', t['name'])
        if not t['effects'] or rare.get(i, 0) > 6 or base in UNOBTAINABLE:
            continue
        if base not in best or rare[i] > best[base]['rare']:
            best[base] = dict(t, rare=rare[i])
    return sorted(best.values(), key=lambda m: -m['rare'])


# ---------------------------------------------------------------- 評估
SCALE_VALUE = {'hp_current': 3.0, 'percent': 3.0, 'attack': 2.0, 'ally_attack': 2.0, 'enemy_attack': 1.0, 'fixed': 0.4}
TARGET_VALUE = {'all': 1.0, 'n2': 1.0, 'n3': 1.0, 'n4': 1.0, 'n5': 1.0, 'facing': 0.8, 'one': 0.5, 'lowest': 0.15, 'self_or_ally': 0.3}

FEEDERS = {  # 傷害引擎的「燃料」由哪些效果供應
    'hp_current': ['hp_max', 'hp_copy', 'devour_ally', 'heal'],
    'percent': [],
    'attack': ['atk_up', 'atk_copy', 'devour_ally'],
    'ally_attack': ['atk_up', 'atk_copy', 'devour_ally'],
    'enemy_attack': [],
    'fixed': ['repeat'],
}
TRIGGER_FEEDERS = {  # 觸發條件由哪些效果製造
    'on_death': ['devour_ally', 'self_consume', 'mass_death'],
    'on_enter': ['revive', 'rebirth', 'summon', 'tempo'],
    'on_hit_physical': ['boss_attack', 'redirect'],
    'on_hit_magic': [],
    'on_lethal': ['mass_death'],
}


def engine_value(skill, env, enemies):
    """這個技能打到王本體的潛力（相對值，非傷害預測）與被王擋掉的原因。"""
    eff, why = skill['effects'], []
    kinds = [k for k in ('dmg_magic', 'dmg_true', 'dmg_wall') if k in eff]
    if not kinds:
        return 0.0, why
    v = SCALE_VALUE[skill['scale']]
    if skill['scale'] in ('attack', 'ally_attack') and env['zero_attack']:
        v = 0.02; why.append('靠攻擊，但王讓我方攻擊歸零')
    if skill['scale'] == 'percent' and env['percent_cap'] is not None:
        v = 0.3; why.append('百分比傷害被魔軀封頂')
    if skill['scale'] == 'enemy_attack':
        if env['boss_attack_grows_on_our_death']:
            v = 3.0; why.append('王的攻擊隨我方死亡成長，反傷變大')
    if 'execute' in eff and 'execute' in env['resists']:
        why.append('斬殺被抵抗')
    mult = 1.0
    if 'dmg_magic' in kinds:
        mult = max(mult, env['magic_mult'])
    if 'dmg_wall' in kinds:
        mult = max(mult, 1.0 if env['wall_to_boss'] else 0.1)
        if env['wall_to_boss']:
            why.append('打城牆＝打王')
    tv = TARGET_VALUE.get(skill['target'], 0.5)
    if skill['target'] == 'lowest' and len(enemies) > 1:
        why.append('打生命最低的敵人，很少是王')
    if skill['target'] == 'facing' and len(enemies) > 1:
        why.append('只打正對：要排到王正對的格子')
    cap = skill['cap']
    if cap is not None and skill['scale'] in ('hp_current', 'attack', 'percent'):
        v *= 0.6; why.append(f'單次上限 {cap:,}')
    if skill['triggers'] == ['turn'] and env['silence']:
        why.append('主動技會被沉默')
    if any(t.startswith('on_hit') or t in ('passive', 'on_attack') for t in skill['triggers']) and env['passive_seal']:
        why.append('被動會被週期封印')
    return round(v * mult * tv, 2), why


def strength(skill):
    per_turn = 2 if set(skill['triggers']) & {'turn', 'aura'} else 1
    return per_turn * (2 if skill['recipient'] == 'team' else 1)


def producers(pool, mods, effect, team_only=False):
    hits = []
    for card in pool:
        for s in card['skills']:
            if effect in s['effects'] and (not team_only or s['recipient'] == 'team'):
                hits.append((card['label'], s['name'], s['source'], strength(s)))
    for m in mods:
        if effect in m['effects'] and (not team_only or m['recipient'] == 'team'):
            hits.append(('（可換銘文）', m['name'], '銘文', strength(m)))
    return sorted(hits, key=lambda h: -h[3])


def boss_sources(env, effect):
    out = []
    if effect == 'mass_death' and env['mass_death_turn']:
        out.append(('王', '俱滅類', '王技能', 3))
    if effect == 'boss_attack':
        out.append(('王', '普攻', '王行動', 3))
    return out


def boosters(card, skill, pool, mods, env):
    """倍增器：讓同一個引擎打更多次或打更痛。只看裝在引擎本卡（自身技能、可換銘文）或給全隊的效果。"""
    def own_or_team(effect):
        own = [(card['label'], o['name'], o['source'], strength(o)) for o in card['skills'] if o is not skill and effect in o['effects']]
        team = [h for h in producers(pool, mods, effect, team_only=True) if h[0] != card['label']]
        blocked = CONFLICT.get((card['id'], card['stars']), set())
        ins = [('（可換銘文）', m['name'], '銘文', 1) for m in mods if effect in m['effects'] and m['id'] not in blocked]
        return own + ins + team
    out = {}
    if 'dmg_magic' in skill['effects']:
        out['法術增傷'] = own_or_team('amp_magic')
    if 'turn' in skill['triggers']:
        out['再次施放'] = own_or_team('repeat')
        if env['silence']:
            out['抗沉默'] = own_or_team('resist')
    return {k: v for k, v in out.items() if v}


CONFLICT = conflict_table()  # 只涵蓋持有卡；--all-cards 的卡查不到時不擋（待驗證）


def analyse(cat, scenario, pool, mods):
    enemies, env = boss_environment(cat, scenario)
    engines, seen = [], set()
    for card in pool:
        for s in card['skills']:
            value, why = engine_value(s, env, enemies)
            if value <= 0 or (card['label'], s['name']) in seen:
                continue
            seen.add((card['label'], s['name']))
            own = [(card['label'], o['name'], o['source'], strength(o)) for o in card['skills']
                   if o is not s and set(o['effects']) & set(FEEDERS[s['scale']])]
            # 裝在引擎本卡的銘文：週二晚場實測，每回合固定 +800 上限的斗魂勝過 ×1.7 的衛道（見 docs/combo-graph.md）
            blocked = CONFLICT.get((card['id'], card['stars']), set())
            ins = [('（可換銘文）', m['name'], '銘文', strength(m)) for m in mods
                   if m['id'] not in blocked and m['recipient'] == 'self' and set(m['effects']) & set(FEEDERS[s['scale']]) and 'turn' in m['triggers']]
            fuel = {'自身': own, '本卡銘文': ins}
            fuel.update({e: producers(pool, mods, e, team_only=True) for e in FEEDERS[s['scale']]})
            trig = {}
            for t in s['triggers']:
                if t in TRIGGER_FEEDERS:
                    trig[t] = sum((producers(pool, mods, e) + boss_sources(env, e) for e in TRIGGER_FEEDERS[t]), [])
            engines.append({'card': card, 'skill': s, 'value': value, 'why': why, 'fuel': fuel, 'trigger_feeders': trig,
                            'boost': boosters(card, s, pool, mods, env)})
    engines.sort(key=lambda e: -e['value'])
    # 迴圈：死亡 → 再上場 → 上場效果（含再死亡）
    loops = []
    death_to_enter = producers(pool, mods, 'rebirth') + producers(pool, mods, 'summon') + producers(pool, mods, 'revive')
    enter_payoffs = [(c['label'], s['name']) for c in pool for s in c['skills']
                     if 'on_enter' in s['triggers'] and set(s['effects']) & {'dmg_magic', 'dmg_true', 'hp_copy', 'hp_max', 'devour_ally', 'atk_copy'}]
    death_payoffs = [(c['label'], s['name']) for c in pool for s in c['skills']
                     if 'on_death' in s['triggers'] and set(s['effects']) & {'dmg_magic', 'dmg_true', 'hp_max', 'atk_up', 'summon', 'revive'}]
    if death_to_enter and (enter_payoffs or death_payoffs or env['boss_attack_grows_on_our_death']):
        loops.append({'kind': '死亡→再上場', 'bridges': death_to_enter, 'enter_payoffs': enter_payoffs, 'death_payoffs': death_payoffs})
    return enemies, env, engines, loops


# ---------------------------------------------------------------- 輸出
def fmt_list(items, limit=8):
    seen, out = set(), []
    for label, skill, source, _ in items:
        key = (label, skill)
        if key in seen:
            continue
        seen.add(key); out.append(f'{label}「{skill}」' + ('（銘文）' if source == '銘文' and label != '（可換銘文）' else ''))
    more = '' if len(out) <= limit else f' 等 {len(out)} 項'
    return '、'.join(out[:limit]) + more if out else '（無）'


def report(scenario_path, enemies, env, engines, loops, owned, top):
    lines = [f'# 機制連動圖：{Path(scenario_path).name}', '',
             f"卡池：{'11/01 持有快照' if owned else '圖鑑全部卡（滿星）'}。標記依技能描述關鍵字推定，屬**待驗證**；分數是相對潛力，不是傷害預測。", '',
             '## 王與環境', '']
    for e in enemies:
        lines.append(f"- {'**王本體** ' if e['primary'] else ''}{e['name']}（攻擊 {e['attack']:,.0f}，生命 {e['hp']:,.0f}）：" +
                     '、'.join(s['name'] for s in e['skills']))
    lines += [''] + [f'- {n}' for n in env['notes']] + ['', f'## 傷害引擎（前 {top} 名）', '',
              '| 潛力 | 卡 | 技能 | 觸發 | 吃什麼 | 燃料來源 | 觸發來源 | 倍增器 | 被王影響 |', '|---:|---|---|---|---|---|---|---|---|']
    for e in engines[:top]:
        s = e['skill']
        fuel = '；'.join(f'{k}: {fmt_list(v, 4)}' for k, v in e['fuel'].items() if v) or '—'
        trig = '；'.join(f'{k}: {fmt_list(v, 4)}' for k, v in e['trigger_feeders'].items()) or '—'
        boost = '；'.join(f'{k}: {fmt_list(v, 4)}' for k, v in e['boost'].items()) or '—'
        lines.append(f"| {e['value']} | {e['card']['label']} | {s['name']}（{s['source']}） | "
                     f"{'/'.join(s['triggers'])} | {s['scale']} | {fuel} | {trig} | {boost} | {'；'.join(e['why']) or '—'} |")
    lines += ['', '## 死亡與再上場迴圈', '']
    if not loops:
        lines.append('（沒有找到）')
    for lp in loops:
        lines.append(f"- 橋（死後回來）：{fmt_list(lp['bridges'], 12)}")
        lines.append(f"- 上場時的收益：{'、'.join(f'{a}「{b}」' for a, b in lp['enter_payoffs'][:12]) or '（無）'}")
        lines.append(f"- 死亡時的收益：{'、'.join(f'{a}「{b}」' for a, b in lp['death_payoffs'][:12]) or '（無）'}")
        if env['boss_attack_grows_on_our_death']:
            lines.append('- 王的攻擊隨我方死亡成長：反傷類（刃甲、獠牙等）可把王的攻擊轉成傷害')
    return '\n'.join(lines) + '\n'


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('scenario')
    ap.add_argument('--all-cards', action='store_true')
    ap.add_argument('--top', type=int, default=25)
    ap.add_argument('--out')
    ap.add_argument('--json', help='另存完整標記與引擎清單')
    a = ap.parse_args(argv)
    cat = Catalog()
    scenario = json.load(open(ROOT / a.scenario, encoding='utf-8'))
    pool = our_pool(cat, a.all_cards)
    mods = inscription_modules(cat)
    enemies, env, engines, loops = analyse(cat, scenario, pool, mods)
    text = report(a.scenario, enemies, env, engines, loops, not a.all_cards, a.top)
    if a.out:
        Path(a.out).write_text(text, encoding='utf-8')
    else:
        sys.stdout.reconfigure(encoding='utf-8'); print(text)
    if a.json:
        env = dict(env, resists=sorted(env['resists']))
        Path(a.json).write_text(json.dumps({'env': env, 'engines': [
            {'card': e['card']['label'], 'skill': e['skill'], 'value': e['value'], 'why': e['why']} for e in engines]},
            ensure_ascii=False, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main()
