"""Explicit client Def-Replay initializer, separate from the seven start routes.

The Replay already contains post-producer wall HP/Card inputs. This adapter
does not reconstruct a Compete response or apply its wall-HP transformation.
"""

from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

from .native_battle import NativeBattle, EXECUTOR_SOURCES, _guard_mutation
from .native_boss import NativeBossBattle, SOURCE_SHA256 as BOSS_SOURCE_SHA256
from .native_oracle import LIBRARY_SHA256
from .native_player import PLAYER_SOURCE_SHA256
from .native_replay import (NativeReplayBattle, NativeReplayError, SIDES, BP_FIELDS,
                            SOURCE_SHA256 as REPLAY_SOURCE_SHA256, _source)


SOURCE_SHA256 = sha256(Path(__file__).read_bytes()).hexdigest()
EVIDENCE_FILE = "evidence/native-mode-initializers-0433-20261031.json"
EVIDENCE_SHA256 = "4bf8e67e587fe5f0db6fd17f9a6e62d8fc82b58f5154d2994f350d80b8824bfa"
DEF_INITIALIZER = 0x9D6E38
ORDINARY_INITIALIZER = 0x9D6C88
NATIVE_START = 0x9D71D8
NATIVE_DEFAULT_MAX_TURNS = 80


def validate_def_selector(value):
    """Raw manager fields from battleReplayStart, never inferred from a label."""
    if not isinstance(value, dict) or set(value) != {"manager_163c", "manager_15f0"}:
        raise NativeReplayError("Def Replay requires both explicit native client selector fields")
    if any(type(n) is not int or not -(1 << 31) <= n < 1 << 31 for n in value.values()):
        raise NativeReplayError("Replay selector fields must be signed32 integers")
    if not (value["manager_163c"] == 1 or
            value["manager_163c"] == 4 and value["manager_15f0"] == 4):
        raise NativeReplayError("Client selector does not choose initPlayersDef; no mode-name fallback")
    return deepcopy(value)


class NativeDefReplayBattle(NativeReplayBattle):
    """Original complete Replay parser plus a separately audited Def route."""

    def __init__(self, *args, **kwargs):
        self.def_active = None
        self.def_constructor_calls = []
        self.def_start_readback = None
        self.def_native_start_entry = None
        self._observe_def_constructors = False
        super().__init__(*args, **kwargs)
        raw = (self.provider.repository / EVIDENCE_FILE).read_bytes()
        if sha256(raw).hexdigest() != EVIDENCE_SHA256:
            raise NativeReplayError("Def route evidence fingerprint mismatch")
        audit = json.loads(raw.decode("utf-8"))
        actual = {**EXECUTOR_SOURCES, "native_boss_sha256": BOSS_SOURCE_SHA256,
                  "native_player_sha256": PLAYER_SOURCE_SHA256,
                  "native_replay_sha256": REPLAY_SOURCE_SHA256}
        if audit["library_sha256"] != LIBRARY_SHA256 or audit["frozen_parents"] != actual:
            raise NativeReplayError("Def adapter requires its audited frozen native/parent sources")

        def observe(machine, pc, size, context):
            if not self._observe_def_constructors:
                return
            if len(self.def_constructor_calls) >= 2:
                raise NativeReplayError("Def initializer created more than its two audited players")
            self.def_constructor_calls.append({
                "native_stats_bool_w3": machine.reg_read(self.oracle.regs.UC_ARM64_REG_W3),
                "return_va": hex(machine.reg_read(self.oracle.regs.UC_ARM64_REG_LR) - self.oracle.BASE),
            })
        address = self.oracle.BASE + 0xA087AC
        self.oracle.uc.hook_add(self.oracle.uc_api.UC_HOOK_CODE, observe, begin=address, end=address)

        def observe_start(machine, pc, size, context):
            if self.def_active is None:
                return
            logic = machine.reg_read(self.oracle.regs.UC_ARM64_REG_X0)
            record, sides = self.replays[self.def_active["id"]], {}
            for index, side in enumerate(SIDES):
                player = self.oracle.read64(logic + index * 8)
                hp = self.oracle.read32(player + 0x1B8, signed=True)
                maximum = self.oracle.read32(player + 0x1BC, signed=True)
                expected = record["payload"]["playerinfo" + side]["hp"]
                if hp != expected or maximum != expected:
                    raise NativeReplayError("Def wall HP/MaxHP differ at original native start entry")
                sides[side] = {"wall_hp": hp, "wall_max_hp": maximum}
            if self.oracle.read32(logic + 0x38, signed=True) != NATIVE_DEFAULT_MAX_TURNS:
                raise NativeReplayError("Def max turn differs at original native start entry")
            self.def_native_start_entry = {"passed": True, "sides": sides,
                                           "max_native_turns": NATIVE_DEFAULT_MAX_TURNS}
        address = self.oracle.BASE + NATIVE_START
        self.oracle.uc.hook_add(self.oracle.uc_api.UC_HOOK_CODE, observe_start, begin=address, end=address)

    @_guard_mutation
    def initialize_from_replay(self, *args, **kwargs):
        raise NativeReplayError("Use initialize_def_replay here; the seven start routes remain in NativeReplayBattle")

    @_guard_mutation
    def initialize_def_replay(self, token, *, selector_context, max_turns, input_source):
        selector, source = validate_def_selector(selector_context), _source(input_source)
        if token not in self.replays or self.active_replay is not None or self.def_active is not None:
            raise NativeReplayError("An owned unused complete Replay token is required")
        if type(max_turns) is not int or max_turns != NATIVE_DEFAULT_MAX_TURNS:
            raise NativeReplayError("Audited client Def Replay uses original constructor maxTurn80 only")
        record = self.replays[token]
        strategies = []
        for side in SIDES:
            row = record["payload"]["playerinfo" + side]
            strategy = row["strategy"]
            if strategy["id"] < 0:
                raise NativeReplayError("Negative strategy ID has no explicit supported disabled policy")
            strategies.append({"id": strategy["id"], "level": strategy["level"],
                               "round_gate": row["strategystartturn"]} if strategy["id"] else None)
        self.def_active = {"id": token, "selector_context": selector, "input_source": source,
                           "initializer_va": hex(DEF_INITIALIZER), "constructor_stats_bool": False,
                           "max_native_turns": max_turns,
                           "bp_before": self._bp_digest(record["pointer"])}
        self.active_replay = {"id": token, "route": "client_def_replay", "input_source": source,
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
        if self.def_active is not None and target == ORDINARY_INITIALIZER:
            if len(args) != 6 or tuple(args[3:]) != (-1, -1, -1):
                raise NativeReplayError("Def route cannot inherit boss override arguments")
            record = self.replays[self.def_active["id"]]
            for index, side in enumerate(SIDES):
                original = record["pointer"] + index * 0x68 + 0x48
                begin, end = self.oracle.read64(original), self.oracle.read64(original + 8)
                actual_begin, actual_end = self.oracle.read64(args[index + 1]), self.oracle.read64(args[index + 1] + 8)
                expected = bytes(self.oracle.uc.mem_read(begin, end - begin)) if end > begin else b""
                actual = bytes(self.oracle.uc.mem_read(actual_begin, actual_end - actual_begin)) if actual_end > actual_begin else b""
                if actual != expected:
                    raise NativeReplayError("Def input vector differs from complete parsed64-byte Cards")
                self.replay_vector_readbacks[side] = {"passed": True, "card_count": len(expected) // 64,
                    "parsed_vector_sha256": sha256(expected).hexdigest(),
                    "runtime_input_vector_sha256": sha256(actual).hexdigest()}
            self._observe_def_constructors = True
            try:
                # Invoke the actual distinct native entry; the ordinary entry
                # is never executed and no native machine code is replaced.
                result = NativeBossBattle._call(self, DEF_INITIALIZER, *args[:3], **kwargs)
            finally:
                self._observe_def_constructors = False
            if (len(self.def_constructor_calls) != 2
                    or any(row["native_stats_bool_w3"] != 0 for row in self.def_constructor_calls)):
                raise NativeReplayError("Def native player constructor bool readback differs")
            return result
        result = super()._call(target, *args, **kwargs)
        if self.def_active is not None and target == NATIVE_START:
            record = self.replays[self.def_active["id"]]
            after = self._bp_digest(record["pointer"])
            if after != self.def_active["bp_before"]:
                raise NativeReplayError("Def initialization mutated a complete source BattlePlayerInfo")
            if not self.replay_start_readback or not self.replay_start_readback.get("passed"):
                raise NativeReplayError("Def route requires complete inherited Replay/Card/Special/command checks")
            if not self.def_native_start_entry or not self.def_native_start_entry.get("passed"):
                raise NativeReplayError("Def native start entry was not observed")
            sides = {}
            for index, side in enumerate(SIDES):
                pointer = self.oracle.read64(self.logic + index * 8)
                hp = self._signed_call(0xA0B8AC, pointer)
                maximum = self._signed_call(0xA0B7A4, pointer)
                sides[side] = {"wall_hp": hp, "wall_max_hp": maximum,
                               "strategy": self.strategy_snapshot(pointer)}
            self.def_start_readback = {"passed": True, "both_source_bp_unchanged": True,
                "bp_after": after, "sides": sides, "full_replay_readback": deepcopy(self.replay_start_readback),
                "native_start_entry": deepcopy(self.def_native_start_entry),
                "native_constructor_calls": deepcopy(self.def_constructor_calls),
                "no_compete_response_hp_transform_applied": True}
        return result

    def receipt(self):
        result = super().receipt()
        result["executor_sources"]["native_def_replay_sha256"] = SOURCE_SHA256
        if self.def_active is not None:
            inherited = result["native_initial_replay"]["limits"]
            result["native_initial_replay"]["frozen_parent_api_limits"] = deepcopy(inherited)
            result["native_initial_replay"]["limits"] = [
                "The frozen parent API remains limited to seven routes; this separate adapter binds only audited client Def Replay.",
                *[line for line in inherited if not line.startswith("Only seven")],
            ]
        result["client_def_replay"] = {"active": deepcopy(self.def_active),
            "after_native_start": deepcopy(self.def_start_readback), "source_sha256": SOURCE_SHA256,
            "evidence": {"file": EVIDENCE_FILE, "sha256": EVIDENCE_SHA256},
            "limits": ["Only explicit raw native selector values choosing Def are accepted.",
                       "Replay values are already post-producer; no Compete response HP formula is applied.",
                       "Expedition/Extends/carryover and nonzero JSON-unrepresented fields remain blocked.",
                       "No account/process/network reads; no ownership or live calibration conclusion."]}
        return result
