"""闖天關一般對戰的電腦端參考結果（Unicorn，原生 NativeReplayBattle，route=smash_start）。

用同一份 SPEC 與 export_smash.build 產生相同的 Replay JSON，逐場跑到 isBattleEnd，
輸出與手機 sgrun run_normal 相同欄位，供 compare_smash 逐場比對。很慢（每場數秒），只跑少量。

用法：python tools/phone-native/ref_smash.py SPEC.json OUT.jsonl [--limit N]
需要 SANGUO_NATIVE_LIBRARY 指向凍結 ELF。
"""
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'src'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sanguo.native_replay import NativeReplayBattle  # noqa: E402
import export_smash as X  # noqa: E402

SOURCE = {'kind': 'synthetic', 'description': '闖天關參考：持有快照我方＋SmashInfo 敵陣，外生輸入見 meta。'}


def main():
    args = sys.argv[1:]
    limit = None
    if '--limit' in args:
        i = args.index('--limit'); limit = int(args[i + 1]); del args[i:i + 2]
    spec = json.loads(Path(args[0]).read_text(encoding='utf-8'))
    out = Path(args[1])
    battle = NativeReplayBattle(os.environ['SANGUO_NATIVE_LIBRARY'], ROOT, manifest=X.E.MANIFEST)
    battle.load_combat_config()
    cold = battle.checkpoint()
    levels = spec.get('level_ids') or [spec['level_id']]
    jobs = [(n, v, l, s) for n, v in spec['variants'].items() for l in levels for s in spec['seeds']]
    if limit:
        jobs = jobs[:limit]
    with out.open('w', encoding='utf-8') as fh:
        for index, (name, v, level_id, seed) in enumerate(jobs):
            _, _, payload, excluded, meta = X.build(spec, name, v, seed, level_id)
            battle.restore(cold)
            parsed = battle.parse_replay_json(payload, excluded_fields=excluded, input_source=SOURCE)
            battle.initialize_from_replay(parsed['id'], route='smash_start', max_turns=meta['max_turns'],
                                          boss_initialization=None, input_source=SOURCE)
            result = battle.run(max_steps=20000)
            last = result['snapshots'][-1]
            row = {'index': index, 'label': f'{name}/{level_id}/{seed}', 'down_win': int(last['player_down_win']),
                   'time_over': int(last['time_over']), 'final_turn': last['turn_internal'],
                   'ui_round': (last['turn_internal'] + 1) // 2, 'steps': result['microsteps'],
                   'wall_down': last['players']['down']['wall_hp'], 'wall_up': last['players']['up']['wall_hp']}
            fh.write(json.dumps(row, ensure_ascii=False) + '\n'); fh.flush()
            print(row, flush=True)


if __name__ == '__main__':
    main()
