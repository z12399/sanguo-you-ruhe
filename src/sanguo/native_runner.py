"""Strict scenario adapter to the original offline client combat implementation."""

from hashlib import sha256
import json
from pathlib import Path

from .native_battle import NativeBattle
from .native_oracle import NativeOracleError

RUNNER_SOURCE = {"file": "src/sanguo/native_runner.py", "sha256": sha256(Path(__file__).read_bytes()).hexdigest()}


class NativeScenarioError(ValueError):
    pass


CARD_KEYS = {"card_id", "level", "stars", "inscription_skill_id", "rune_skill_id", "skin_id"}
SIDE_KEYS = {"wall_hp", "cards", "extra_cards", "extra_skill_ids", "strategy"}
SCENARIO_KEYS = {"id", "domain", "description", "input_source", "configuration", "random_tape",
                 "max_native_turns", "max_steps", "sides", "special_info", "assumptions"}


def _exact(value, keys, where):
    if not isinstance(value, dict) or set(value) != keys:
        raise NativeScenarioError(f"{where} requires exactly these fields: {sorted(keys)}")


def _integer(value, minimum, maximum, where):
    if type(value) is not int or not minimum <= value <= maximum:
        raise NativeScenarioError(f"{where} requires an integer in {minimum}..{maximum}")


def _card(value, where):
    _exact(value, CARD_KEYS, where)
    for name in CARD_KEYS:
        _integer(value[name], 1 if name in {"card_id", "level", "stars"} else 0, (1 << 31)-1, where + "." + name)


def validate_scenario(scenario):
    if not isinstance(scenario, dict) or set(scenario)-SCENARIO_KEYS:
        raise NativeScenarioError("Unsupported native scenario fields")
    required = SCENARIO_KEYS - {"description", "special_info", "assumptions"}
    if not required <= set(scenario):
        raise NativeScenarioError("Native scenario is missing explicit inputs")
    if scenario["domain"] != "hypothesis":
        raise NativeScenarioError("Native scenarios remain domain=hypothesis until live calibration")
    for field in ("id", "input_source"):
        if not isinstance(scenario[field], str) or not scenario[field].strip():
            raise NativeScenarioError(field + " must identify the scenario and its input source")
    config = scenario["configuration"]
    _exact(config, {"manifest", "sha256"}, "configuration")
    if not isinstance(config["manifest"], str) or not isinstance(config["sha256"], str) or len(config["sha256"]) != 64:
        raise NativeScenarioError("Configuration requires a manifest path and exact SHA-256")
    _integer(scenario["max_native_turns"], 1, 180, "max_native_turns")
    _integer(scenario["max_steps"], 1, 1_000_000, "max_steps")
    tape = scenario["random_tape"]
    if not isinstance(tape, list) or not tape:
        raise NativeScenarioError("Explicit nonempty native random tape required; no seed substitution")
    for value in tape:
        _integer(value, 1, 100, "random_tape byte")
    _exact(scenario["sides"], {"down", "up"}, "sides")
    for side, spec in scenario["sides"].items():
        _exact(spec, SIDE_KEYS, "sides." + side)
        _integer(spec["wall_hp"], 1, (1 << 31)-1, side + ".wall_hp")
        for field in ("cards", "extra_cards"):
            if not isinstance(spec[field], list):
                raise NativeScenarioError(side + "." + field + " must be an ordered array")
            if field == "extra_cards" and len(spec[field]) > 5:
                raise NativeScenarioError("At most five preplaced cards per side")
            for index, card in enumerate(spec[field]):
                _card(card, f"{side}.{field}[{index}]")
        if not (spec["cards"] or spec["extra_cards"] or scenario.get("special_info")):
            raise NativeScenarioError("Each side needs a card source")
        if not isinstance(spec["extra_skill_ids"], list):
            raise NativeScenarioError("extra_skill_ids must be an explicit ordered array")
        for identifier in spec["extra_skill_ids"]:
            _integer(identifier, 1, (1 << 31)-1, "extra_skill_ids")
        if spec["extra_skill_ids"]:
            raise NativeScenarioError(
                "Blocked nonempty extra_skill_ids: original initExtraSkill requires a valid current-skill "
                "iterator; a supported pre-battle producer is unresolved")
        if spec["strategy"] is not None:
            _exact(spec["strategy"], {"id", "level", "round_gate"}, side + ".strategy")
            for key, minimum in (("id", 1), ("level", 1), ("round_gate", 0)):
                _integer(spec["strategy"][key], minimum, 180 if key == "round_gate" else (1 << 31)-1, "strategy." + key)
    if scenario.get("special_info") is not None:
        _exact(scenario["special_info"], {"member", "node_path"}, "special_info")
        if any(not isinstance(value, str) or not value for value in scenario["special_info"].values()):
            raise NativeScenarioError("SpecialInfo must reference a manifest XML node")
        if any(side["extra_cards"] for side in scenario["sides"].values()):
            raise NativeScenarioError("Choose manifest SpecialInfo ExtraCards or explicit preplaced vectors")


def run_native_scenario(scenario, *, library, repository=Path.cwd(), backend_factory=NativeBattle):
    """Run explicit inputs, preserving native results and unresolved scope.

    No score, UI-round alignment, live legality or damage attribution is inferred
    from raw native flags or function-entry observation counts.
    """
    validate_scenario(scenario)
    repository = Path(repository).resolve()
    path = Path(scenario["configuration"]["manifest"])
    path = (path if path.is_absolute() else repository/path).resolve()
    if not path.is_relative_to(repository):
        raise NativeScenarioError("Configuration manifest must remain inside the repository")
    manifest_bytes = path.read_bytes()
    if sha256(manifest_bytes).hexdigest() != scenario["configuration"]["sha256"]:
        raise NativeScenarioError("Scenario configuration manifest hash differs")
    if not library:
        raise NativeScenarioError("A local frozen game library is required")
    backend = None
    source = {"file": path.relative_to(repository).as_posix(), "sha256": sha256(manifest_bytes).hexdigest()}
    common = {"domain": "hypothesis", "scenario_id": scenario["id"], "game_validated": False,
              "runner_source": dict(RUNNER_SOURCE),
              "input_source": scenario["input_source"], "configuration": source,
              "scenario_sha256": sha256(json.dumps(scenario, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest(),
              "recommendations": [], "score_mapping_implemented": False}
    try:
        backend = backend_factory(library, repository, manifest=path)
        backend.load_combat_config()
        def instantiate(card):
            return backend.create_card(card["card_id"], level=card["level"], stars=card["stars"],
                blessing1=card["inscription_skill_id"], blessing2=card["rune_skill_id"], skin=card["skin_id"])
        sides = [scenario["sides"][name] for name in ("down", "up")]
        cards = [[instantiate(card) for card in side["cards"]] for side in sides]
        extras = tuple(tuple(instantiate(card) for card in side["extra_cards"]) for side in sides)
        options = {"tape": bytes(scenario["random_tape"]), "max_turns": scenario["max_native_turns"],
                   "wall_hp": tuple(side["wall_hp"] for side in sides), "extra_cards": extras,
                   "extra_skills": tuple(side["extra_skill_ids"] for side in sides),
                   "strategies": tuple(side["strategy"] for side in sides)}
        if scenario.get("special_info") is not None:
            options["special_info"] = scenario["special_info"]
        backend.initialize_battle(cards[0], cards[1], **options)
        native = backend.run(max_steps=scenario["max_steps"])
        if native.get("status") != "native_battle_end" or not native.get("snapshots") or not native["snapshots"][-1].get("battle_end"):
            raise NativeOracleError("Native execution did not reach its own terminal predicate")
        return {**common, "status": "completed", "native": native, "receipt": backend.receipt(),
                "assumptions": scenario.get("assumptions", []),
                "limitations": ["Original client combat code under an isolated emulator; not live-server calibration.",
                                "Native turns, raw outcome flags and observations are retained without invented UI/score mappings.",
                                "Card/inscription/rune IDs are explicit battle inputs, not a proof of player acquisition or deck legality."]}
    except Exception as exc:
        return {**common, "status": "failed", "reason": str(exc), "error_type": type(exc).__name__,
                "receipt": backend.receipt() if backend is not None else None, "native": None}
