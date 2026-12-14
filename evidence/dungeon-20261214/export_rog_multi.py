"""探地牢多關／多敵陣批次匯出：沿用 dungeon-20261212/export_rog.py 的 build()，
對 stages × 敵陣 id × 變體 × 種子 匯出一般對戰 cases，給手機 sgrun 跑。

關卡換算（待驗證假設，見 docs/dungeon-eval-20261214.md）：
  我方等級 = 50 + 關數//5；敵方等級 = 關數 + 39
  我方城牆 = 18800 + 600×(我方等級−50)（Lv50 18800、Lv56 22400 已確認）
  敵方城牆 = 34481 + 600×(敵方等級−73)（只有 Lv73 張遼關 34481 一點，斜率借用我方）
SPEC：{"stages":[40], "level_ids":[100..112], "seeds":[...], "variants":{名:{"cards":[[id,star,ins],...],"sid":16}}}
label = 變體@關數@敵陣id/種子
"""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'dungeon-20261212'))
import export_rog as X  # noqa: E402
E, S = X.E, X.S


def stage_params(stage):
    plv = 50 + stage // 5
    elv = stage + 39
    return dict(player_level=plv, enemy_level=elv, player_wall=18800 + 600 * (plv - 50),
                enemy_wall=34481 + 600 * (elv - 73))


def main():
    spec = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
    out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=False)
    entries = E.manifest_entries()
    (out / 'config').mkdir()
    for fname, e in entries.items():
        (out / 'config' / fname).write_bytes(e['raw'])
    (out / 'boot.txt').write_text(E.boot_plan(entries), encoding='utf-8', newline='\n')
    E._memoize_file_pins()
    skeleton = S.compose_case(X.SCEN, ['card146'], 1, 8)
    rows, metas, index = [], [], 0
    for stage in spec['stages']:
        for lid in spec['level_ids']:
            sub = dict(spec, level_id=lid, **stage_params(stage))
            for name, v in spec['variants'].items():
                for seed in spec['seeds']:
                    fields, raw, meta = X.build(sub, name, v, seed, skeleton)
                    label = E.clean(f'{name}@{stage}@{lid}/{seed}')
                    rows.append('\t'.join(str(x) for x in [index, label, *fields, raw]))
                    metas.append(dict(meta, index=index, stage=stage))
                    index += 1
        print('exported stage', stage, index, flush=True)
    (out / 'cases.tsv').write_text('\n'.join(rows) + '\n', encoding='utf-8', newline='\n')
    (out / 'meta.jsonl').write_text(''.join(json.dumps(m, ensure_ascii=False) + '\n' for m in metas), encoding='utf-8')
    (out / 'export.json').write_text(json.dumps({'kind': 'rog_normal_multi', 'spec': spec, 'cases': len(rows)},
                                                ensure_ascii=False, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main()
