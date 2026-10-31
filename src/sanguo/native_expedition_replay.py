"""Explicit client Expedition-Replay initializer, separate from the seven start routes.

The Replay contains processed Card inputs. This adapter never reapplies the
response-only ExpeditionInfo.processPlayerCard carryover producer.
"""

from copy import deepcopy
from hashlib import sha256
import json
import math
from pathlib import Path

from .native_battle import NativeBattle, EXECUTOR_SOURCES, _guard_mutation
from .native_boss import NativeBossBattle, SOURCE_SHA256 as BOSS_SOURCE_SHA256
from .native_oracle import LIBRARY_SHA256
from .native_player import PLAYER_SOURCE_SHA256, NativePlayerBattle, validate_player_json
from .native_replay import (NativeReplayBattle, NativeReplayError, SIDES, BP_FIELDS,
                            SOURCE_SHA256 as REPLAY_SOURCE_SHA256, _source, validate_replay_json)


SOURCE_SHA256 = sha256(Path(__file__).read_bytes()).hexdigest()
EVIDENCE_FILE = "evidence/native-expedition-replay-layout-0433-20261031.json"
EVIDENCE_SHA256 = "3699d4185576ba48386951990628c7c23ff5ae0e0a849ab2f63c9e7702da7d5f"
EXPEDITION_INITIALIZER = 0x9D6D84
ORDINARY_INITIALIZER = 0x9D6C88
NATIVE_START = 0x9D71D8
NATIVE_DEFAULT_MAX_TURNS = 80


def validate_expedition_selector(value):
    """Raw manager fields from battleReplayStart, never inferred from a label."""
    if not isinstance(value, dict) or set(value) != {"manager_163c", "manager_15f0"}:
        raise NativeReplayError("Expedition Replay requires both explicit native client selector fields")
    if any(type(n) is not int or not -(1 << 31) <= n < 1 << 31 for n in value.values()):
        raise NativeReplayError("Replay selector fields must be signed32 integers")
    if not (value["manager_163c"] == 4 and value["manager_15f0"] == 11):
        raise NativeReplayError("Client selector does not choose initPlayersExpedition; no mode-name fallback")
    return deepcopy(value)


class NativeExpeditionReplayBattle(NativeReplayBattle):
    """Original complete Replay parser plus a separately audited Expedition route."""

    def __init__(self, *args, **kwargs):
        self.expedition_active = None
        self.expedition_constructor_calls = []
        self.expedition_start_readback = None
        self.expedition_native_start_entry = None
        self._observe_expedition_constructors = False
        self.expedition_baselines = {}
        self.expedition_instances = {}
        self.expedition_first_draws = []
        self._pending_expedition_draw = {}
        self._expedition_drawn = set()
        super().__init__(*args, **kwargs)
        raw = (self.provider.repository / EVIDENCE_FILE).read_bytes()
        if sha256(raw).hexdigest() != EVIDENCE_SHA256:
            raise NativeReplayError("Expedition route evidence fingerprint mismatch")
        audit = json.loads(raw.decode("utf-8"))
        actual = {**EXECUTOR_SOURCES, "native_boss_sha256": BOSS_SOURCE_SHA256,
                  "native_player_sha256": PLAYER_SOURCE_SHA256,
                  "native_replay_sha256": REPLAY_SOURCE_SHA256}
        if audit["library_sha256"] != LIBRARY_SHA256 or audit["frozen_parents"] != actual:
            raise NativeReplayError("Expedition adapter requires its audited frozen native/parent sources")

        def observe(machine, pc, size, context):
            if not self._observe_expedition_constructors:
                return
            if len(self.expedition_constructor_calls) >= 2:
                raise NativeReplayError("Expedition initializer created more than its two audited players")
            self.expedition_constructor_calls.append({
                "native_stats_bool_w3": machine.reg_read(self.oracle.regs.UC_ARM64_REG_W3),
                "return_va": hex(machine.reg_read(self.oracle.regs.UC_ARM64_REG_LR) - self.oracle.BASE),
            })
        address = self.oracle.BASE + 0xA087AC
        self.oracle.uc.hook_add(self.oracle.uc_api.UC_HOOK_CODE, observe, begin=address, end=address)

        def observe_start(machine, pc, size, context):
            if self.expedition_active is None:
                return
            logic = machine.reg_read(self.oracle.regs.UC_ARM64_REG_X0)
            record, sides = self.replays[self.expedition_active["id"]], {}
            for index, side in enumerate(SIDES):
                player = self.oracle.read64(logic + index * 8)
                hp = self.oracle.read32(player + 0x1B8, signed=True)
                maximum = self.oracle.read32(player + 0x1BC, signed=True)
                expected = record["payload"]["playerinfo" + side]["hp"]
                if hp != expected or maximum != expected:
                    raise NativeReplayError("Expedition wall HP/MaxHP differ at original native start entry")
                sides[side] = {"wall_hp": hp, "wall_max_hp": maximum}
            if self.oracle.read32(logic + 0x38, signed=True) != NATIVE_DEFAULT_MAX_TURNS:
                raise NativeReplayError("Expedition max turn differs at original native start entry")
            self.expedition_native_start_entry = {"passed": True, "sides": sides,
                                           "max_native_turns": NATIVE_DEFAULT_MAX_TURNS}
        address = self.oracle.BASE + NATIVE_START
        self.oracle.uc.hook_add(self.oracle.uc_api.UC_HOOK_CODE, observe_start, begin=address, end=address)

        def reset_entry(machine, pc, size, context):
            instance = machine.reg_read(self.oracle.regs.UC_ARM64_REG_X0)
            caller = machine.reg_read(self.oracle.regs.UC_ARM64_REG_LR) - self.oracle.BASE
            if (instance not in self.expedition_instances or caller != 0xA099D4
                    or instance in self._expedition_drawn):
                return
            if instance in self._pending_expedition_draw:
                raise NativeReplayError("Nested first-draw reset observation")
            self._pending_expedition_draw[instance] = {
                **self.expedition_instances[instance],
                "reset_bool_w1": machine.reg_read(self.oracle.regs.UC_ARM64_REG_W1),
                "before_reset": self._raw_stats(instance), "caller_return_va": hex(caller)}

        def reset_return(machine, pc, size, context):
            instance = machine.reg_read(self.oracle.regs.UC_ARM64_REG_X20)
            if instance not in self._pending_expedition_draw:
                return
            row = self._pending_expedition_draw.pop(instance)
            row["after_reset_before_hand_state"] = self._raw_stats(instance)
            self._expedition_drawn.add(instance)
            self.expedition_first_draws.append(row)

        for va, callback in ((0x9DEDA4, reset_entry), (0xA099D4, reset_return)):
            address = self.oracle.BASE + va
            self.oracle.uc.hook_add(self.oracle.uc_api.UC_HOOK_CODE, callback, begin=address, end=address)

    @_guard_mutation
    def parse_replay_json(self, payload, *, excluded_fields, input_source):
        # Parent false-stats routes allow all finite f32. This distinct true
        # route accepts only the original Player adapter's signed32 conversion
        # domain; do not borrow a saturation/NaN policy from another machine.
        source = _source(input_source)
        payload = validate_replay_json(payload, excluded_fields)
        for side in SIDES:
            for card in payload["playerinfo" + side]["card"]:
                validate_player_json(card)
                if source["kind"] != "synthetic" and any(card[k] < 0 for k in ("attack", "hp")):
                    raise NativeReplayError("Negative true stats have synthetic-only evidence; live domain blocked")
        return super().parse_replay_json(payload, excluded_fields=excluded_fields, input_source=source)

    def _raw_stats(self, instance):
        return {key: self.oracle.read32(instance + offset, signed=True) for key, offset in
                (("current_AT_component", 0x78), ("AT_base", 0x7C), ("AT_modifier", 0x80),
                 ("current_HP", 0x84), ("HP_base", 0x88), ("max_HP", 0x8C),
                 ("state", 0x94), ("exp", 0x68), ("evolve", 0x74))}

    def _tracked_stats(self):
        return [{**alias, "raw": self._raw_stats(instance)}
                for instance, alias in self.expedition_instances.items()]

    def full_battle_card_snapshot(self, instance, *, source_card, use_runtime_stats):
        if self.expedition_active is None:
            return super().full_battle_card_snapshot(instance, source_card=source_card,
                                                      use_runtime_stats=use_runtime_stats)
        result = NativePlayerBattle.full_battle_card_snapshot(
            self, instance, source_card=source_card, use_runtime_stats=True)
        raw = self._raw_stats(instance)
        source = self.player_cards[source_card]["native_card"]["fields"]
        baseline = self.expedition_baselines[source_card]
        if (raw["current_AT_component"] != math.trunc(source["attack"])
                or raw["current_HP"] != math.trunc(source["hp"])
                or result["max_hp"] != baseline["max_hp"]
                or result["hp_base"] != baseline["hp_base"]
                or result["attack_base"] != baseline["attack_base"]):
            raise NativeReplayError("True Card FCVTZS/base/maxHP differs from original native sibling")
        result["true_stats_readback"] = {"passed": True, "raw": raw,
            "source_float32": {k: source[k] for k in ("attack", "hp")},
            "false_native_sibling": baseline,
            "parent_reader_requested_flag": use_runtime_stats,
            "effective_observed_constructor_stats_flag": True}
        return result

    @_guard_mutation
    def initialize_from_replay(self, *args, **kwargs):
        raise NativeReplayError("Use initialize_expedition_replay here; the seven start routes remain in NativeReplayBattle")

    @_guard_mutation
    def initialize_expedition_replay(self, token, *, selector_context, max_turns, input_source):
        selector, source = validate_expedition_selector(selector_context), _source(input_source)
        if token not in self.replays or self.active_replay is not None or self.expedition_active is not None:
            raise NativeReplayError("An owned unused complete Replay token is required")
        if type(max_turns) is not int or max_turns != NATIVE_DEFAULT_MAX_TURNS:
            raise NativeReplayError("Audited client Expedition Replay uses original constructor maxTurn80 only")
        record = self.replays[token]
        for side in SIDES:
            for card in record["cards"][side]:
                self.expedition_baselines[card] = self.inspect_player_battle_card(card, use_runtime_stats=False)
        strategies = []
        for side in SIDES:
            row = record["payload"]["playerinfo" + side]
            strategy = row["strategy"]
            if strategy["id"] < 0:
                raise NativeReplayError("Negative strategy ID has no explicit supported disabled policy")
            strategies.append({"id": strategy["id"], "level": strategy["level"],
                               "round_gate": row["strategystartturn"]} if strategy["id"] else None)
        self.expedition_active = {"id": token, "selector_context": selector, "input_source": source,
                           "initializer_va": hex(EXPEDITION_INITIALIZER), "constructor_stats_bool": True,
                           "max_native_turns": max_turns,
                           "bp_before": self._bp_digest(record["pointer"])}
        self.active_replay = {"id": token, "route": "client_expedition_replay", "input_source": source,
                              "max_native_turns": max_turns, "boss_initialization": None}
        return NativeBattle.initialize_battle(self, record["cards"]["down"], record["cards"]["up"],
            tape=bytes(record["snapshot"]["random"]["tape"]), max_turns=max_turns,
            wall_hp=tuple(record["payload"]["playerinfo" + side]["hp"] for side in SIDES),
            strategies=tuple(strategies), special_info={"native_replay_special": token})

    def _bp_digest(self, replay):
        result = {}
        for index, side in enumerate(SIDES):
            pointer = replay + index * 0x68
            result[side] = {
                "object_bytes_sha256": sha256(bytes(self.oracle.uc.mem_read(pointer, 0x68))).hexdigest(),
                "fields": {key: self.oracle.read32(pointer + offset, signed=True)
                           for key, offset in BP_FIELDS.items()},
                "unrepresented_0x60": self.oracle.read32(pointer + 0x60, signed=True),
            }
        return result

    def _call(self, target, *args, **kwargs):
        if self.expedition_active is not None and target == ORDINARY_INITIALIZER:
            if len(args) != 6 or tuple(args[3:]) != (-1, -1, -1):
                raise NativeReplayError("Expedition route cannot inherit boss override arguments")
            record = self.replays[self.expedition_active["id"]]
            for index, side in enumerate(SIDES):
                original = record["pointer"] + index * 0x68 + 0x48
                begin, end = self.oracle.read64(original), self.oracle.read64(original + 8)
                actual_begin, actual_end = self.oracle.read64(args[index + 1]), self.oracle.read64(args[index + 1] + 8)
                expected = bytes(self.oracle.uc.mem_read(begin, end - begin)) if end > begin else b""
                actual = bytes(self.oracle.uc.mem_read(actual_begin, actual_end - actual_begin)) if actual_end > actual_begin else b""
                if actual != expected:
                    raise NativeReplayError("Expedition input vector differs from complete parsed64-byte Cards")
                self.replay_vector_readbacks[side] = {"passed": True, "card_count": len(expected) // 64,
                    "parsed_vector_sha256": sha256(expected).hexdigest(),
                    "runtime_input_vector_sha256": sha256(actual).hexdigest()}
            self._observe_expedition_constructors = True
            try:
                # Invoke the actual distinct native entry; the ordinary entry
                # is never executed and no native machine code is replaced.
                result = NativeBossBattle._call(self, EXPEDITION_INITIALIZER, *args[:3], **kwargs)
            finally:
                self._observe_expedition_constructors = False
            if (len(self.expedition_constructor_calls) != 2
                    or any(row["native_stats_bool_w3"] != 1 for row in self.expedition_constructor_calls)):
                raise NativeReplayError("Expedition native player constructor bool readback differs")
            for index, side in enumerate(SIDES):
                player = self.oracle.read64(args[0] + index * 8)
                instances = self._pointer_deque(player + 8)
                if len(instances) != len(record["cards"][side]):
                    raise NativeReplayError("Expedition source/instance count differs")
                for ordinal, instance in enumerate(instances):
                    self.expedition_instances[instance] = {"side": side, "primary_index": ordinal,
                        "card_id": self.oracle.read32(instance + 0x48)}
            return result
        result = super()._call(target, *args, **kwargs)
        if self.expedition_active is not None and target == NATIVE_START:
            record = self.replays[self.expedition_active["id"]]
            after = self._bp_digest(record["pointer"])
            if after != self.expedition_active["bp_before"]:
                raise NativeReplayError("Expedition initialization mutated a complete source BattlePlayerInfo")
            if not self.replay_start_readback or not self.replay_start_readback.get("passed"):
                raise NativeReplayError("Expedition route requires complete inherited Replay/Card/Special/command checks")
            if not self.expedition_native_start_entry or not self.expedition_native_start_entry.get("passed"):
                raise NativeReplayError("Expedition native start entry was not observed")
            sides = {}
            for index, side in enumerate(SIDES):
                pointer = self.oracle.read64(self.logic + index * 8)
                hp = self._signed_call(0xA0B8AC, pointer)
                maximum = self._signed_call(0xA0B7A4, pointer)
                sides[side] = {"wall_hp": hp, "wall_max_hp": maximum,
                               "strategy": self.strategy_snapshot(pointer)}
            self.expedition_start_readback = {"passed": True, "both_source_bp_unchanged": True,
                "bp_after": after, "sides": sides, "full_replay_readback": deepcopy(self.replay_start_readback),
                "native_start_entry": deepcopy(self.expedition_native_start_entry),
                "native_constructor_calls": deepcopy(self.expedition_constructor_calls),
                "after_start_primary_raw_stats": self._tracked_stats(),
                "source_BP_hash_scope": "fixed0x68-byte objects only; Card64B separately checked before initializer",
                "response_carryover_preprocessor_reapplied": False}
        return result

    def receipt(self):
        result = super().receipt()
        result["executor_sources"]["native_expedition_replay_sha256"] = SOURCE_SHA256
        if self.expedition_active is not None:
            inherited = result["native_initial_replay"]["limits"]
            result["native_initial_replay"]["frozen_parent_api_limits"] = deepcopy(inherited)
            result["native_initial_replay"]["limits"] = [
                "The frozen parent API remains limited to seven routes; this separate adapter binds only audited client Expedition Replay.",
                *[line for line in inherited if not line.startswith("Only seven")],
            ]
        result["client_expedition_replay"] = {"active": deepcopy(self.expedition_active),
            "after_native_start": deepcopy(self.expedition_start_readback), "source_sha256": SOURCE_SHA256,
            "first_draw_reset_observations": deepcopy(self.expedition_first_draws),
            "evidence": {"file": EVIDENCE_FILE, "sha256": EVIDENCE_SHA256},
            "limits": ["Only explicit raw native selector values choosing Expedition are accepted.",
                       "Replay values are processed inputs; response processPlayerCard is not applied again.",
                       "Only finite signed32-convertible float32 stats; negative stats synthetic-only, legality Unknown.",
                       "Extends/response producers and nonzero JSON-unrepresented fields remain blocked.",
                       "No account/process/network reads; no ownership or live calibration conclusion."]}
        return result
