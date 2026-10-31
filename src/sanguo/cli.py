"""Local/cloud CLI. Real-game simulation remains blocked until an adapter is validated."""

import argparse
import json
import os
from pathlib import Path

from . import __version__


def emit(value):
    print(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False))


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def model_output(result, output):
    if output is not None:
        output.parent.mkdir(parents=True, exist_ok=True)
        with output.open("x", encoding="utf-8", newline="\n") as stream:
            json.dump(result, stream, ensure_ascii=False, indent=2, allow_nan=False)
            stream.write("\n")
    emit(result)


def readiness(data_dir: Path) -> dict:
    from .data import load_dataset, validate_dataset
    dataset = load_dataset(data_dir)
    errors = validate_dataset(dataset)
    rules = dataset.get("rules", [])
    unresolved = [{"id": r.get("id"), "question": r.get("question"),
                   "status": r.get("status"), "conflicts_with": r.get("conflicts_with", [])}
                  for r in rules if r.get("status") != "Verified" or r.get("conflicts_with")
                  or not isinstance(r.get("scope"), dict) or not all(r["scope"].values())]
    return {
        "project_version": __version__, "data_valid": not errors, "validation_errors": errors,
        "real_game_ready": False, "verified_game_adapter": False,
        "executable_model_available": True, "conditional_search": True,
        "native_combat_backend": True,
        "native_model_command": "native-run --scenario models/native-core-example-v1.json --output outputs/native-example.json",
        "native_configuration_manifest": "evidence/client-resources/runtime-cache-google-20261031/manifest.json",
        "reason": "原生核心及完整Card／Replay可執行明示輸入，已有局部實場條件對照；各模式輸入、效果互動及整體實服驗收仍有缺口，正式規則保持Unknown。",
        "executable_model_command": "native-run --scenario models/native-core-example-v1.json --output outputs/native-example.json",
        "rule_count": len(rules), "unresolved_rules": unresolved,
        "next_evidence": ["有來源的各模式完整初始Card／BP、selector、亂數帶及未閉合producer",
                          "未覆蓋效果／數值互動的原生差分與邊界案例",
                          "更多預先固定條件的逐事件／跨模式保留對局，以及伺服器積分公式"],
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="三國又如何：資料與機制分析基礎")
    parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(dest="command", required=True)
    for command in ("validate", "readiness", "simulate"):
        p = sub.add_parser(command)
        p.add_argument("--data", type=Path, default=Path("data"))
    p = sub.add_parser("build-db")
    p.add_argument("--data", type=Path, default=Path("data"))
    p.add_argument("--output", type=Path, default=Path("outputs/game.sqlite"))
    p = sub.add_parser("synthetic-demo")
    p.add_argument("--seed", type=int, default=7)
    p = sub.add_parser("skill-probe", help="驗算指定來源的局部公式；不執行實戰")
    p.add_argument("--data", type=Path, default=Path("data"))
    p.add_argument("--claim", required=True)
    p.add_argument("--var", action="append", default=[], metavar="NAME=VALUE")
    p = sub.add_parser("native-run", help="以凍結客戶端原生戰鬥程式執行明示場景")
    p.add_argument("--scenario", type=Path, required=True)
    p.add_argument("--library", type=Path, default=os.environ.get("SANGUO_NATIVE_LIBRARY"))
    p.add_argument("--output", type=Path, required=True, help="保存完整新結果；不覆寫既有檔案")
    for command in ("model-run", "model-search", "model-compare"):
        p = sub.add_parser(command, help="執行／搜尋／比對明示假說遊戲模型")
        p.add_argument("--scenario", type=Path, default=Path("models/caozhi-owned-v1.json"))
        p.add_argument("--output", type=Path, help="另存新JSON檔；拒絕覆寫既有結果")
        p.add_argument("--overrides", type=Path, help="JSON物件；遞迴合併物件、完整替換清單")
        if command != "model-search":
            p.add_argument("--seed", type=int, default=0)
        if command == "model-run":
            p.add_argument("--no-trace", action="store_true")
        elif command == "model-search":
            from .model_analysis import OBJECTIVES
            p.add_argument("--side", choices=("player", "enemy"), default="player")
            p.add_argument("--pool", nargs="+", help="可用模板ID，重複ID代表持有副本數")
            p.add_argument("--deck-size", type=int)
            p.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2, 3, 4])
            p.add_argument("--budget", type=int, default=100, help="所有候選×seed×variant的總執行上限")
            p.add_argument("--objective", choices=OBJECTIVES, default="damage")
            variants_group = p.add_mutually_exclusive_group()
            variants_group.add_argument("--variants", type=Path, help="[{id,overrides,hypothesis_variant?}]；每候選在每種假說下均執行")
            variants_group.add_argument("--variant", action="append", default=[], help="加入scenario已宣告分支，保留原模型作對照；可重複指定")
            p.add_argument("--top", type=int, default=10)
            p.add_argument("--candidate-strategy", choices=("auto", "enumerate", "sample"), default="auto")
            p.add_argument("--candidate-seed", type=int, default=0, help="限定預算時用此種子抽取不同組合；與戰鬥seed分開")
        else:
            p.add_argument("--result", type=Path, help="重用既有model-run結果，取代重新執行")
            group = p.add_mutually_exclusive_group(required=True)
            group.add_argument("--constraints", type=Path, help="明確的模型測量約束JSON")
            group.add_argument("--observations", type=Path, help="正式observations批次JSON")
            p.add_argument("--observation", help="指定正式觀測ID；批次多於一筆時必填")
            p.add_argument("--hud-as-wall", action="store_true", help="明示假設：把HUD心形值映射至模型wall_hp")
            p.add_argument("--ui-float32", action="store_true", help="卡面attack/hp採用模型display_attack/display_hp；保留來源真值及內部數值")
    args = parser.parse_args(argv)
    try:
        if args.command == "native-run":
            from .native_runner import run_native_scenario
            if args.output.exists():
                raise ValueError("輸出已存在；拒絕覆寫原生執行結果。")
            result = run_native_scenario(read_json(args.scenario), library=args.library)
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with args.output.open("x", encoding="utf-8", newline="\n") as stream:
                json.dump(result, stream, ensure_ascii=False, indent=2, allow_nan=False)
                stream.write("\n")
            native = result.get("native") or {}
            emit({"status": result["status"], "scenario_id": result["scenario_id"],
                  "game_validated": False, "native_microsteps": native.get("microsteps"),
                  "reason": result.get("reason"), "output": str(args.output)})
            return 0 if result["status"] == "completed" else 2
        if args.command == "validate":
            from .data import load_dataset, validate_dataset
            dataset = load_dataset(args.data)
            errors = validate_dataset(dataset)
            emit({"valid": not errors, "errors": errors,
                  "record_counts": {k: len(v) for k, v in dataset.items()}})
            return 1 if errors else 0
        if args.command == "build-db":
            from .data import build_sqlite
            emit({"output": str(args.output), "record_counts": build_sqlite(args.data, args.output)})
            return 0
        if args.command == "synthetic-demo":
            from .engine import synthetic_demo
            emit(synthetic_demo(seed=args.seed))
            return 0
        if args.command == "skill-probe":
            from .data import load_dataset
            from .probes import evaluate_formula_claim
            variables = {}
            for item in args.var:
                name, separator, value = item.partition("=")
                if not separator or not name.strip() or not value.strip() or name in variables:
                    raise ValueError("每個 --var 必須是唯一的 NAME=VALUE")
                variables[name] = value
            emit(evaluate_formula_claim(load_dataset(args.data), args.claim, variables))
            return 0
        if args.command == "model-run":
            from .model_analysis import run_model
            result = run_model(read_json(args.scenario), seed=args.seed,
                               overrides=read_json(args.overrides) if args.overrides else None,
                               trace=not args.no_trace)
            model_output(result, args.output)
            return 0 if result.get("status") == "completed" else 2
        if args.command == "model-search":
            from .model_analysis import search_model
            variants = (read_json(args.variants) if args.variants else
                        [{"id": "declared-model", "overrides": {}}] +
                        [{"id": name, "hypothesis_variant": name, "overrides": {}} for name in args.variant])
            result = search_model(read_json(args.scenario), side=args.side, pool=args.pool,
                                  deck_size=args.deck_size, seeds=args.seeds, budget=args.budget,
                                  objective=args.objective,
                                  variants=variants,
                                  top_k=args.top, candidate_strategy=args.candidate_strategy,
                                  candidate_seed=args.candidate_seed,
                                  base_overrides=read_json(args.overrides) if args.overrides else None)
            model_output(result, args.output)
            return 0 if result["status"] == "completed" else 2
        if args.command == "model-compare":
            from .model_analysis import run_model, compare_constraints, constraints_from_observation
            if args.result and args.overrides:
                raise ValueError("重用--result時不能再指定--overrides。")
            result = (read_json(args.result) if args.result else
                      run_model(read_json(args.scenario), seed=args.seed,
                                overrides=read_json(args.overrides) if args.overrides else None))
            if args.constraints:
                constraints = read_json(args.constraints)
            else:
                observations = read_json(args.observations)
                records = observations.get("records", [])
                if args.observation:
                    records = [row for row in records if row.get("id") == args.observation]
                if len(records) != 1:
                    raise ValueError("必須唯一指定一個存在的--observation。")
                constraints = constraints_from_observation(records[0], hud_as_wall=args.hud_as_wall)
            comparison = compare_constraints(result, constraints, native_card_label_projection=args.ui_float32)
            model_output(comparison, args.output)
            return 0 if comparison["all_constraints_matched"] else 2
        result = readiness(args.data)
        if args.command == "simulate":
            result["status"] = "blocked"
        emit(result)
        return 2 if args.command == "simulate" else (1 if result["validation_errors"] else 0)
    except (ValueError, TypeError, OSError, KeyError) as exc:
        emit({"status": "error", "message": str(exc)})
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
