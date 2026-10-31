"""Explicit response-field binding for the packaged native boss initializer.

This adapter never substitutes XML baseHP for a missing response value. The
original native initializer applies the tuple; this subclass only supplies and
reads back its documented ABI, without overriding any native machine code.
"""

from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import json

from .native_battle import NativeBattle, _guard_mutation
from .native_oracle import NativeOracleError


SOURCE_SHA256 = sha256(Path(__file__).read_bytes()).hexdigest()
PRODUCERS = {
    "special_boss_response": {"fields": ("0x14", "0x18"),
                              "tuple_fields": ("0x14", "0x18", "0x18"),
                              "entry_va": "0x7c0a60", "call_va": "0x7c0cbc"},
    "guild_boss_response": {"fields": ("0x14", "0x27c", "0x280"),
                            "tuple_fields": ("0x14", "0x27c", "0x280"),
                            "entry_va": "0x7c19c4", "call_va": "0x7c1d14"},
    "guild_instance_response": {"fields": ("0x14", "0x18", "0x1c"),
                                "tuple_fields": ("0x14", "0x18", "0x1c"),
                                "entry_va": "0x7c87c0", "call_va": "0x7c8a18"},
}


def parse_boss_initialization(value, *, enemy_count):
    """Strict explicit fields, not a fabricated complete network response."""
    if not isinstance(value, dict) or set(value) != {"producer", "response_fields", "expected_card_id", "input_source"}:
        raise NativeOracleError("Boss initialization requires producer/response_fields/expected_card_id/input_source")
    producer = PRODUCERS.get(value["producer"]) if isinstance(value["producer"], str) else None
    if producer is None:
        raise NativeOracleError("Unsupported boss response producer")
    fields = value["response_fields"]
    if not isinstance(fields, dict) or set(fields) != set(producer["fields"]):
        raise NativeOracleError("Boss response fields do not match the selected native producer")
    if any(type(number) is not int or not -(1 << 31) <= number < 1 << 31 for number in fields.values()):
        raise NativeOracleError("Boss response fields must be signed32 integers")
    if type(enemy_count) is not int or enemy_count < 1:
        raise NativeOracleError("Boss initialization requires a nonempty primary enemy deck")
    position, gate, hp = (fields[key] for key in producer["tuple_fields"])
    if not 0 <= position < enemy_count:
        raise NativeOracleError("Boss position does not select a primary enemy card")
    if not 1 <= hp < 1 << 31:
        raise NativeOracleError("Boss card HP input must be positive signed32")
    if type(value["expected_card_id"]) is not int or not 1 <= value["expected_card_id"] < 1 << 31:
        raise NativeOracleError("Boss expected_card_id must be a positive signed32 ID")
    if not isinstance(value["input_source"], dict) or not value["input_source"]:
        raise NativeOracleError("Boss response fields need explicit source attribution")
    try:
        json.dumps(value["input_source"], allow_nan=False)
    except (TypeError, ValueError) as exc:
        raise NativeOracleError("Boss input source must be finite JSON-compatible data") from exc
    return {"producer": value["producer"], "response_fields": deepcopy(fields),
            "expected_card_id": value["expected_card_id"], "input_source": deepcopy(value["input_source"]),
            "source_status": "explicit_input_not_independently_verified_server_response",
            "native_tuple": {"position": position, "nonnegative_gate": gate, "card_hp": hp},
            "producer_code": deepcopy(producer)}


def mode_encounter_requirements(encounter):
    """Expose the remaining response boundary of the 20 mode configurations."""
    resource = encounter.get("resource")
    producer = {"SpecialBossLevelInfo": "special_boss_response", "GuildBossLevelInfo": "guild_boss_response",
                "GuildInstanceLevelInfo": "guild_instance_response"}.get(resource)
    if producer is None or not encounter.get("mode_fields"):
        raise NativeOracleError("Encounter is not a supported boss/mode configuration")
    return {"encounter_id": encounter["id"], "resource": resource, "status": "blocked_missing_response_fields",
            "config_scope": deepcopy(encounter.get("scope")), "source": deepcopy(encounter.get("source")),
            "mode_fields": deepcopy(encounter["mode_fields"]), "response_producer": producer,
            "required_response_field_offsets": list(PRODUCERS[producer]["fields"]),
            "automatic_tuple": None,
            "limit_turn_binding": ("positive selected config limitTurn * 2 native turns"
                                   if resource != "GuildBossLevelInfo" else
                                   "onWebGuildBossStart selects BossShowInfoManager.getBossShowInfo; selected SpecialBoss config ID remains external input"),
            "unknown": ["No actual response tuple is supplied by these XML files",
                        "XML baseHP is not proved to produce response HP",
                        "Response-selected enemy cards/side information may override configuration candidates",
                        "Mode scoring, bonus skill inputs and rewards are outside this initializer"]}


class NativeBossBattle(NativeBattle):
    """Supply the exact native initPlayers tuple, then verify before start."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.boss_initialization = None
        self.boss_baselines = None
        self.boss_readbacks = []
        self.boss_native_call_count = 0
        self.boss_initial_instance = None
        self._boss_binding_in_progress = False

    @_guard_mutation
    def initialize_battle(self, player_down, player_up, *, boss_initialization, tape,
                          max_turns, wall_hp, strategies, extra_skills=((), ()),
                          extra_cards=((), ()), special_info=None):
        if self.logic is not None or self._boss_binding_in_progress:
            raise NativeOracleError("Boss initialization is already in progress or complete")
        if not isinstance(player_up, (list, tuple)):
            raise NativeOracleError("Boss initialization requires an explicit primary enemy vector")
        prepared = parse_boss_initialization(boss_initialization, enemy_count=len(player_up))
        if any(card not in self.cards for card in (*player_down, *player_up)):
            raise NativeOracleError("Boss decks must contain owned native Card objects")
        position = prepared["native_tuple"]["position"]
        if self.card_inputs[player_up[position]]["card_id"] != prepared["expected_card_id"]:
            raise NativeOracleError("Boss response position selects a different card ID")
        self.boss_initialization = prepared
        # Native BattleCard constructor probes establish pre-override AT/HP.
        # They are not inserted into either player, and no skill exec is called.
        def baseline(card):
            instance = self.create_battle_card(card)
            result = self.card_snapshot(instance)
            result["hp_base"] = self._signed_call(0x9DB27C, instance)
            return result

        self.boss_baselines = [[baseline(card) for card in deck] for deck in (player_down, player_up)]
        self._boss_binding_in_progress = True
        try:
            return super().initialize_battle(player_down, player_up, tape=tape, max_turns=max_turns,
                wall_hp=wall_hp, strategies=strategies, extra_skills=extra_skills,
                extra_cards=extra_cards, special_info=special_info)
        finally:
            self._boss_binding_in_progress = False

    def _call(self, target, *arguments, **options):
        if self._boss_binding_in_progress and target == 0x9D6C88:
            if self.boss_native_call_count or len(arguments) != 6 or tuple(arguments[3:]) != (-1, -1, -1):
                raise NativeOracleError("Unexpected base native initializer ABI")
            values = self.boss_initialization["native_tuple"]
            applied = (*arguments[:3], values["position"], values["nonnegative_gate"], values["card_hp"])
            outcome = super()._call(target, *applied, **options)
            self.boss_native_call_count += 1
            self._verify_boss_readback(arguments[0], "after_original_initPlayers")
            return outcome
        if self._boss_binding_in_progress and target == 0x9D71D8:
            if self.boss_native_call_count != 1:
                raise NativeOracleError("Boss tuple was not applied exactly once")
            self._verify_boss_readback(arguments[0], "before_original_start")
        return super()._call(target, *arguments, **options)

    def _verify_boss_readback(self, logic, stage):
        wanted, oracle = self.boss_initialization["native_tuple"], self.oracle
        position, gate, hp = wanted["position"], wanted["nonnegative_gate"], wanted["card_hp"]
        native_position = super()._call(0x9D70D4, logic) & 0xFFFFFFFF
        native_tracked_hp = super()._call(0x9D70DC, logic) & 0xFFFFFFFF
        native_tracked_hp = native_tracked_hp if native_tracked_hp < 1 << 31 else native_tracked_hp - (1 << 32)
        if (native_position != position or native_tracked_hp != gate
                or oracle.read32(logic + 0x30, signed=True) != hp
                or oracle.uc.mem_read(logic + 0x42, 1)[0] != 1):
            raise NativeOracleError("Native boss logic tuple differs from explicit response fields")
        sides = []
        for side_index in (0, 1):
            player = oracle.read64(logic + side_index * 8)
            deck = self._pointer_deque(player + 8)
            baselines = self.boss_baselines[side_index]
            if len(deck) != len(baselines):
                raise NativeOracleError("Native boss primary deck count differs")
            for index, (instance, before) in enumerate(zip(deck, baselines)):
                card = self.card_snapshot(instance)
                flagged = bool(oracle.uc.mem_read(instance + 0x20, 1)[0])
                hp_base = self._signed_call(0x9DB27C, instance)
                selected = side_index == 1 and index == position and gate >= 0
                expected_hp = hp if selected else before["hp"]
                expected_hp_base = hp if selected else before["hp_base"]
                expected_max_hp = before["max_hp"]
                if (flagged != selected or card["attack"] != before["attack"]
                        or card["hp"] != expected_hp or card["max_hp"] != expected_max_hp
                        or hp_base != expected_hp_base):
                    detail = {"side_index": side_index, "index": index, "flagged": flagged,
                              "selected": selected, "native": card, "baseline": before,
                              "native_hp_base": hp_base, "expected_hp": expected_hp,
                              "expected_hp_base": expected_hp_base, "expected_max_hp": expected_max_hp}
                    self.boss_readbacks.append({"stage": stage, "passed": False, "mismatch": detail})
                    raise NativeOracleError("Native boss AT/HP/flag override does not match initializer ordering: " + repr(detail))
                if side_index == 1 and index == position:
                    if card["card_id"] != self.boss_initialization["expected_card_id"]:
                        raise NativeOracleError("Native boss position/card ID differs")
                    self.boss_initial_instance = instance
                sides.append({"side": "down" if side_index == 0 else "up", "primary_index": index,
                              "native_instance": hex(instance), "card_id": card["card_id"],
                              "boss_flag": flagged, "attack": card["attack"], "hp": card["hp"],
                              "hp_base": hp_base, "max_hp": card["max_hp"], "baseline_attack": before["attack"],
                              "baseline_hp": before["hp"], "baseline_hp_base": before["hp_base"],
                              "baseline_max_hp": before["max_hp"]})
        self.boss_readbacks.append({"stage": stage, "passed": True, "native_position": native_position,
                                   "native_tracked_hp": native_tracked_hp, "native_hp_snapshot_at_30": hp,
                                   "cards": sides})

    def _signed_call(self, va, *arguments):
        value = super()._call(va, *arguments) & 0xFFFFFFFF
        return value if value < 1 << 31 else value - (1 << 32)

    def battle_snapshot(self):
        result = super().battle_snapshot()
        if self.boss_initialization is not None:
            raw_hp = super()._call(0x9D70DC, self.logic) & 0xFFFFFFFF
            result["boss_mode"] = {"position": super()._call(0x9D70D4, self.logic),
                                    "tracked_hp": raw_hp if raw_hp < 1 << 31 else raw_hp - (1 << 32),
                                    "initial_hp_snapshot_at_30": self.oracle.read32(self.logic + 0x30, signed=True),
                                    "native_mode_flag_at_42": bool(self.oracle.uc.mem_read(self.logic + 0x42, 1)[0])}
        return result

    def receipt(self):
        result = super().receipt()
        result["boundaries"] = deepcopy(result["boundaries"])
        result["executor_sources"]["native_boss_sha256"] = SOURCE_SHA256
        result["boss_initialization"] = {"input": deepcopy(self.boss_initialization),
                                         "original_native_call_count": self.boss_native_call_count,
                                         "readbacks": deepcopy(self.boss_readbacks),
                                         "native_code_overrides_added": False,
                                         "limits": ["No response bytes were fetched or authenticated",
                                                    "No XML baseHP to response HP substitution",
                                                    "No additional mode skills, scoring or rewards are synthesized"]}
        # The frozen base adapter reports its original default tuple. Replace
        # that one host receipt label, not the original native battle code.
        for boundary in result["boundaries"]:
            if boundary.get("kind") == "explicit_battle_input" and self.boss_initialization is not None:
                boundary["boss_overrides"] = deepcopy(self.boss_initialization["native_tuple"])
        return result
