"""Executable pure-query draft; official sanguo CLI/schema remain unchanged."""

import argparse
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from .game_catalog import GameCatalog, RUNTIME_MANIFEST
from .native_evidence import NativeEvidenceError
from .manifest_readable_query import ManifestReadableGameQuery as GameQuery
from .application_query import ApplicationQuery


def main(argv=None):
    parser = argparse.ArgumentParser(description="查詢有源配置／原生子條款／匿名持有／cached取得途徑；不執行對局")
    parser.add_argument("kind", choices=["card", "skill", "rule", "enemy", "name", "status", "ui_round", "prototype", "player_constraints", "target"])
    parser.add_argument("identifier")
    parser.add_argument("--star", type=int)
    parser.add_argument("--manifest", default=str(RUNTIME_MANIFEST))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.star is not None and args.kind != "card":
            raise NativeEvidenceError("--star_only_supported_for_card_queries")
        identifier = args.identifier
        if args.kind in {"card", "skill", "ui_round", "prototype", "target"}:
            if not re.fullmatch("0|[1-9][0-9]*", identifier):
                raise NativeEvidenceError("canonical_decimal_integer_identifier_required")
            identifier = int(identifier)
        bindings = "models/observed-player-inputs-bindings-20261101-v6.json"
        if args.kind == "target":
            from .target_query import TargetQuery
            answer = TargetQuery(ROOT).query(identifier, manifest=args.manifest)
        else:
            query = ApplicationQuery(GameCatalog(args.manifest, repo_root=ROOT), ROOT, bindings)
            answer = query.query(args.kind, identifier, **({"star": args.star} if args.kind == "card" else {}))
        raw = (json.dumps(answer, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8")
        if args.output is None:
            print(raw.decode("utf-8"), end="")
        else:
            target = args.output.resolve()
            if not target.is_relative_to(ROOT / "outputs"):
                raise NativeEvidenceError("draft_output_must_stay_in_project_outputs")
            if not target.parent.is_dir():
                raise NativeEvidenceError("output_parent_must_already_exist")
            with target.open("xb") as stream:
                stream.write(raw)
            print(json.dumps({"status": "written_local_only", "output": target.relative_to(ROOT).as_posix()}, ensure_ascii=False))
        return 0
    except (OSError, ValueError, KeyError) as exc:
        print(json.dumps({"status": "blocked", "reason": str(exc), "formal_status_modified": False}, ensure_ascii=False))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
