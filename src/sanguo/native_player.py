"""Full attributed player Card JSON through original RapidJSON and Card parsers.

No RapidJSON Value/Document ABI is built in Python: the original CCComAttribute
constructor and file parser create it. Only a narrow, content-addressed JSON IO
provider is added to the frozen combat wrapper. Missing fields are rejected.
"""

from copy import deepcopy
from hashlib import sha256
import json
import math
from pathlib import Path
import struct

from .native_battle import NativeBattle, FILEUTILS_GETTER
from .native_oracle import NativeOracleError


PLAYER_SOURCE_SHA256 = sha256(Path(__file__).read_bytes()).hexdigest()
JSON_OWNER_CTOR = 0xAF6A68
JSON_OWNER_PARSE = 0xAF8674
JSON_OWNER_DTOR = 0xAF6B18
JSON_DOCUMENT_OFFSET = 0x48
CARD_CTOR = 0x9D2A7C
CARD_JSON_PARSE = 0x9D40D8
CARD_MAX_LEVEL = 0x9D341C
JSON_FIELDS = {"uid", "id", "attack", "hp", "level", "exp", "stars", "locked",
               "bless", "lucky", "evolve", "inscription", "rune", "skin"}
INT_OFFSETS = {"id": 8, "level": 0x14, "exp": 0x18, "stars": 0x1C,
               "bless": 0x20, "inscription": 0x24, "rune": 0x28, "skin": 0x2C,
               "evolve": 0x30, "lucky": 0x34}


class NativePlayerError(ValueError):
    pass


def validate_player_json(payload):
    if not isinstance(payload, dict) or set(payload) != JSON_FIELDS:
        raise NativePlayerError("Full Card JSON needs exactly all fourteen known fields; missing/unknown fields are blocked")
    if type(payload["uid"]) is not int or not 0 <= payload["uid"] < 1 << 64:
        raise NativePlayerError("uid must be an explicit unsigned64 artificial instance identifier")
    for key in INT_OFFSETS:
        value = payload[key]
        minimum = 1 if key in {"id", "level", "stars"} else 0
        if type(value) is not int or not minimum <= value < 1 << 31:
            raise NativePlayerError(key + " must be an explicit nonnegative signed32 integer")
    if type(payload["locked"]) is not int or not 0 <= payload["locked"] < 1 << 16:
        raise NativePlayerError("locked must be an explicit raw unsigned16 value")
    for key in ("attack", "hp"):
        value = payload[key]
        if type(value) not in (int, float) or not math.isfinite(value) or not -(1 << 31) <= value < 1 << 31:
            raise NativePlayerError(key + " must be an explicit finite numeric value in the supported int32 conversion range")
        converted = struct.unpack("<f", struct.pack("<f", value))[0]
        if not math.isfinite(converted) or not -(1 << 31) <= converted < 1 << 31:
            raise NativePlayerError(key + " cannot be represented as finite float32")
    return deepcopy(payload)


class NativePlayerBattle(NativeBattle):
    """Frozen combat implementation plus a named, full-player initialization path."""

    def __init__(self, *args, **kwargs):
        self.player_json_fixtures = {}
        self.player_json_reads = []
        self.player_json_sources = {}
        self.player_cards = {}
        self.player_battle_readback = None
        super().__init__(*args, **kwargs)
        self._install_player_json_libc()

    def _install_player_json_libc(self):
        if {"memcmp", "realloc"} & self.oracle.stub_handlers.keys():
            raise NativePlayerError("Player JSON libc boundary was already customized")

        def bounded_memcmp(machine, arguments):
            size = arguments[2]
            if not 0 <= size <= 1_000_000:
                raise NativeOracleError("Player JSON memcmp exceeds its explicit bound")
            left, right = machine._host_read(arguments[0], size), machine._host_read(arguments[1], size)
            return next((a - b for a, b in zip(left, right) if a != b), 0)

        self.oracle.stub_handlers["memcmp"] = bounded_memcmp
        self.boundaries.append({"kind": "libc_dependency", "symbol": "memcmp", "maximum_bytes": 1_000_000,
            "semantics": "bounded bytewise comparison without NUL termination; first unequal unsigned-byte difference",
            "source_sha256": PLAYER_SOURCE_SHA256})

        def bounded_realloc(machine, arguments):
            address, size = arguments[:2]
            if not 0 <= size <= 1_000_000:
                raise NativeOracleError("Player JSON realloc exceeds its explicit bound")
            if address and address not in machine.allocations:
                raise NativeOracleError("Player JSON realloc received an unknown/freed allocation")
            if size == 0:
                if address:
                    machine.freed_allocations[address] = machine.allocations.pop(address)
                return 0
            replacement = machine.allocate(size)
            if address:
                previous_size = machine.allocations.pop(address)
                machine.write_memory(replacement, machine._host_read(address, min(previous_size, size)))
                machine.freed_allocations[address] = previous_size
            return replacement

        self.oracle.stub_handlers["realloc"] = bounded_realloc
        self.boundaries.append({"kind": "libc_dependency", "symbol": "realloc", "maximum_bytes": 1_000_000,
            "semantics": "new allocation and min(old allocation size,new size) byte copy; known live base pointers only; size zero frees",
            "source_sha256": PLAYER_SOURCE_SHA256})

    def _install_file_provider(self):
        oracle = self.oracle
        vtable, instance = oracle.allocate(0x28), oracle.allocate(16)

        def get_file_data(machine, arguments):
            if arguments[0] != instance or not arguments[3]:
                raise NativeOracleError("Unexpected player FileUtils ABI")
            path = machine.string(arguments[1]).decode("utf-8")
            mode = machine.string(arguments[2])
            if path in self.player_json_fixtures:
                if mode != b"r":
                    raise NativeOracleError("Artificial player JSON requires the original text-read mode")
                raw = self.player_json_fixtures[path]
                self.player_json_reads.append({"path": path, "bytes": len(raw), "sha256": sha256(raw).hexdigest(),
                                               "origin": self.player_json_sources[path]})
            else:
                if mode != b"rb":
                    raise NativeOracleError("Unregistered JSON/text path is outside the provider")
                raw = self.provider.read(path)
            data = machine.bytes(raw)
            machine.write64(arguments[3], len(raw))
            return data

        address = oracle.make_stub("manifest_xml_or_artificial_player_json_getFileData", get_file_data)
        oracle.write64(vtable + 0x20, address)
        oracle.write64(instance, vtable)
        oracle.override(FILEUTILS_GETTER, lambda machine, arguments: instance,
                        label="CCFileUtils singleton -> manifest XML and registered artificial player JSON")
        self.boundaries.append({"kind": "io_dependency_injection", "native_getter_va": hex(FILEUTILS_GETTER),
            "vtable_offset": "0x20", "xml_policy": "unchanged manifest-only rb reads",
            "json_policy": "exact registered attributed/player/<content_sha256>.json path; text mode r; no host file read",
            "source_sha256": PLAYER_SOURCE_SHA256})

    def player_card_snapshot(self, card):
        fields = {key: self.oracle.read32(card + offset, signed=True) for key, offset in INT_OFFSETS.items()}
        fields.update(uid=self.oracle.read64(card),
                      attack=struct.unpack("<f", self.oracle.uc.mem_read(card + 0xC, 4))[0],
                      hp=struct.unpack("<f", self.oracle.uc.mem_read(card + 0x10, 4))[0],
                      locked=struct.unpack("<H", self.oracle.uc.mem_read(card + 0x38, 2))[0])
        return {"fields": fields, "get_max_level": self._signed_call(CARD_MAX_LEVEL, card),
                "native_attack_base": self._signed_call(0x9D2BB8, card),
                "native_hp_base": self._signed_call(0x9D2DC0, card),
                "unnamed_u16_at_0x3a": struct.unpack("<H", self.oracle.uc.mem_read(card + 0x3A, 2))[0],
                "unnamed_field_source": "native Card constructor; not a JSON/account fact"}

    def _signed_call(self, target, pointer):
        value = self._call(target, pointer) & 0xFFFFFFFF
        return value if value < 1 << 31 else value - (1 << 32)

    def create_player_card(self, payload, *, input_source):
        payload = validate_player_json(payload)
        if not isinstance(input_source, dict) or not input_source.get("description"):
            raise NativePlayerError("Full player input requires explicit source attribution")
        kind = input_source.get("kind")
        if kind not in {"synthetic", "anonymized_player_snapshot"}:
            raise NativePlayerError("Only synthetic or explicitly anonymized player snapshots are supported")
        if kind == "anonymized_player_snapshot" and input_source.get("anonymized_uid") is not True:
            raise NativePlayerError("Player snapshots require a caller-sanitized anonymous ordinal uid")
        if self.failure is not None or self.logic is not None:
            raise NativePlayerError("Create full player cards in a usable session before battle initialization")
        if not self.combat_readiness or not self.combat_readiness.get("passed"):
            raise NativePlayerError("Full player Card initialization requires verified combat configuration")
        if not self.get_config("CardBaseInfo.xml", payload["id"]):
            raise NativePlayerError("Unknown CardID")
        for key in ("inscription", "rune"):
            if payload[key] and not self.get_config("CardSkill.xml", payload[key]):
                raise NativePlayerError("Unknown equipment SkillID")
        if payload["skin"] and not self.get_config("Skin.xml", payload["skin"]):
            raise NativePlayerError("Unknown skin ID")
        raw = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8")
        path = "attributed/player/" + sha256(raw).hexdigest() + ".json"
        self.player_json_fixtures[path] = raw
        self.player_json_sources[path] = kind
        try:
            owner = self.oracle.allocate(0xB0)
            self._call(JSON_OWNER_CTOR, owner)
            if not self._call(JSON_OWNER_PARSE, owner, self.oracle.cpp_string(path)) & 1:
                raise NativePlayerError("Original JSON parser rejected the artificial fixture")
            if self.oracle.read32(owner + 0xA0) != 0:
                raise NativePlayerError("Original RapidJSON Document reports a parse error")
            card = self.oracle.allocate(0x40)
            self._call(CARD_CTOR, card)
            if not self._call(CARD_JSON_PARSE, card, owner + JSON_DOCUMENT_OFFSET) & 1:
                raise NativePlayerError("Original Card.parseFromJson rejected the complete fixture")
            readback = self.player_card_snapshot(card)
            expected = dict(payload)
            for key in ("attack", "hp"):
                expected[key] = struct.unpack("<f", struct.pack("<f", expected[key]))[0]
            if readback["fields"] != expected:
                raise NativePlayerError("Full native Card fields differ from the JSON input")
            self._call(JSON_OWNER_DTOR, owner)
            self.cards.append(card)
            self.card_inputs[card] = {"card_id": payload["id"], "level": payload["level"], "stars": payload["stars"],
                "blessing1": payload["inscription"], "blessing2": payload["rune"], "skin": payload["skin"]}
            self.player_cards[card] = {"input": deepcopy(payload), "input_source": deepcopy(input_source),
                "fixture_path": path, "fixture_sha256": sha256(raw).hexdigest(), "native_card": readback,
                "defaults_used_for_known_json_fields": [], "source_sha256": PLAYER_SOURCE_SHA256,
                "player_owned_or_server_legal": None}
            return card
        except Exception as exc:
            if self.failure is None:
                self.failure = {"entry": "create_player_card", "error": str(exc)}
            raise

    def inspect_player_battle_card(self, card, *, use_runtime_stats):
        if card not in self.player_cards or type(use_runtime_stats) is not bool:
            raise NativePlayerError("Owned full-player Card and explicit constructor mode are required")
        instance = self.oracle.allocate(0x188)
        self._call(0x9DA80C, instance, card, int(use_runtime_stats))
        return self.full_battle_card_snapshot(instance, source_card=card, use_runtime_stats=use_runtime_stats)

    def full_battle_card_snapshot(self, instance, *, source_card, use_runtime_stats):
        if source_card not in self.player_cards:
            raise NativePlayerError("Unknown full-player source Card")
        result = self.card_snapshot(instance)
        result.update(evolve=self.oracle.read32(instance + 0x74, signed=True),
                      exp=self.oracle.read32(instance + 0x68, signed=True),
                      hp_base=self._signed_call(0x9DB27C, instance),
                      attack_base=self._signed_call(0x9DB26C, instance),
                      use_runtime_stats=use_runtime_stats)
        result.update(inscription=result["blessing1"], rune=result["blessing2"])
        source = self.player_cards[source_card]["native_card"]
        for field, source_field in (("card_id", "id"), ("level", "level"), ("stars", "stars"),
                                    ("inscription", "inscription"), ("rune", "rune"), ("skin", "skin"),
                                    ("evolve", "evolve"), ("exp", "exp")):
            if result[field] != source["fields"][source_field]:
                if self.failure is None:
                    self.failure = {"entry": "full_player_battle_readback", "field": field,
                                    "error": "Full-player field did not survive original BattleCard construction"}
                raise NativePlayerError("Full-player " + field + " did not survive original BattleCard construction")
        return result

    def initialize_battle(self, player_down, player_up, *, tape, max_turns, wall_hp, strategies,
                          extra_skills=((), ()), extra_cards=((), ()), special_info=None):
        if any(card in self.player_cards for side in extra_cards for card in side):
            raise NativePlayerError("Full-player cards cannot use the six-field addExtraCard path; full preplaced producer is unresolved")
        result = super().initialize_battle(player_down, player_up, tape=tape, max_turns=max_turns,
            wall_hp=wall_hp, strategies=strategies, extra_skills=extra_skills, extra_cards=extra_cards,
            special_info=special_info)
        try:
            full = []
            for side, inputs in enumerate((player_down, player_up)):
                player = self.oracle.read64(self.logic + side * 8)
                instances = self._pointer_deque(player + 8)
                if len(instances) != len(inputs):
                    raise NativePlayerError("Full-player native deck count differs from its explicit input")
                for source, instance in zip(inputs, instances):
                    if source in self.player_cards:
                        full.append({"side": "down" if side == 0 else "up", "source_input": deepcopy(self.player_cards[source]),
                            "battle_card": self.full_battle_card_snapshot(instance, source_card=source, use_runtime_stats=False)})
            self.player_battle_readback = {"full_player_cards": full, "passed": True,
                                          "source_sha256": PLAYER_SOURCE_SHA256}
            self.input_readback["field_sources"]["Card"] = (
                "full-player inputs: native RapidJSON -> Card.parseFromJson 0x9d40d8; "
                "other inputs: explicitly supplied existing producer; no account/ownership inference")
            return result
        except Exception as exc:
            if self.failure is None:
                self.failure = {"entry": "full_player_battle_readback", "error": str(exc)}
            raise

    def receipt(self):
        result = super().receipt()
        result["full_player_initialization"] = {"source_sha256": PLAYER_SOURCE_SHA256,
            "cards": deepcopy(self.player_cards), "json_reads": deepcopy(self.player_json_reads),
            "battle_readback": deepcopy(self.player_battle_readback),
            "known_json_fields_defaulted": False,
            "account_data_used": any(row["input_source"]["kind"] == "anonymized_player_snapshot"
                                     for row in self.player_cards.values()),
            "limits": ["完整人工fixture不等於玩家持有或伺服器接受。",
                       "匿名持有快照的uid由呼叫端替換成ordinal；本模組不讀帳號或原UID。",
                       "locked/bless/lucky完整保留，不由欄名自行補養成效果。",
                       "普通BattleCard constructor不用attack/hp作當下值；true模式另作明示窄查。"]}
        return result
