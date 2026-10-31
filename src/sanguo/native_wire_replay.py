"""Derived anonymous Replay wire codec and one ordinary initial battle route.

This is a bare BattleReplay body, never a response/server packet. JSON is used
only to populate native fields that the original JSON parser actually knows;
required opaque wire metadata is then seeded into that owned source fixture.
No runtime BattleCard HP or fabricated RapidJSON ABI is written by this module.
"""

from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import struct

from .native_battle import NativeBattle, _guard_mutation
from .native_oracle import NativeOracleError
from .native_player import (JSON_OWNER_CTOR, JSON_OWNER_PARSE, JSON_OWNER_DTOR,
                            INT_OFFSETS, validate_player_json)
from .native_replay import (NativeReplayBattle, NativeReplayError, BP_FIELDS,
    SIDES, TIME_KEYS, ROOT_KEYS, REPLAY_CTOR, REPLAY_PARSE, _source, _exact, _integer)
from .native_response import NativeResponseBattle


SOURCE_SHA256 = sha256(Path(__file__).read_bytes()).hexdigest()
WIRE_CREATE, WIRE_PARSE = 0x9CF65C, 0x9CF72C
TIME_NATIVE_KEYS = (*TIME_KEYS, "weekday", "year_day")
LAYOUT = "evidence/native-replay-extra-fields-layout-0433-20261031.json"
LAYOUT_SHA256 = "3e0ae7d26cdaefc0a5a5cc9b1ab601e741d131c9c46988eb016dd0ef42dd2cb8"
FROZEN_SOURCES = {
    "native_oracle.py": "81a37f4868f5ffc949174360995015235931934b35030a574e4205649464b9f2",
    "native_battle.py": "454b5858f547a50010e2957d22d28b7914ba7e3064bc9b0642282e834efabca9",
    "native_player.py": "8effd0864931368f0c4ccc6865ed3044fba6def23b5024db564380de78403ec0",
    "native_boss.py": "60f045d298fe1332a5ea5f904f0725bbc85ded4622851970eaf7c99734532c6a",
    "native_replay.py": "273541f051d2a3d1c3bce2ff83966fa092a7d22bfc66c286bd6c2acdeb1dc75b",
    "native_response.py": "142fdd8a380dba81214f22cdc668fe4e1acfed13c2611d1f56d9c7a438a080d9",
}


def _aliases(value):
    _exact(value, SIDES)
    for name in value.values():
        if not isinstance(name, str) or not name or len(name.encode("utf-8")) > 1000 or "\0" in name:
            raise NativeReplayError("Explicit bounded anonymous name aliases required")
    return deepcopy(value)


def _anonymous_ordinals(value, source):
    if source["kind"] != "anonymized_live_replay":
        return
    groups = [[c["uid"] for side in SIDES for c in value["playerinfo" + side]["card"]],
              [value["playerinfo" + side]["strategy"]["uid"] for side in SIDES]]
    groups += [[value["playerinfo" + side][k] for side in SIDES] for k in ("playerid", "serverid")]
    for group in groups:
        ids = {v for v in group if v != 0}
        if ids != set(range(1, len(ids) + 1)):
            raise NativeReplayError("Live wire identifiers must be compact separate anonymous ordinals")


def validate_wire_source(value):
    """A complete typed source, not the original six-key JSON representation."""
    _exact(value, ROOT_KEYS | {"wire_fields"})
    result = deepcopy(value)
    _exact(result["wire_fields"], {"side_0x60", "card_u16_0x3a", "dialog_id", "source_random_position"})
    for key in ("side_0x60", "card_u16_0x3a"):
        _exact(result["wire_fields"][key], SIDES)
    total = 0
    for side in SIDES:
        row = result["playerinfo" + side]
        _exact(row, set(BP_FIELDS) | {"name", "strategy", "card"})
        _aliases({"down": row["name"], "up": row["name"]})
        for key in BP_FIELDS:
            _integer(row[key])
        _exact(row["strategy"], {"uid", "id", "level", "exp", "locked"})
        for key, number in row["strategy"].items():
            _integer(number, 64 if key == "uid" else 16 if key == "locked" else 32,
                     signed=key not in {"uid", "locked"})
        if not isinstance(row["card"], list):
            raise NativeReplayError("Complete ordered Card source list required")
        for card in row["card"]:
            validate_player_json(card)
            for key in ("attack", "hp"):
                card[key] = struct.unpack("<f", struct.pack("<f", card[key]))[0]
        total += len(row["card"])
        opaque = result["wire_fields"]["card_u16_0x3a"][side]
        if not isinstance(opaque, list) or len(opaque) != len(row["card"]):
            raise NativeReplayError("Every Card requires an explicit opaque u16+3a")
        for number in opaque:
            _integer(number, 16, signed=False)
        _integer(result["wire_fields"]["side_0x60"][side])
    if total > 1000:
        raise NativeReplayError("Wire Card source budget exceeded")
    _exact(result["randinfo"], {"vectorrandom"})
    tape = result["randinfo"]["vectorrandom"]
    if not isinstance(tape, list) or not 1 <= len(tape) <= 0x40000 or any(type(v) is not int or not 1 <= v <= 100 for v in tape):
        raise NativeReplayError("Explicit bounded1..100 initial tape required")
    position = _integer(result["wire_fields"]["source_random_position"])
    if not 0 <= position <= len(tape):
        raise NativeReplayError("Source position outside the declared observed-state domain")
    _integer(result["wire_fields"]["dialog_id"])
    _exact(result["specialinfo"], {"listextracard", "listvictoryconditon"})
    for key, names, limit in (("listextracard", {"cardid", "cardlevel", "cardstar", "cardins", "cardrune", "cardskin"}, 10),
                               ("listvictoryconditon", {"type", "value"}, 1000)):
        rows = result["specialinfo"][key]
        if not isinstance(rows, list) or len(rows) > limit:
            raise NativeReplayError("SpecialInfo source list budget exceeded")
        for row in rows:
            _exact(row, names | {"downplayer"})
            if type(row["downplayer"]) is not bool:
                raise NativeReplayError("Explicit SpecialInfo native bool required")
            for name in names:
                _integer(row[name])
    _exact(result["time"], TIME_NATIVE_KEYS)
    for number in result["time"].values():
        _integer(number, 16)
    if not isinstance(result["turnofstrategy"], list) or len(result["turnofstrategy"]) > 1000:
        raise NativeReplayError("Complete bounded command list required")
    for number in result["turnofstrategy"]:
        _integer(number)
    return result


def wire_source_from_snapshot(snapshot, *, name_aliases, input_source):
    source, names = _source(input_source), _aliases(name_aliases)
    if not isinstance(snapshot, dict) or snapshot.get("status") != "completed" or "private_diagnostics" in snapshot:
        raise NativeReplayError("Only a completed public anonymous snapshot may be bound")
    state = snapshot["state"]
    raw_time = state["time"].get("native_fields")
    _exact(raw_time, TIME_NATIVE_KEYS)
    if {k: raw_time[k] for k in TIME_KEYS} != state["time"]["json_fields"]:
        raise NativeReplayError("Six-key time projection differs from the eight raw source shorts")
    value = {"randinfo": {"vectorrandom": deepcopy(state["random"]["tape"])},
        "time": deepcopy(raw_time), "turnofstrategy": deepcopy(state["strategy_command_turns"]["values"]),
        "specialinfo": {"listextracard": [], "listvictoryconditon": []},
        "wire_fields": {"side_0x60": {}, "card_u16_0x3a": {},
                        "dialog_id": state["special_info"]["dialog_id"],
                        "source_random_position": state["random"]["position"]}}
    for side in SIDES:
        row = state["players"][side]
        if set(row["fields"]) != {hex(n) for n in (*BP_FIELDS.values(), 0x60)}:
            raise NativeReplayError("Complete BP source fields required")
        if [c["slot"] for c in row["cards"]] != list(range(len(row["cards"]))):
            raise NativeReplayError("Complete ordered Card slots required")
        value["playerinfo" + side] = {"name": names[side],
            **{k: row["fields"][hex(n)] for k, n in BP_FIELDS.items()},
            "strategy": deepcopy(row["strategy"]), "card": [deepcopy(c["card"]) for c in row["cards"]]}
        value["wire_fields"]["side_0x60"][side] = row["fields"]["0x60"]
        value["wire_fields"]["card_u16_0x3a"][side] = [c["unknown_u16_at_3a"] for c in row["cards"]]
    for row in state["special_info"]["extra_cards"]:
        value["specialinfo"]["listextracard"].append({"downplayer": row["down"], **{
            key: row[name] for key, name in (("cardid", "id"), ("cardlevel", "level"), ("cardstar", "stars"),
                ("cardins", "inscription"), ("cardrune", "rune"), ("cardskin", "skin"))}})
    value["specialinfo"]["listvictoryconditon"] = [{"downplayer": row["down"], "type": row["type"], "value": row["value"]}
        for row in state["special_info"]["victory_conditions"]]
    value = validate_wire_source(value)
    _anonymous_ordinals(value, source)
    return {"wire_source": value, "input_source": source,
            "decoder_sources": deepcopy(snapshot.get("sources")), "source_public_state_sha256": snapshot.get("public_state_sha256"),
            "origin": "derived anonymous native-writer input; not captured server packet", "live_object_tail_reconstructed": False}


class NativeWireReplayBattle(NativeReplayBattle, NativeResponseBattle):
    """Reuse actual JSON/packet dependencies; only the new ordinary wire API initializes."""

    def __init__(self, *args, **kwargs):
        self.wire_tokens, self.wire_builds = set(), []
        self.wire_active, self.wire_start_readback = None, None
        self.wire_player_ctors, self._observe_wire_ctors = [], False
        super().__init__(*args, **kwargs)
        raw = (self.provider.repository / LAYOUT).read_bytes()
        if sha256(raw).hexdigest() != LAYOUT_SHA256:
            raise NativeReplayError("Wire layout evidence mismatch")
        for name, digest in FROZEN_SOURCES.items():
            if sha256(Path(__file__).with_name(name).read_bytes()).hexdigest() != digest:
                raise NativeReplayError("Wire parent source fingerprint differs: " + name)

        def observe(machine, pc, size, context):
            if self._observe_wire_ctors:
                self.wire_player_ctors.append({"bool_w3": machine.reg_read(self.oracle.regs.UC_ARM64_REG_W3),
                    "return_va": hex(machine.reg_read(self.oracle.regs.UC_ARM64_REG_LR) - self.oracle.BASE)})
                if len(self.wire_player_ctors) > 2:
                    raise NativeReplayError("Unexpected extra wire player constructor")
        address = self.oracle.BASE + 0xA087AC
        self.oracle.uc.hook_add(self.oracle.uc_api.UC_HOOK_CODE, observe, begin=address, end=address)

    def _serialize_replay(self, pointer):
        return NativeResponseBattle._serialize_message(self, pointer, {"create": WIRE_CREATE})

    @_guard_mutation
    def build_wire_body(self, value, *, input_source):
        source, value = _source(input_source), validate_wire_source(value)
        _anonymous_ordinals(value, source)
        if self.logic is not None or not self.combat_readiness or not self.combat_readiness.get("passed"):
            raise NativeReplayError("Wire source construction needs verified config before battle")
        # Real RapidJSON and original Replay.parseFromJson create all strings,
        # lists and complete14field Cards. No hand-built std::list or DOM ABI.
        projection = {k: deepcopy(value[k]) for k in ROOT_KEYS}
        projection["time"] = {k: value["time"][k] for k in TIME_KEYS}
        raw = json.dumps(projection, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()
        path = "attributed/replay/" + sha256(raw).hexdigest() + ".json"
        self.player_json_fixtures[path], self.player_json_sources[path] = raw, source["kind"]
        owner = self.oracle.allocate(0xB0)
        self._call(JSON_OWNER_CTOR, owner)
        if not self._call(JSON_OWNER_PARSE, owner, self.oracle.cpp_string(path)) & 1 or self.oracle.read32(owner + 0xA0):
            raise NativeReplayError("Native source JSON document rejected")
        replay = self.oracle.allocate(0x150)
        self._call(REPLAY_CTOR, replay)
        if not self._call(REPLAY_PARSE, replay, owner + 0x48) & 1:
            raise NativeReplayError("Original source projection parser rejected")
        self._call(JSON_OWNER_DTOR, owner)
        opaque = value["wire_fields"]
        for index, side in enumerate(SIDES):
            bp = replay + index * 0x68
            self.oracle.write32(bp + 0x60, opaque["side_0x60"][side])
            begin, end = self.oracle.read64(bp + 0x48), self.oracle.read64(bp + 0x50)
            if end - begin != len(value["playerinfo" + side]["card"]) * 64:
                raise NativeReplayError("Native source Card count differs")
            for n, number in enumerate(opaque["card_u16_0x3a"][side]):
                self.oracle.uc.mem_write(begin + n * 64 + 0x3A, struct.pack("<H", number))
        self.oracle.write32(replay + 0xF0, opaque["dialog_id"])
        self.oracle.write32(replay + 0xD0, opaque["source_random_position"])
        self.oracle.uc.mem_write(replay + 0x14C, struct.pack("<2h", value["time"]["weekday"], value["time"]["year_day"]))
        actual, _, _ = self._native_view(replay)
        if actual != value:
            raise NativeReplayError("Native source graph differs from complete typed writer input")
        body = self._serialize_replay(replay)
        self.wire_builds.append({"body_sha256": sha256(body).hexdigest(), "body_bytes": len(body),
            "input_source": source, "typed_source": deepcopy(value),
            "native_json_projection_sha256": sha256(raw).hexdigest(),
            "origin": "derived original-native-writer body; not captured/authenticated server packet",
            "ABI_writes": "only required opaque BP60/Card3a/Dialog/sourceRNGposition/two raw DateTime shorts on owned source fixture",
            "runtime_HP_written": False, "live64byte_object_image_reconstructed": False,
            "complete_typed_source_readback_equal": True,
            "source_position_omitted_by_native_wire": True})
        return body

    def _native_view(self, replay):
        value, cards = {}, {}
        opaque = {"side_0x60": {}, "card_u16_0x3a": {}, "dialog_id": self.oracle.read32(replay + 0xF0, signed=True),
                  "source_random_position": self.oracle.read32(replay + 0xD0, signed=True)}
        for index, side in enumerate(SIDES):
            bp = replay + index * 0x68
            name = self.oracle.read_cpp_string(bp).decode("utf-8")
            strategy = {"uid": self.oracle.read64(bp + 0x30),
                **{k: self.oracle.read32(bp + n, signed=True) for k, n in (("id", 0x38), ("level", 0x3C), ("exp", 0x40))},
                "locked": struct.unpack("<H", self.oracle.uc.mem_read(bp + 0x44, 2))[0]}
            begin, end, cap = [self.oracle.read64(bp + n) for n in (0x48, 0x50, 0x58)]
            if end < begin or cap < end or (end - begin) % 64 or (cap - begin) % 64 or (end - begin) // 64 > 1000:
                raise NativeReplayError("Wire Card vector outside source bounds")
            cards[side] = list(range(begin, end, 64))
            fields = []
            for card in cards[side]:
                row = {k: self.oracle.read32(card + n, signed=True) for k, n in INT_OFFSETS.items()}
                row.update(uid=self.oracle.read64(card), attack=struct.unpack("<f", self.oracle.uc.mem_read(card + 12, 4))[0],
                    hp=struct.unpack("<f", self.oracle.uc.mem_read(card + 16, 4))[0],
                    locked=struct.unpack("<H", self.oracle.uc.mem_read(card + 0x38, 2))[0])
                fields.append(row)
            value["playerinfo" + side] = {"name": name, "strategy": strategy, "card": fields,
                **{k: self.oracle.read32(bp + n, signed=True) for k, n in BP_FIELDS.items()}}
            opaque["side_0x60"][side] = self.oracle.read32(bp + 0x60, signed=True)
            opaque["card_u16_0x3a"][side] = [struct.unpack("<H", self.oracle.uc.mem_read(p + 0x3A, 2))[0] for p in cards[side]]
        begin, end = self.oracle.read64(replay + 0xD8), self.oracle.read64(replay + 0xE0)
        if end < begin or end - begin > 0x40000:
            raise NativeReplayError("Wire tape outside source bounds")
        value["randinfo"] = {"vectorrandom": list(self.oracle.uc.mem_read(begin, end - begin))}
        special = self._special_snapshot(replay + 0xF0)
        value["specialinfo"] = {"listextracard": [{"downplayer": r["down"], **{k: r[n] for k, n in
            (("cardid", "card_id"), ("cardlevel", "level"), ("cardstar", "stars"), ("cardins", "blessing1"),
             ("cardrune", "blessing2"), ("cardskin", "skin"))}} for r in special["extra_cards"]],
            "listvictoryconditon": [{"downplayer": r["down"], "type": r["type"], "value": r["value"]}
                                    for r in special["victory_conditions"]]}
        value["time"] = dict(zip(TIME_NATIVE_KEYS, struct.unpack("<8h", self.oracle.uc.mem_read(replay + 0x140, 16))))
        value["turnofstrategy"], value["wire_fields"] = self._list_int(replay + 0x128), opaque
        return validate_wire_source(value), cards, special

    @_guard_mutation
    def parse_wire_replay(self, body, *, name_aliases, source_random_position, input_source):
        source, names = _source(input_source), _aliases(name_aliases)
        if not isinstance(body, bytes) or not 4 <= len(body) <= 0x40000:
            raise NativeReplayError("Bounded bare Replay body required, without response header/command")
        if self.logic is not None or not self.combat_readiness or not self.combat_readiness.get("passed"):
            raise NativeReplayError("Wire parser needs verified configuration before initialization")
        replay, packet = self.oracle.allocate(0x150), self.oracle.allocate(0x30)
        self._call(REPLAY_CTOR, replay)
        self._call(0xA48D18, packet, self.oracle.bytes(body), len(body), 1)
        if not self._call(WIRE_PARSE, replay, packet, instruction_limit=100_000_000) & 1:
            raise NativeReplayError("Original bare Replay parser rejected body")
        if self.oracle.read32(packet + 0x10) != len(body) or self._serialize_replay(replay) != body:
            raise NativeReplayError("Replay body not consumed or native serialization differs")
        value, cards, special = self._native_view(replay)
        if any(value["playerinfo" + side]["name"] != names[side] for side in SIDES):
            raise NativeReplayError("Wire names differ from explicit caller anonymous aliases")
        if source_random_position is not None:
            _integer(source_random_position)
            if not 0 <= source_random_position <= len(value["randinfo"]["vectorrandom"]):
                raise NativeReplayError("Declared source position outside observed-state domain")
        if value["wire_fields"]["source_random_position"] != 0:
            raise NativeReplayError("Original wire parser did not reset random position0")
        _anonymous_ordinals(value, source)
        for side in SIDES:
            for card, wanted in zip(cards[side], value["playerinfo" + side]["card"]):
                self.create_card(wanted["id"], wanted["level"], wanted["stars"], blessing1=wanted["inscription"],
                                 blessing2=wanted["rune"], skin=wanted["skin"])
                actual = self.player_card_snapshot(card)
                if actual["fields"] != wanted:
                    raise NativeReplayError("Native wire Card differs from complete14field view")
                actual["unnamed_field_source"] = "original Card socket parser; opaque u16, not a gameplay meaning"
                self.cards.append(card)
                self.card_inputs[card] = {"card_id": wanted["id"], "level": wanted["level"], "stars": wanted["stars"],
                    "blessing1": wanted["inscription"], "blessing2": wanted["rune"], "skin": wanted["skin"]}
                self.player_cards[card] = {"input": deepcopy(wanted), "native_card": actual,
                    "input_source": {"kind": "synthetic" if source["kind"] == "synthetic" else "anonymized_player_snapshot",
                                     "anonymized_uid": True, "description": source["description"]},
                    "defaults_used_for_known_json_fields": [], "source_sha256": SOURCE_SHA256}
        key = "wire-replay:" + str(len(self.wire_tokens) + 1) + ":" + sha256(body).hexdigest()[:12]
        snapshot = {"id": key, "input_source": source, "native_wire_source": deepcopy(value),
            "body_sha256": sha256(body).hexdigest(), "body_bytes": len(body), "complete_native_roundtrip_equal": True,
            "random": {"position": 0, "tape": value["randinfo"]["vectorrandom"],
                       "declared_source_position": source_random_position, "initial_native_reset_to_zero": True},
            "special_info": special, "time": value["time"], "player_legal": None,
            "source_scope": "wire-equivalent fields, not live object64B image or ongoing checkpoint"}
        self.replays[key] = {"pointer": replay, "cards": cards, "payload": value, "snapshot": snapshot}
        self.wire_tokens.add(key)
        return deepcopy(snapshot)

    @_guard_mutation
    def initialize_from_replay(self, *args, **kwargs):
        raise NativeReplayError("Wire adapter exposes only initialize_wire_replay; frozen JSON API remains separate")

    @_guard_mutation
    def initialize_wire_replay(self, token, *, route, max_turns, input_source):
        if token not in self.wire_tokens or self.wire_active is not None or self.active_response is not None:
            raise NativeReplayError("Owned unused wire token required")
        if route != "ordinary_initial_replay" or type(max_turns) is not int or max_turns != 80:
            raise NativeReplayError("Only explicit ordinary false-stats initialReplay maxTurn80 is supported")
        self.wire_active = {"id": token, "route": route, "input_source": _source(input_source),
                            "body_before_start_sha256": sha256(self._serialize_replay(self.replays[token]["pointer"])).hexdigest()}
        return NativeReplayBattle.initialize_from_replay(self, token, route="battle_start", max_turns=max_turns,
                                                         boss_initialization=None, input_source=input_source)

    def _call(self, target, *args, **kwargs):
        if self.wire_active is not None and target == 0x9D6C88:
            self._observe_wire_ctors = True
            try:
                value = super()._call(target, *args, **kwargs)
            finally:
                self._observe_wire_ctors = False
            if len(self.wire_player_ctors) != 2 or any(v["bool_w3"] != 0 for v in self.wire_player_ctors):
                raise NativeReplayError("Wire route did not construct exactly two false-stats players")
            return value
        result = super()._call(target, *args, **kwargs)
        if self.wire_active is not None and target == 0x9D71D8:
            record = self.replays[self.wire_active["id"]]
            after = sha256(self._serialize_replay(record["pointer"])).hexdigest()
            if after != self.wire_active["body_before_start_sha256"] or not self.replay_start_readback["passed"]:
                raise NativeReplayError("Wire source graph changed or complete inherited readback failed")
            if self.oracle.read32(self.logic + 0x108) != 0:
                raise NativeReplayError("Initial native RNG position differs from original reset policy")
            self.wire_start_readback = {"passed": True, "wire_source_serialization_unchanged": True,
                "body_after_start_sha256": after, "native_player_ctors": deepcopy(self.wire_player_ctors),
                "decoded_wire_fields": deepcopy(record["snapshot"]["native_wire_source"]["wire_fields"]),
                "declared_source_random_position": record["snapshot"]["random"]["declared_source_position"],
                "raw_eight_short_time": deepcopy(record["snapshot"]["time"]),
                "native_RNG_position": 0, "Dialog_UI_executed": False}
            self.input_readback["field_sources"]["Card"] = "original BattleReplay socket parser -> BP/Card socket parsers; complete14+3a, internal parsed-to-runtime64B copy; no claim of live tail reconstruction"
        return result

    def receipt(self):
        result = super().receipt()
        result["executor_sources"]["native_wire_replay_sha256"] = SOURCE_SHA256
        result["native_wire_replay"] = {"source_sha256": SOURCE_SHA256, "derived_writers": deepcopy(self.wire_builds),
            "active": deepcopy(self.wire_active), "before_start": deepcopy(self.wire_start_readback),
            "layout": {"file": LAYOUT, "sha256": LAYOUT_SHA256},
            "frozen_parent_sources": deepcopy(FROZEN_SOURCES),
            "limits": ["Bare Replay body, no response header or server authentication.",
                       "One explicit ordinary false-stats route only; boss/Def/Expedition are not enabled here.",
                       "Native wire omits RNGposition and initial native path resets0; never a resume checkpoint.",
                       "DateTime8short/Card3a/BP60/Dialog preserved; unknown metadata not given invented gameplay semantics.",
                       "Live Card tail4bytes are not serialized or reconstructed; internalVM64B equality is a different claim.",
                       "Dialog UI workflow, server progression, ownership and live prediction are not verified."]}
        if self.wire_active is not None:
            result["native_initial_replay"]["frozen_parent_api_limits"] = result["native_initial_replay"]["limits"]
            result["native_initial_replay"]["limits"] = list(result["native_wire_replay"]["limits"])
        return result
