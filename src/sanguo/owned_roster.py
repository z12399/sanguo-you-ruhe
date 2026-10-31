"""Anonymize a bounded live owned-Card snapshot into complete model inputs.

The collector's raw UIDs, pointers, maps and bytes remain local. Public output
retains only gameplay fields, fresh snapshot-local ordinals and provenance.
This module does not read process memory or establish server/deck legality.
"""

import argparse
from collections import Counter
from datetime import datetime
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import struct

from .game_catalog import GameCatalog, RUNTIME_MANIFEST
from .loadout_model import LoadoutModel
from .native_player import INT_OFFSETS, validate_player_json


SOURCE = {"file": "src/sanguo/owned_roster.py", "sha256": sha256(Path(__file__).read_bytes()).hexdigest()}


class OwnedRosterError(ValueError):
    pass


def _source(reference):
    if (not isinstance(reference, dict) or set(reference) != {"file", "bytes", "sha256"}
            or not isinstance(reference["file"], str) or not reference["file"]
            or type(reference["bytes"]) is not int or reference["bytes"] < 1
            or not isinstance(reference["sha256"], str)
            or re.fullmatch(r"[0-9a-f]{64}", reference["sha256"]) is None):
        raise OwnedRosterError("An exact file/bytes/SHA-256 source reference is required")
    return dict(reference)


def build_owned_roster(snapshot, catalog, *, snapshot_id, raw_source):
    if not isinstance(snapshot_id, str) or re.fullmatch(r"[A-Za-z0-9:_-]{1,80}", snapshot_id) is None:
        raise OwnedRosterError("A snapshot-local research ID is required")
    source = _source(raw_source)
    if not isinstance(snapshot, dict) or not isinstance(snapshot.get("nodes"), list) or not snapshot["nodes"]:
        raise OwnedRosterError("A nonempty, validated owned-Card snapshot is required")
    try:
        recorded = datetime.fromisoformat(snapshot["recorded_at_utc"])
    except (KeyError, TypeError, ValueError) as exc:
        raise OwnedRosterError("An explicit source timestamp is required") from exc
    if recorded.utcoffset() is None:
        raise OwnedRosterError("Source timestamp needs an explicit timezone")
    if snapshot.get("memory_writes_or_native_calls") is not False or snapshot.get("account_identity_exported") is not False:
        raise OwnedRosterError("Snapshot must attribute read-only collection and identity isolation")
    for field in ("max_cost", "slots_raw"):
        if type(snapshot.get(field)) is not int or not 1 <= snapshot[field] < 1 << 31:
            raise OwnedRosterError("Explicit positive client deck limits are required")
    try:
        header = bytes.fromhex(snapshot["map_header_hex"])
    except (KeyError, TypeError, ValueError) as exc:
        raise OwnedRosterError("Validated Card map header is missing") from exc
    if len(header) != 24 or struct.unpack_from("<Q", header, 16)[0] != len(snapshot["nodes"]):
        raise OwnedRosterError("Card map size and snapshot cardinality differ")
    private_ids = set()
    cards = []
    for node in snapshot["nodes"]:
        if not isinstance(node, dict) or type(node.get("uid")) is not int or not 0 < node["uid"] < 1 << 64:
            raise OwnedRosterError("Invalid private Card map key")
        if node["uid"] in private_ids:
            raise OwnedRosterError("Duplicate private Card identity cannot be anonymized as separate instances")
        private_ids.add(node["uid"])
        try:
            payload = bytes.fromhex(node["payload_hex"])
        except (KeyError, TypeError, ValueError) as exc:
            raise OwnedRosterError("Invalid private Card payload") from exc
        if len(payload) != 0x40 or struct.unpack_from("<Q", payload)[0] != node["uid"]:
            raise OwnedRosterError("Card map key/payload identity mismatch")
        values = {key: struct.unpack_from("<i", payload, offset)[0] for key, offset in INT_OFFSETS.items()}
        values.update(attack=struct.unpack_from("<f", payload, 0xC)[0], hp=struct.unpack_from("<f", payload, 0x10)[0],
                      locked=struct.unpack_from("<H", payload, 0x38)[0])
        if any(not math.isfinite(values[key]) for key in ("attack", "hp")):
            raise OwnedRosterError("Nonfinite owned-card numeric input")
        cards.append((node["uid"], values, struct.unpack_from("<H", payload, 0x3A)[0]))
    constraints = LoadoutModel(catalog)
    public = []
    for ordinal, (_, values, unnamed) in enumerate(sorted(cards, key=lambda row: row[0]), 1):
        # This preserves distinctness/equality, not the original UID value or hash.
        payload = validate_player_json({"uid": ordinal, **values})
        card = catalog.cards.get(str(payload["id"]))
        if card is None:
            raise OwnedRosterError("Owned template is absent from the selected configuration")
        spec = {"card_id": payload["id"], "level": payload["level"], "stars": payload["stars"],
                "evolve": payload["evolve"], "inscription_skill_id": payload["inscription"],
                "rune_skill_id": payload["rune"], "skin_id": payload["skin"], "input_source": snapshot_id}
        assessment = constraints.assess(spec)
        blockers = (["Unknown live Card+0x3a field is not represented by the fourteen JSON fields"] if unnamed else [])
        public.append({"instance_id": f"{snapshot_id}:card:{ordinal:03}",
            "template_id": payload["id"], "template_name": card["attributes"]["Name"],
            "player_json": payload,
            "input_source": {"kind": "anonymized_player_snapshot", "anonymized_uid": True,
                "description": f"{snapshot_id}; observed owned-Card payload with UID replaced by a snapshot-local ordinal"},
            "ownership": {"value": True, "status": "observed_client_inventory", "source": snapshot_id},
            "client_constraints": {"status": assessment["status"], "violations": assessment["violations"],
                "all_assessed_constraints_passed": assessment["all_known_constraints_passed"], "player_legal": None},
            "unnamed_u16_at_0x3a": {"value": unnamed, "semantics": "Unknown", "source": "live Card payload"},
            "full_json_initialization_blockers": blockers})
    return {"schema_version": "1.0", "kind": "anonymized_observed_owned_roster", "id": snapshot_id,
        "recorded_at": recorded.isoformat(), "domain": "observed_player_snapshot",
        "scope": dict(catalog.scope), "configuration_manifest_sha256": catalog.provenance["manifest_sha256"],
        "source": source, "builder_source": dict(SOURCE),
        "privacy": {"original_uid_exported": False, "original_uid_hash_exported": False,
                    "process_addresses_exported": False, "account_identity_exported": False,
                    "instance_ids_are_snapshot_local": True},
        "client_deck_limits": {"max_cost": snapshot["max_cost"], "slots_raw": snapshot["slots_raw"],
            "status": "observed_named_ClientInfoManager_fields", "source": snapshot_id},
        "counts": {"instances": len(public), "distinct_templates": len({row["template_id"] for row in public}),
            "levels": dict(sorted(Counter(row["player_json"]["level"] for row in public).items())),
            "evolve": dict(sorted(Counter(row["player_json"]["evolve"] for row in public).items())),
            "with_inscription": sum(bool(row["player_json"]["inscription"]) for row in public),
            "with_rune": sum(bool(row["player_json"]["rune"]) for row in public),
            "with_skin": sum(bool(row["player_json"]["skin"]) for row in public),
            "constraint_violation_instances": sum(bool(row["client_constraints"]["violations"]) for row in public),
            "unknown_json_field_instances": sum(bool(row["full_json_initialization_blockers"]) for row in public)},
        "cards": public, "legal_deck_or_strategy_recommendations": [],
        "limitations": ["Ownership is observed in this client snapshot, not inferred from CardGuide or template type.",
            "Snapshot-local ordinals must not be matched across captures without separate private identity evidence.",
            "No original account/Card UID or its hash appears in exported card identities.",
            "Selected battle deck order, player/side HP, strategy and mode inputs are separate evidence.",
            "Client constraint checks and observed ownership do not prove complete live loadout/deck acceptance."]}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Convert local private owned-card data to anonymous full model inputs")
    parser.add_argument("--private-snapshot", type=Path, required=True)
    parser.add_argument("--snapshot-id", required=True)
    parser.add_argument("--manifest", type=Path, default=RUNTIME_MANIFEST)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        if args.output.exists():
            raise OwnedRosterError("Output already exists; preserve prior capture")
        raw = args.private_snapshot.read_bytes()
        reference = {"file": args.private_snapshot.as_posix(), "bytes": len(raw), "sha256": sha256(raw).hexdigest()}
        roster = build_owned_roster(json.loads(raw.decode("utf-8")), GameCatalog(args.manifest),
                                   snapshot_id=args.snapshot_id, raw_source=reference)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("xb") as output:
            output.write((json.dumps(roster, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8"))
        print(json.dumps({"output": str(args.output), "counts": roster["counts"], "original_uid_exported": False}, ensure_ascii=False))
        return 0
    except (OSError, ValueError) as exc:
        print(json.dumps({"status": "blocked", "reason": str(exc)}, ensure_ascii=False))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
