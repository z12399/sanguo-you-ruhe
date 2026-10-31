"""Complete attributed Replay JSON through original C++ parsers and battle.

This is an initial-input reconstruction, never an arbitrary live checkpoint.
JSON-unrepresented source fields must be supplied and supported explicitly.
"""

from copy import deepcopy
from hashlib import sha256
import json
import math
from pathlib import Path
import struct

from .native_battle import NativeBattle, COMBAT_REQUIRED_TABLES, _guard_mutation
from .native_boss import NativeBossBattle, PRODUCERS
from .native_oracle import NativeOracleError
from .native_player import (NativePlayerBattle, JSON_FIELDS, validate_player_json,
                            JSON_OWNER_CTOR, JSON_OWNER_PARSE, JSON_OWNER_DTOR)


SOURCE_SHA256 = sha256(Path(__file__).read_bytes()).hexdigest()
REPLAY_CTOR = 0x75DFD4
REPLAY_PARSE = 0x9CFBC0
INIT_PLAYER_INFOS = 0x9D6F98
SET_STRATEGY_COMMAND = 0xA1064C
ROOT_KEYS = {"playerinfodown", "playerinfoup", "randinfo", "specialinfo", "time", "turnofstrategy"}
BP_FIELDS = {"playerid": 0x18, "level": 0x1C, "icon": 0x20,
             "hp": 0x24, "strategystartturn": 0x28, "serverid": 0x2C}
SIDES = ("down", "up")
ROUTES = {"battle_start", "tower_start", "smash_start", "rog_start", "boss_start",
          "guild_boss_start", "guild_instance_start"}
BOSS_ROUTES = {"boss_start": "special_boss_response", "guild_boss_start": "guild_boss_response",
               "guild_instance_start": "guild_instance_response"}
TIME_KEYS = ("year", "month", "day", "hour", "minute", "second")
EXTRA_MAP = {"id": "cardid", "level": "cardlevel", "stars": "cardstar",
             "inscription": "cardins", "rune": "cardrune", "skin": "cardskin"}


class NativeReplayError(ValueError):
    pass


def _exact(value, keys):
    if not isinstance(value, dict) or set(value) != set(keys):
        raise NativeReplayError("Missing or unsupported replay fields: " + ",".join(sorted(keys)))


def _integer(value, bits=32, *, signed=True):
    if type(value) is not int or not (-(1 << (bits - 1)) if signed else 0) <= value < (1 << (bits - 1) if signed else 1 << bits):
        raise NativeReplayError("Explicit replay integer is outside its native storage domain")
    return value


def _source(value):
    if (not isinstance(value, dict) or value.get("kind") not in {"synthetic", "anonymized_live_replay"}
            or not isinstance(value.get("description"), str) or not value["description"].strip()):
        raise NativeReplayError("Replay needs attributed synthetic or anonymized_live_replay inputs")
    if value["kind"] == "anonymized_live_replay" and value.get("identifiers_anonymized") is not True:
        raise NativeReplayError("Live-derived inputs require caller-anonymized Card/Strategy/player/server identifiers")
    try:
        json.dumps(value, allow_nan=False)
    except (ValueError, TypeError) as exc:
        raise NativeReplayError("Replay source must be finite JSON data") from exc
    return deepcopy(value)


def _card(value):
    _exact(value, JSON_FIELDS)
    # Frozen player validation covers all integer fields. Seven supported false
    # routes retain, but never convert, raw stats; all finite f32 are supported.
    validate_player_json(dict(value, attack=0, hp=0))
    result = deepcopy(value)
    for key in ("attack", "hp"):
        number = value[key]
        if type(number) not in (int, float):
            raise NativeReplayError("Replay Card stats require explicit finite float32 numbers")
        try:
            converted = struct.unpack("<f", struct.pack("<f", number))[0]
        except (OverflowError, struct.error) as exc:
            raise NativeReplayError("Replay Card stat exceeds float32") from exc
        if not math.isfinite(converted):
            raise NativeReplayError("Replay Card stats must be finite float32")
        result[key] = converted
    return result


def validate_replay_json(value, excluded_fields):
    """Validate the exact original producer shape, without adding missing keys."""
    _exact(value, ROOT_KEYS)
    _exact(excluded_fields, {"side_0x60", "card_u16_0x3a", "dialog_id", "random_position"})
    for key in ("side_0x60", "card_u16_0x3a"):
        _exact(excluded_fields[key], SIDES)
    result = deepcopy(value)
    count = 0
    for side in SIDES:
        row = result["playerinfo" + side]
        _exact(row, set(BP_FIELDS) | {"name", "strategy", "card"})
        if not isinstance(row["name"], str) or len(row["name"].encode("utf-8")) > 1000 or "\0" in row["name"]:
            raise NativeReplayError("Explicit deidentified name label must be bounded UTF-8 without NUL")
        for key in BP_FIELDS:
            _integer(row[key])
        _exact(row["strategy"], {"uid", "id", "level", "exp", "locked"})
        for key, item in row["strategy"].items():
            _integer(item, 64 if key == "uid" else 16 if key == "locked" else 32,
                     signed=key not in {"uid", "locked"})
        if not isinstance(row["card"], list):
            raise NativeReplayError("Replay Card order must be an explicit list")
        row["card"] = [_card(card) for card in row["card"]]
        count += len(row["card"])
        unknown = excluded_fields["card_u16_0x3a"][side]
        if not isinstance(unknown, list) or len(unknown) != len(row["card"]):
            raise NativeReplayError("Every Card needs its source u16+0x3a, including explicit zeros")
        if _integer(excluded_fields["side_0x60"][side]) != 0 or any(_integer(v, 16, signed=False) != 0 for v in unknown):
            raise NativeReplayError("Nonzero BP+0x60/Card+0x3a cannot be represented by original Replay JSON")
    if count > 1000:
        raise NativeReplayError("Replay Card input budget exceeded")
    _exact(result["randinfo"], {"vectorrandom"})
    tape = result["randinfo"]["vectorrandom"]
    if (not isinstance(tape, list) or not 1 <= len(tape) <= 0x40000
            or any(type(v) is not int or not 1 <= v <= 100 for v in tape)):
        raise NativeReplayError("Replay requires the supported explicit 1..100 initial tape")
    if _integer(excluded_fields["random_position"]) != 0:
        raise NativeReplayError("Nonzero source RNG position is not represented by Replay JSON")
    _exact(result["specialinfo"], {"listextracard", "listvictoryconditon"})
    for key, limit in (("listextracard", 10), ("listvictoryconditon", 1000)):
        rows = result["specialinfo"][key]
        if not isinstance(rows, list) or len(rows) > limit:
            raise NativeReplayError("Replay SpecialInfo list shape/budget unsupported")
        names = {"downplayer"} | (set(EXTRA_MAP.values()) if key == "listextracard" else {"type", "value"})
        for row in rows:
            _exact(row, names)
            if type(row["downplayer"]) is not bool:
                raise NativeReplayError("Replay side flag must be an explicit bool")
            for field in names - {"downplayer"}:
                _integer(row[field])
    if _integer(excluded_fields["dialog_id"]) != 0:
        raise NativeReplayError("Nonzero Dialog cannot be represented by original SpecialInfo JSON")
    _exact(result["time"], TIME_KEYS)
    for number in result["time"].values():
        _integer(number, 16)
    commands = result["turnofstrategy"]
    if not isinstance(commands, list) or len(commands) > 1000:
        raise NativeReplayError("Replay strategy command list budget exceeded")
    for number in commands:
        _integer(number)
    return result


def replay_json_from_snapshot(snapshot, *, name_aliases, input_source):
    """Bridge the separately audited public initial Replay decoder output."""
    source = _source(input_source)
    if (not isinstance(snapshot, dict) or snapshot.get("status") != "completed"
            or "private_diagnostics" in snapshot):
        raise NativeReplayError("Only a completed public initial Replay snapshot is supported")
    _exact(name_aliases, SIDES)
    state = snapshot["state"]
    payload, excluded = {}, {"side_0x60": {}, "card_u16_0x3a": {},
                             "dialog_id": state["special_info"]["dialog_id"],
                             "random_position": state["random"]["position"]}
    for side in SIDES:
        raw = state["players"][side]
        if set(raw["fields"]) != {hex(v) for v in (*BP_FIELDS.values(), 0x60)}:
            raise NativeReplayError("Live Replay BP fields are missing or unsupported")
        cards = raw["cards"]
        if [row["slot"] for row in cards] != list(range(len(cards))):
            raise NativeReplayError("Live Replay Card slots are not complete and ordered")
        payload["playerinfo" + side] = {"name": name_aliases[side],
            **{key: raw["fields"][hex(offset)] for key, offset in BP_FIELDS.items()},
            "strategy": deepcopy(raw["strategy"]), "card": [deepcopy(row["card"]) for row in cards]}
        excluded["side_0x60"][side] = raw["fields"]["0x60"]
        excluded["card_u16_0x3a"][side] = [row["unknown_u16_at_3a"] for row in cards]
    special = state["special_info"]
    payload.update(randinfo={"vectorrandom": deepcopy(state["random"]["tape"])},
        specialinfo={"listextracard": [{"downplayer": row["down"], **{out: row[key] for key, out in EXTRA_MAP.items()}}
                                      for row in special["extra_cards"]],
                     "listvictoryconditon": [{"downplayer": row["down"], "type": row["type"], "value": row["value"]}
                                             for row in special["victory_conditions"]]},
        time=deepcopy(state["time"]["json_fields"]),
        turnofstrategy=deepcopy(state["strategy_command_turns"]["values"]))
    payload = validate_replay_json(payload, excluded)
    return {"native_replay_json": payload, "excluded_fields": excluded, "input_source": source,
            "decoder_sources": deepcopy(snapshot.get("sources")),
            "name_policy": "caller-supplied anonymous labels; original names were not read",
            "external_inputs": deepcopy(state["external_inputs"])}


class NativeReplayBattle(NativePlayerBattle, NativeBossBattle):
    """One VM for complete Card JSON and normal/boss initial Replay inputs."""

    def __init__(self, *args, **kwargs):
        self.replays = {}
        self.active_replay = None
        self.replay_start_readback = None
        self.replay_special_applied = None
        self.replay_vector_readbacks = {}
        super().__init__(*args, **kwargs)
        self.boundaries.append({"kind": "attributed_replay_json_input",
            "provider": "existing NativePlayer exact registered byte provider",
            "policy": "registered attributed/replay/<content_sha256>.json only; no host file read",
            "native_document": "original CCComAttribute constructor/parse/destructor",
            "source_sha256": SOURCE_SHA256})

    def _list_int(self, head):
        size, current = self.oracle.read64(head + 16), self.oracle.read64(head + 8)
        if size > 1000:
            raise NativeReplayError("Native Replay list count exceeds input budget")
        result = []
        for _ in range(size):
            if not current or current == head:
                raise NativeReplayError("Native Replay list ended before its count")
            result.append(self.oracle.read32(current + 16, signed=True))
            current = self.oracle.read64(current + 8)
        if current != head:
            raise NativeReplayError("Native Replay list did not end at its sentinel")
        return result

    @_guard_mutation
    def parse_replay_json(self, payload, *, excluded_fields, input_source):
        source = _source(input_source)
        payload = validate_replay_json(payload, excluded_fields)
        if self.logic is not None or not self.combat_readiness or not self.combat_readiness.get("passed"):
            raise NativeReplayError("Replay parsing requires complete combat configuration before battle initialization")
        if source["kind"] == "anonymized_live_replay":
            groups = [[c["uid"] for side in SIDES for c in payload["playerinfo" + side]["card"]],
                      [payload["playerinfo" + side]["strategy"]["uid"] for side in SIDES]]
            groups.extend([[payload["playerinfo" + side][key] for side in SIDES] for key in ("playerid", "serverid")])
            for group in groups:
                values = {v for v in group if v != 0}
                if values != set(range(1, len(values) + 1)):
                    raise NativeReplayError("Live-derived identifiers must be compact anonymous ordinals with zero preserved")
        raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8")
        path = "attributed/replay/" + sha256(raw).hexdigest() + ".json"
        self.player_json_fixtures[path] = raw
        self.player_json_sources[path] = source["kind"]
        owner = self.oracle.allocate(0xB0)
        self._call(JSON_OWNER_CTOR, owner)
        if not self._call(JSON_OWNER_PARSE, owner, self.oracle.cpp_string(path)) & 1 or self.oracle.read32(owner + 0xA0):
            raise NativeReplayError("Original RapidJSON rejected complete Replay JSON")
        replay = self.oracle.allocate(0x150)
        self._call(REPLAY_CTOR, replay)
        if not self._call(REPLAY_PARSE, replay, owner + 0x48) & 1:
            raise NativeReplayError("Original BattleReplay.parseFromJson rejected inputs")
        native, pointers = {"players": {}}, {}
        for index, side in enumerate(SIDES):
            pointer, expected = replay + index * 0x68, payload["playerinfo" + side]
            fields = {key: self.oracle.read32(pointer + offset, signed=True) for key, offset in BP_FIELDS.items()}
            fields["name"] = self.oracle.read_cpp_string(pointer).decode("utf-8")
            fields["strategy"] = {"uid": self.oracle.read64(pointer + 0x30),
                **{key: self.oracle.read32(pointer + offset, signed=True) for key, offset in (("id", 0x38), ("level", 0x3C), ("exp", 0x40))},
                "locked": struct.unpack("<H", self.oracle.uc.mem_read(pointer + 0x44, 2))[0]}
            if any(fields[key] != expected[key] for key in fields) or self.oracle.read32(pointer + 0x60, signed=True) != 0:
                raise NativeReplayError("Original Replay BP/Strategy does not match every explicit input")
            begin, end = self.oracle.read64(pointer + 0x48), self.oracle.read64(pointer + 0x50)
            if end < begin or end - begin != len(expected["card"]) * 64:
                raise NativeReplayError("Original Replay Card vector count/stride differs")
            pointers[side], fields["card"] = list(range(begin, end, 64)), []
            for card, wanted in zip(pointers[side], expected["card"]):
                # Native makeInfo validates the six identity/config fields only;
                # its throwaway result never replaces the parsed full Card.
                self.create_card(wanted["id"], wanted["level"], wanted["stars"],
                    blessing1=wanted["inscription"], blessing2=wanted["rune"], skin=wanted["skin"])
                actual = self.player_card_snapshot(card)
                if actual["fields"] != wanted or actual["unnamed_u16_at_0x3a"] != 0:
                    raise NativeReplayError("Original Replay Card did not preserve all fourteen fields")
                self.cards.append(card)
                self.card_inputs[card] = {"card_id": wanted["id"], "level": wanted["level"], "stars": wanted["stars"],
                    "blessing1": wanted["inscription"], "blessing2": wanted["rune"], "skin": wanted["skin"]}
                self.player_cards[card] = {"input": deepcopy(wanted), "native_card": actual,
                    "input_source": {"kind": "synthetic" if source["kind"] == "synthetic" else "anonymized_player_snapshot",
                                     "anonymized_uid": True, "description": source["description"]},
                    "player_owned_or_server_legal": None, "defaults_used_for_known_json_fields": [],
                    "source_sha256": SOURCE_SHA256}
                fields["card"].append(actual)
            native["players"][side] = fields
        begin, end = self.oracle.read64(replay + 0xD8), self.oracle.read64(replay + 0xE0)
        tape = payload["randinfo"]["vectorrandom"]
        if end - begin != len(tape) or list(self.oracle.uc.mem_read(begin, len(tape))) != tape or self.oracle.read32(replay + 0xD0) != 0:
            raise NativeReplayError("Original Replay RNG differs from explicit initial input")
        special = self._special_snapshot(replay + 0xF0)
        expected_special = {"dialog_id": 0,
            "extra_cards": [{"down": r["downplayer"], **{out: r[key] for key, out in
                (("cardid", "card_id"), ("cardlevel", "level"), ("cardstar", "stars"),
                 ("cardins", "blessing1"), ("cardrune", "blessing2"), ("cardskin", "skin"))}}
                            for r in payload["specialinfo"]["listextracard"]],
            "victory_conditions": [{"down": r["downplayer"], "type": r["type"], "value": r["value"]}
                                   for r in payload["specialinfo"]["listvictoryconditon"]]}
        if special != expected_special or self._list_int(replay + 0x128) != payload["turnofstrategy"]:
            raise NativeReplayError("Original Replay SpecialInfo/command list differs")
        time = dict(zip(TIME_KEYS, struct.unpack("<6h", self.oracle.uc.mem_read(replay + 0x140, 12))))
        if time != payload["time"]:
            raise NativeReplayError("Original Replay DateTime fields differ")
        self._call(JSON_OWNER_DTOR, owner)
        key = "replay:" + str(len(self.replays) + 1) + ":" + sha256(raw).hexdigest()[:12]
        snapshot = {"id": key, "input_source": source, "json_sha256": sha256(raw).hexdigest(),
            "native": native, "random": {"position": 0, "tape": tape}, "special_info": special,
            "time": time, "strategy_command_turns": deepcopy(payload["turnofstrategy"]),
            "excluded_source_fields": deepcopy(excluded_fields), "all_original_readbacks_passed": True,
            "player_legal": None, "source_sha256": SOURCE_SHA256}
        self.replays[key] = {"pointer": replay, "cards": pointers, "payload": payload, "snapshot": snapshot}
        return deepcopy(snapshot)

    def _special_source(self, source):
        if isinstance(source, dict) and set(source) == {"native_replay_special"}:
            if not self.active_replay or source["native_replay_special"] != self.active_replay["id"]:
                raise NativeReplayError("SpecialInfo token does not belong to this Replay initialization")
            record = self.replays[self.active_replay["id"]]
            return {"native_replay": self.active_replay["id"], "source": {"kind": "original_parsed_replay"},
                    "expected": deepcopy(record["snapshot"]["special_info"])}
        return super()._special_source(source)

    def _apply_special_info(self, prepared):
        if "native_replay" not in prepared:
            return super()._apply_special_info(prepared)
        if self.replay_special_applied is not None:
            raise NativeReplayError("Replay SpecialInfo must be applied exactly once")
        record = self.replays[prepared["native_replay"]]
        self._call(0x9D70E4, self.logic, record["pointer"] + 0xF0)
        actual = self._special_snapshot(self.logic + 0x128)
        if actual != prepared["expected"]:
            raise NativeReplayError("Runtime Replay SpecialInfo differs from parsed source")
        self.replay_special_applied = prepared["native_replay"]
        return {"source": prepared["source"], "native_before_start": actual}

    @_guard_mutation
    def initialize_from_replay(self, token, *, route, max_turns, boss_initialization, input_source):
        source = _source(input_source)
        if token not in self.replays or self.active_replay is not None or route not in ROUTES:
            raise NativeReplayError("Owned unused Replay token and an explicit supported false-stats route are required")
        if route in BOSS_ROUTES:
            if not isinstance(boss_initialization, dict) or boss_initialization.get("producer") != BOSS_ROUTES[route]:
                raise NativeReplayError("Selected boss route requires its own explicit response tuple producer")
        elif boss_initialization is not None:
            raise NativeReplayError("A normal Replay route cannot silently acquire boss tuple fields")
        record = self.replays[token]
        players = record["payload"]
        strategies = []
        for side in SIDES:
            row = players["playerinfo" + side]
            strategy = row["strategy"]
            if strategy["id"] < 0:
                raise NativeReplayError("Negative strategy ID has no supported explicit disabled policy")
            strategies.append({"id": strategy["id"], "level": strategy["level"], "round_gate": row["strategystartturn"]}
                              if strategy["id"] else None)
        self.active_replay = {"id": token, "route": route, "input_source": source,
                              "max_native_turns": max_turns, "boss_initialization": deepcopy(boss_initialization)}
        options = {"tape": bytes(record["snapshot"]["random"]["tape"]), "max_turns": max_turns,
            "wall_hp": tuple(players["playerinfo" + side]["hp"] for side in SIDES),
            "strategies": tuple(strategies), "special_info": {"native_replay_special": token}}
        if boss_initialization is not None:
            return NativeBossBattle.initialize_battle(self, record["cards"]["down"], record["cards"]["up"],
                                                       boss_initialization=boss_initialization, **options)
        return NativeBattle.initialize_battle(self, record["cards"]["down"], record["cards"]["up"], **options)

    def _call(self, target, *args, **kwargs):
        if self.active_replay is not None and target == 0x9D6C88:
            record = self.replays[self.active_replay["id"]]
            for index, side in enumerate(SIDES):
                original = record["pointer"] + index * 0x68 + 0x48
                expected_begin, expected_end = self.oracle.read64(original), self.oracle.read64(original + 8)
                actual_begin, actual_end = self.oracle.read64(args[index + 1]), self.oracle.read64(args[index + 1] + 8)
                expected = bytes(self.oracle.uc.mem_read(expected_begin, expected_end - expected_begin)) if expected_end > expected_begin else b""
                actual = bytes(self.oracle.uc.mem_read(actual_begin, actual_end - actual_begin)) if actual_end > actual_begin else b""
                if actual != expected:
                    raise NativeReplayError("Full64-byte Replay Card vector differs before native initPlayers")
                self.replay_vector_readbacks[side] = {"passed": True, "card_count": len(expected) // 64,
                    "parsed_vector_sha256": sha256(expected).hexdigest(),
                    "runtime_input_vector_sha256": sha256(actual).hexdigest()}
        if self.active_replay is not None and target == 0x9D71D8:
            record, full = self.replays[self.active_replay["id"]], []
            # Actual ABI is (BattleLogic*, downInfo*, upInfo*), not a side bool.
            super()._call(INIT_PLAYER_INFOS, args[0], record["pointer"], record["pointer"] + 0x68)
            for index, side in enumerate(SIDES):
                player = self.oracle.read64(args[0] + index * 8)
                instances = self._pointer_deque(player + 8)
                if len(instances) != len(record["cards"][side]):
                    raise NativeReplayError("Runtime Replay full-player deck count differs")
                for card, instance in zip(record["cards"][side], instances):
                    full.append({"side": side, "battle_card": self.full_battle_card_snapshot(
                        instance, source_card=card, use_runtime_stats=False)})
                expected = record["payload"]["playerinfo" + side]
                hp = super()._call(0xA0B8AC, player) & 0xFFFFFFFF
                if hp != expected["hp"]:
                    raise NativeReplayError("Native initPlayerInfos wall HP differs from parsed Replay")
                actual_strategy = self.strategy_snapshot(player)
                if expected["strategy"]["id"]:
                    wanted = {"id": expected["strategy"]["id"], "level": expected["strategy"]["level"],
                              "round_gate": expected["strategystartturn"]}
                    if actual_strategy is None or any(actual_strategy[k] != v for k, v in wanted.items()):
                        raise NativeReplayError("Native initPlayerInfos strategy differs from parsed Replay")
                elif actual_strategy is not None:
                    raise NativeReplayError("Disabled Replay strategy unexpectedly exists")
            commands = record["payload"]["turnofstrategy"]
            down = self.oracle.read64(args[0])
            if commands:
                super()._call(SET_STRATEGY_COMMAND, down, record["pointer"] + 0x128)
                if not self.oracle.uc.mem_read(down + 0x15A, 1)[0] or self._list_int(down + 0x170) != commands:
                    raise NativeReplayError("Native Replay command list was not copied exactly")
            elif self.oracle.uc.mem_read(down + 0x15A, 1)[0]:
                raise NativeReplayError("Empty source list unexpectedly enabled strategy command mode")
            if self._list_int(record["pointer"] + 0x128) != commands:
                raise NativeReplayError("Native command setter mutated the parsed Replay source list")
            if self.replay_special_applied != self.active_replay["id"]:
                raise NativeReplayError("Replay SpecialInfo was not applied before original start")
            self.replay_start_readback = {"passed": True, "full_player_cards": full,
                "full_card_vector_readbacks": deepcopy(self.replay_vector_readbacks),
                "command_list": deepcopy(commands), "down_command_mode": bool(commands),
                "player_info_consumer_va": hex(INIT_PLAYER_INFOS), "command_consumer_va": hex(SET_STRATEGY_COMMAND),
                "source_sha256": SOURCE_SHA256}
            self.player_battle_readback = deepcopy(self.replay_start_readback)
            self.input_readback["field_sources"]["Card"] = (
                "BattleReplay.parseFromJson -> BattlePlayerInfo.parseFromJson -> Card.parseFromJson; "
                "full64-byte parsed vectors retained; throwaway makeInfo only validates six identity/config fields")
        return super()._call(target, *args, **kwargs)

    def receipt(self):
        result = super().receipt()
        result["executor_sources"]["native_replay_sha256"] = SOURCE_SHA256
        result["native_initial_replay"] = {"decoded": [deepcopy(row["snapshot"]) for row in self.replays.values()],
            "active": deepcopy(self.active_replay), "before_start": deepcopy(self.replay_start_readback),
            "source_sha256": SOURCE_SHA256,
            "limits": ["Initial source reconstruction, not a full in-progress battle checkpoint.",
                       "Only seven explicitly selected bool=false routes; no Expedition/Def/Extends.",
                       "Native JSON omits BP+0x60, Dialog, Card+0x3a and RNG position; explicit nonzero source values block.",
                       "Route, maximum turns and boss tuple remain external attributed inputs; no server fact is fabricated.",
                       "Names and identifiers are caller-anonymized; no account, socket or process collection.",
                       "Native player full-field readbacks are performed explicitly despite class-dispatched base initialization."]}
        return result
