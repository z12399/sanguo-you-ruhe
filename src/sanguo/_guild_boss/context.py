"""Repository-contained, explicit portable source aliases; no ignored legacy IO."""
from pathlib import Path


def _repository():
    for initial in [Path(__file__).resolve(),Path.cwd().resolve()]:
        for p in [initial,*initial.parents]:
            if (p/'pyproject.toml').is_file() and (p/'src/sanguo').is_dir():
                return p
    raise ValueError('run_inside_the_sanguo_repository')


ROOT=_repository()
PAYLOAD_ROOT=Path(__file__).resolve().parents[3]
OWNED=set('''src/sanguo/guild_boss.py
src/sanguo/_guild_boss/__init__.py
src/sanguo/_guild_boss/context.py
src/sanguo/_guild_boss/service.py
src/sanguo/_guild_boss/report.py
src/sanguo/_guild_boss/scoring.py
src/sanguo/_guild_boss/scenario.py
src/sanguo/_guild_boss/rotation.py
src/sanguo/_guild_boss/io.py
src/sanguo/_guild_boss/runtime.py
src/sanguo/_guild_boss/runner.py
src/sanguo/_guild_boss/observer.py
src/sanguo/_guild_boss/metrics.py
src/sanguo/_guild_boss/legacy_worker.py
src/sanguo/_guild_boss/legacy_contracts.py
src/sanguo/_guild_boss/legacy_safety.py
models/guild-boss1101-cli-binding-v1.json
models/guild-boss1101-cli-binding-v2.json
models/guild-boss1101-cli-binding-v3.json
src/sanguo/_guild_boss/primary_hp.py
src/sanguo/_guild_boss/primary_hp_native.py
src/sanguo/native_oracle.py
src/sanguo/native_battle.py
src/sanguo/native_player.py
src/sanguo/native_boss.py
src/sanguo/native_replay.py
models/guild-boss1101-cli-binding-v4-primary-hp.json
models/guild-boss1101-cli-binding-v4b-primary-hp.json
models/boss-rotation-cli-binding-v5.json
models/boss-rotation-cli-binding-v6.json
models/boss-rotation-enemy-inputs-20261101-v1.json
models/boss-rotation-source-refs-20261101-v1.json
models/boss-rotation-guild1100-scenario-20261101-v1.json
models/boss-rotation-saturday1015-scenario-20261101-v1.json
evidence/boss-rotation-callback-support-20261101.json
models/guild-boss1101-scenario-v2-control.json
models/guild-boss1101-scenario-v2-odd-T.json
models/guild-boss1101-enemy-index-20261101.json
models/guild-boss1101-recorded-inputs-20261101.json
models/guild-boss1101-scenario-example-v1.json
models/guild-boss1101-recorded-scenario-v1.json
models/guild-boss1101-score-hypotheses-v1.json
models/boss-rotation-cli-binding-v7.json
src/sanguo/_guild_boss/targets.py
models/boss-rotation-enemy-inputs-20261102-v2.json
models/boss-rotation-source-refs-20261102-v2.json
src/sanguo/query.py
src/sanguo/target_query.py
models/boss-target-query-index-20261102-v1.json
models/boss-target-query-binding-20261102-v1.json
models/boss-rotation-special1000-scenario-20261102-v2.json
models/boss-rotation-special1001-scenario-20261102-v2.json
models/boss-rotation-special1002-scenario-20261102-v2.json
models/boss-rotation-special1003-scenario-20261102-v2.json
models/boss-rotation-special1004-scenario-20261102-v2.json
models/boss-rotation-special1005-scenario-20261102-v2.json
models/boss-rotation-special1010-scenario-20261102-v2.json
models/boss-rotation-special1011-scenario-20261102-v2.json
models/boss-rotation-special1012-scenario-20261102-v2.json
models/boss-rotation-special1013-scenario-20261102-v2.json
models/boss-rotation-special1014-scenario-20261102-v2.json
models/boss-focus-conditional-ledger-20261102-v2.json'''.splitlines())


def logical(name):
    p=Path(name)
    if p.is_absolute():
        p=p.resolve()
        if p.is_relative_to(PAYLOAD_ROOT):
            label=p.relative_to(PAYLOAD_ROOT).as_posix()
            if label in OWNED:return label
        if p.is_relative_to(ROOT):return p.relative_to(ROOT).as_posix()
        raise ValueError('source_must_be_inside_repository')
    if '..' in p.parts:raise ValueError('parent_source_traversal_forbidden')
    return p.as_posix()


def locate(name):
    label=logical(name)
    base=PAYLOAD_ROOT if label in OWNED else ROOT
    p=(base/label).resolve()
    if not p.is_relative_to(ROOT):raise ValueError('source_symlink_or_path_escapes_repository')
    return p


def new_output(name):
    p=Path(name)
    p=(p if p.is_absolute()else ROOT/p).resolve()
    root=(ROOT/'outputs').resolve()
    if not p.is_relative_to(root)or p==root:raise ValueError('output_must_be_new_repository_outputs_child')
    if p.exists():raise ValueError('output_directory_already_exists')
    return p

# Successor query/native cohort exact canonical sources.
OWNED.update(['evidence/boss-target-native-20261102/independent-cohort-review.json', 'evidence/boss-target-native-20261102/special1000-result.json', 'evidence/boss-target-native-20261102/special1001-result.json', 'evidence/boss-target-native-20261102/special1002-result.json', 'evidence/boss-target-native-20261102/special1003-result.json', 'evidence/boss-target-native-20261102/special1004-result.json', 'evidence/boss-target-native-20261102/special1005-result.json', 'evidence/boss-target-native-20261102/special1010-result.json', 'evidence/boss-target-native-20261102/special1011-result.json', 'evidence/boss-target-native-20261102/special1012-result.json', 'evidence/boss-target-native-20261102/special1013-result.json', 'evidence/boss-target-native-20261102/special1014-result.json', 'models/boss-focus-conditional-ledger-20261102-v3.json', 'models/boss-rotation-cli-binding-v8.json', 'models/boss-target-native-cohort-acceptance-20261102-v1.json', 'models/boss-target-query-binding-20261102-v2.json', 'models/boss-target-query-index-20261102-v2.json'])

# Current mechanism query closure; historical source paths remain declared.
OWNED.update(['evidence/saturday1005-growth-export-20261102/A-result.json', 'evidence/saturday1005-growth-export-20261102/B1-result.json', 'evidence/saturday1005-growth-export-20261102/independent-acceptance.json', 'models/boss-rotation-cli-binding-v9.json', 'models/boss-target-mechanism-extensions-20261102-v1.json', 'models/boss-target-query-binding-20261102-v3.json', 'models/boss-target-query-index-20261102-v3.json', 'models/reviewed-mechanism-extension-20261102-v1.json', 'models/reviewed-mechanism-extension-registry.schema.json', 'models/reviewed-mechanism-extension.schema.json', 'models/saturday1005-growth-export-acceptance-20261102-v1.json', 'models/saturday1005-growth-export-preregistration-20261102-v1.json', 'src/sanguo/target_mechanism_extensions.py'])
