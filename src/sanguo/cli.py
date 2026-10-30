"""Local/cloud CLI. Real-game simulation remains blocked until an adapter is validated."""

import argparse
import json
from pathlib import Path

from . import __version__


def emit(value):
    print(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False))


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
        "reason": "尚無通過實戰回放驗證的遊戲規則組與適配器；不允許產生真實勝率或推薦。",
        "rule_count": len(rules), "unresolved_rules": unresolved,
        "next_evidence": ["指定平台、伺服器、客戶端版本及資料取得日期",
                          "少量基礎卡的完整屬性與技能畫面",
                          "同一版本的完整戰鬥設定與逐步事件觀測"],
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
    args = parser.parse_args(argv)
    try:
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
