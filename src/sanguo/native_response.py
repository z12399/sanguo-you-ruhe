"""Original socket response parsing and final enemy Card producer adapter.

Inputs are complete uncompressed message bodies (including native command ID),
not XML descriptors or authenticated network captures. Synthetic bodies are
written by the client's own Message::create implementation.
"""

from copy import deepcopy
from hashlib import sha256
import math
from pathlib import Path
import struct

from .native_battle import NativeBattle, _guard_mutation
from .native_boss import NativeBossBattle, PRODUCERS
from .native_oracle import NativeOracleError


SOURCE_SHA256 = sha256(Path(__file__).read_bytes()).hexdigest()
MESSAGE_TYPES = {
    "battle_start": {"ctor": 0xA5CD24, "create": 0xA5CDB8, "parse": 0xA5CE44, "bytes": 0xE8,
                     "enemy": 0x28, "random": 0x90, "special": 0xB0, "boss_producer": None},
    "boss_start": {"ctor": 0xA65CFC, "create": 0xA65D80, "parse": 0xA65E10, "bytes": 0x278,
                   "enemy": 0x1F0, "random": 0x258, "special": None, "boss_producer": "special_boss_response"},
    "guild_boss_start": {"ctor": 0xA66B5C, "create": 0xA66CA4, "parse": 0xA66D30, "bytes": 0x298,
                         "enemy": 0x1E8, "random": 0x250, "special": None, "boss_producer": "guild_boss_response"},
    "guild_instance_start": {"ctor": 0xA71BA0, "create": 0xA71C20, "parse": 0xA71CC0, "bytes": 0x278,
                             "enemy": 0x1F0, "random": 0x258, "special": None, "boss_producer": "guild_instance_response"},
}
# Their actual vtables inherit MessageReturnBattleStart's wire methods; only
# constructors/command IDs differ. Factory object sizes are all0xe8.
for _kind, _constructor in (("tower_start", 0xA6B508), ("smash_start", 0xA75368), ("rog_start", 0xA76AC4)):
    MESSAGE_TYPES[_kind] = dict(MESSAGE_TYPES["battle_start"], ctor=_constructor)
SIDE_FIELDS = (0x18, 0x1C, 0x20, 0x24, 0x28, 0x2C, 0x60)
CARD_INTEGER_FIELDS = (8, 0x14, 0x18, 0x1C, 0x20, 0x24, 0x28, 0x2C, 0x30, 0x34)


def _signed32(value):
    return value if value < 1 << 31 else value - (1 << 32)


class NativeResponseBattle(NativeBossBattle):
    """Socket parser plus actual response Card vector, under frozen native code."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.responses = {}
        self.response_fixture_receipts = []
        self.active_response = None
        self.response_start_readback = None
        self.response_primary_vector_readback = None
        self.response_special_applied_id = None
        self.response_vtable_readbacks = []
        self.response_player_ctor_calls = []

        def player_constructor(machine, pc, size, context):
            if self.active_response is None:
                return
            if len(self.response_player_ctor_calls) >= 1000:
                raise NativeOracleError("Response player-constructor observation budget exhausted")
            self.response_player_ctor_calls.append({
                "logic": hex(machine.reg_read(self.oracle.regs.UC_ARM64_REG_X2)),
                "native_stats_bool_w3": machine.reg_read(self.oracle.regs.UC_ARM64_REG_W3),
                "return_va": hex(machine.reg_read(self.oracle.regs.UC_ARM64_REG_LR) - self.oracle.BASE)})

        address = self.oracle.BASE + 0xA087AC
        self.oracle.uc.hook_add(self.oracle.uc_api.UC_HOOK_CODE, player_constructor, begin=address, end=address)

        def checked_copy(machine, arguments):
            destination, source, size, bound = arguments[:4]
            if size > bound or size > 0x40000:
                raise NativeOracleError("Socket __memcpy_chk exceeds explicit destination bound")
            if size:
                if destination < machine.OBJECTS + 0x1000 and destination + size > machine.OBJECTS:
                    raise NativeOracleError("Socket __memcpy_chk cannot write imported objects")
                machine.uc.mem_write(destination, machine._host_read(source, size))
            return destination

        if "__memcpy_chk" in self.oracle.stub_handlers:
            raise NativeOracleError("Socket checked-copy boundary already installed")
        self.oracle.stub_handlers["__memcpy_chk"] = checked_copy
        self.boundaries.append({"kind": "libc_dependency", "symbol": "__memcpy_chk",
                                "semantics": "copy exactly n bytes only if n<=destination object size; max0x40000",
                                "source": "SocketPackageIn constructor 0xa48d7c..80"})

    def _message(self, kind):
        if not isinstance(kind, str) or kind not in MESSAGE_TYPES:
            raise NativeOracleError("Unsupported native response kind")
        spec = MESSAGE_TYPES[kind]
        pointer = self.oracle.allocate(spec["bytes"])
        self._call(spec["ctor"], pointer)
        vtable = self.oracle.read64(pointer)
        methods = [self.oracle.read64(vtable + index * 8) - self.oracle.BASE for index in range(6)]
        if spec["create"] not in methods or spec["parse"] not in methods:
            raise NativeOracleError("Native response vtable does not bind the declared writer/parser")
        self.response_vtable_readbacks.append({"kind": kind, "passed": True, "function_vas": [hex(va) for va in methods],
                                               "writer": hex(spec["create"]), "parser": hex(spec["parse"])})
        return pointer, spec

    @_guard_mutation
    def create_response_fixture(self, kind, *, enemy_cards, enemy_name, enemy_fields,
                                enemy_strategy, tape, response_fields, input_source, special_info=None):
        """Native writer for deidentified fixtures; never generates server facts.

        Unspecified protocol fields retain original native constructor defaults,
        recorded as synthetic defaults. Their byte order is never hand-built.
        """
        if not isinstance(input_source, dict) or input_source.get("kind") != "synthetic_offline_fixture":
            raise NativeOracleError("Fixture writer requires synthetic_offline_fixture source")
        if (not isinstance(enemy_cards, (list, tuple)) or (not enemy_cards and special_info is None)
                or any(card not in self.cards for card in enemy_cards)):
            raise NativeOracleError("Fixture enemy cards must be owned native Card objects")
        if not isinstance(enemy_name, str) or len(enemy_name.encode("utf-8")) > 1000:
            raise NativeOracleError("Fixture enemy name must be bounded UTF-8 text")
        if not isinstance(enemy_fields, dict) or set(enemy_fields) != {hex(offset) for offset in SIDE_FIELDS}:
            raise NativeOracleError("Fixture requires all seven opaque BattlePlayerInfo numeric fields")
        if any(type(value) is not int or not -(1 << 31) <= value < 1 << 31 for value in enemy_fields.values()):
            raise NativeOracleError("Fixture BattlePlayerInfo fields must be signed32")
        if (not isinstance(enemy_strategy, dict) or set(enemy_strategy) != {"uid", "id", "level", "field_10", "field_14"}
                or any(type(value) is not int for value in enemy_strategy.values())
                or not 0 <= enemy_strategy["uid"] < 1 << 64 or not 0 <= enemy_strategy["field_14"] < 1 << 16
                or any(not -(1 << 31) <= enemy_strategy[key] < 1 << 31 for key in ("id", "level", "field_10"))):
            raise NativeOracleError("Fixture requires exact native Strategy wire fields")
        if not isinstance(tape, bytes) or not tape or any(not 1 <= byte <= 100 for byte in tape):
            raise NativeOracleError("Fixture requires explicit 1..100 battle tape")
        pointer, spec = self._message(kind)
        fields = {} if spec["boss_producer"] is None else set(PRODUCERS[spec["boss_producer"]]["fields"])
        if not isinstance(response_fields, dict) or set(response_fields) != set(fields):
            raise NativeOracleError("Fixture response tuple fields do not match kind")
        if any(type(value) is not int or not -(1 << 31) <= value < 1 << 31 for value in response_fields.values()):
            raise NativeOracleError("Fixture tuple fields must be signed32")
        for offset, value in response_fields.items():
            self.oracle.write32(pointer + int(offset, 16), value)
        # The original ctor supplies initialized std::string/vector/list objects.
        side = pointer + spec["enemy"]
        name = self.oracle.cpp_string(enemy_name)
        self.oracle.uc.mem_write(side, bytes(self.oracle.uc.mem_read(name, 24)))
        for offset in SIDE_FIELDS:
            self.oracle.write32(side + offset, enemy_fields[hex(offset)])
        strategy = side + 0x30
        self.oracle.write64(strategy, enemy_strategy["uid"])
        for offset, key in ((8, "id"), (12, "level"), (16, "field_10")):
            self.oracle.write32(strategy + offset, enemy_strategy[key])
        self.oracle.uc.mem_write(strategy + 20, struct.pack("<H", enemy_strategy["field_14"]))
        vector = self._card_vector(enemy_cards)
        self.oracle.uc.mem_write(side + 0x48, bytes(self.oracle.uc.mem_read(vector, 24)))
        random, data = pointer + spec["random"], self.oracle.bytes(tape)
        self.oracle.write32(random, 0)
        for offset, value in ((8, data), (16, data + len(tape)), (24, data + len(tape))):
            self.oracle.write64(random + offset, value)
        if special_info is not None:
            if spec["special"] is None:
                raise NativeOracleError("Selected message has no SpecialInfo field")
            prepared = self._special_source(special_info)
            holder = self.oracle.allocate(8)
            path = self.oracle.cpp_string(prepared["source"]["member"])
            self.oracle.uc.reg_write(self.oracle.regs.UC_ARM64_REG_X8, holder)
            self._call(0x6ED838, path, instruction_limit=100_000_000)
            element = self.oracle.read64(holder)
            for tag, index in prepared["segments"]:
                name = self.oracle.bytes(tag.encode("ascii"))
                element = self._call(0xBB25B8, element, name)
                for _ in range(int(index) - 1):
                    element = self._call(0xBB2780, element, name)
                if not element:
                    raise NativeOracleError("Native fixture SpecialInfo source path does not exist")
            self._call(0xA13EB0, pointer + spec["special"], element)
            if self._special_snapshot(pointer + spec["special"]) != prepared["expected"]:
                raise NativeOracleError("Native fixture SpecialInfo differs from manifest source")
        body = self._serialize_message(pointer, spec)
        self.response_fixture_receipts.append({"kind": kind, "body_sha256": sha256(body).hexdigest(),
            "body_bytes": len(body), "input_source": deepcopy(input_source), "writer_va": hex(spec["create"]),
            "constructor_default_scope": "synthetic RoleBase/header/metadata defaults; player-side inputs remain explicit and are not reconstructed from these defaults",
            "expected_enemy": self._response_side_snapshot(side), "response_fields": deepcopy(response_fields),
            "expected_random_tape": list(tape), "special_info_source": deepcopy(special_info)})
        return body

    def _serialize_message(self, pointer, spec):
        # SocketPackage is a zero pointer/capacity/length POD. Original write()
        # allocates/grows it; no host packet field serialization is performed.
        package = self.oracle.allocate(16)
        self._call(spec["create"], pointer, package)
        length, buffer = self.oracle.read32(package + 12), self.oracle.read64(package)
        if not 4 <= length <= 0x40000:
            raise NativeOracleError("Native fixture writer produced invalid packet length")
        body = bytes(self.oracle.uc.mem_read(buffer, length))
        return body

    def _raw_card_snapshot(self, pointer):
        oracle = self.oracle
        attack = struct.unpack("<f", oracle.uc.mem_read(pointer + 12, 4))[0]
        hp = struct.unpack("<f", oracle.uc.mem_read(pointer + 16, 4))[0]
        if not math.isfinite(attack) or not math.isfinite(hp):
            raise NativeOracleError("Native response Card attack/hp must be finite float32")
        record = {hex(offset): oracle.read32(pointer + offset, signed=True) for offset in CARD_INTEGER_FIELDS}
        record.update({"uid_u64": oracle.read64(pointer),
                       "attack_float32": attack,
                       "hp_float32": hp,
                       "u16_at_38": struct.unpack("<H", oracle.uc.mem_read(pointer + 0x38, 2))[0],
                       "u16_at_3a": struct.unpack("<H", oracle.uc.mem_read(pointer + 0x3A, 2))[0],
                       "object_bytes_sha256": sha256(bytes(oracle.uc.mem_read(pointer, 64))).hexdigest()})
        return record

    def _response_side_snapshot(self, side):
        begin, end = self.oracle.read64(side + 0x48), self.oracle.read64(side + 0x50)
        if end < begin or (end - begin) % 64 or end - begin > 0x40000:
            raise NativeOracleError("Invalid native response Card vector")
        strategy = side + 0x30
        return {"name": self.oracle.read_cpp_string(side).decode("utf-8"),
                "fields": {hex(offset): self.oracle.read32(side + offset, signed=True) for offset in SIDE_FIELDS},
                "strategy": {"uid": self.oracle.read64(strategy), "id": self.oracle.read32(strategy + 8, signed=True),
                             "level": self.oracle.read32(strategy + 12, signed=True),
                             "field_10": self.oracle.read32(strategy + 16, signed=True),
                             "field_14": struct.unpack("<H", self.oracle.uc.mem_read(strategy + 20, 2))[0]},
                "cards": [self._raw_card_snapshot(card) for card in range(begin, end, 64)]}

    def _special_source(self, source):
        if isinstance(source, dict) and set(source) == {"native_response_special"}:
            key = source["native_response_special"]
            if self.active_response is None or key != self.active_response["id"] or key not in self.responses:
                raise NativeOracleError("SpecialInfo response token does not belong to this initialization")
            record = self.responses[key]
            if record["spec"]["special"] is None:
                raise NativeOracleError("Selected native response has no SpecialInfo field")
            return {"native_response": key, "source": {"kind": "native_parsed_response", "response_id": key,
                    "body_sha256": record["snapshot"]["body_sha256"]}, "expected": deepcopy(record["snapshot"]["special_info"])}
        return super()._special_source(source)

    def _apply_special_info(self, prepared):
        if "native_response" not in prepared:
            return super()._apply_special_info(prepared)
        key = prepared["native_response"]
        if self.response_special_applied_id is not None:
            raise NativeOracleError("Native response SpecialInfo cannot be applied twice")
        record = self.responses[key]
        super()._call(0x9D70E4, self.logic, record["message"] + record["spec"]["special"])
        actual = self._special_snapshot(self.logic + 0x128)
        if actual != prepared["expected"]:
            raise NativeOracleError("Runtime SpecialInfo differs from native parsed response")
        self.response_special_applied_id = key
        return {"source": prepared["source"], "native_before_start": actual,
                "field_sources": {"parser": "MessageReturnBattleStart.parse -> BattleSpecialInfo.parse",
                                  "consumer": "original setCardBattleSpecialInfo0x9d70e4"}}

    @_guard_mutation
    def parse_response_body(self, kind, body, *, input_source):
        if not isinstance(body, bytes) or not 4 <= len(body) <= 0x40000:
            raise NativeOracleError("Response requires bounded complete uncompressed body bytes including command")
        if not isinstance(input_source, dict) or not input_source:
            raise NativeOracleError("Response bytes require explicit source attribution")
        message, spec = self._message(kind)
        expected_command = self.oracle.read32(message + 8)
        packet = self.oracle.allocate(0x30)
        self._call(0xA48D18, packet, self.oracle.bytes(body), len(body), 1)
        # readHead normally consumes the command after decompression. Body-only
        # input explicitly uses the same original read() to reproduce that step.
        if self._call(0xA48FD4, packet, packet + 8, 4, 1) != 1:
            raise NativeOracleError("Native response command read failed")
        if self.oracle.read32(packet + 8) != expected_command:
            raise NativeOracleError("Response command does not match native message kind")
        if self._call(spec["parse"], message, packet, instruction_limit=100_000_000) != 1:
            raise NativeOracleError("Original native response parser rejected body")
        consumed = self.oracle.read32(packet + 0x10)
        if consumed != len(body):
            raise NativeOracleError("Native response parser did not consume the complete body")
        if self.oracle.read32(message + 0x10, signed=True) != 0:
            raise NativeOracleError("Response result code is not successful; no battle is usable")
        roundtrip = self._serialize_message(message, spec)
        if roundtrip != body:
            raise NativeOracleError("Native response parse/create roundtrip differs from complete source bytes")
        side, random = message + spec["enemy"], message + spec["random"]
        begin, end = self.oracle.read64(random + 8), self.oracle.read64(random + 16)
        if end < begin or end - begin > 0x40000:
            raise NativeOracleError("Invalid native response random vector")
        tape = bytes(self.oracle.uc.mem_read(begin, end - begin))
        if not tape or any(not 1 <= value <= 100 for value in tape) or self.oracle.read32(random) != 0:
            raise NativeOracleError("Native response tape is outside supported 1..100 replay domain")
        key = f"response:{len(self.responses) + 1}:{sha256(body).hexdigest()[:12]}"
        snapshot = {"id": key, "kind": kind, "body_sha256": sha256(body).hexdigest(), "body_bytes": len(body),
                    "native_bytes_consumed": consumed, "command": expected_command, "input_source": deepcopy(input_source),
                    "complete_native_roundtrip_bytes_equal": True,
                    "source_status": "explicit_body_not_authenticated_server_response",
                    "runtime_card_stats_route": {"initializer_va": "0x9d6c88", "constructor_stats_bool": False,
                        "float_attack_hp_policy": "preserved in parsed Card; these seven real initPlayers routes recompute from native base getters",
                        "excluded_variants": ["initPlayersExpedition", "initPlayersDef", "initPlayersExtends"]},
                    "enemy": self._response_side_snapshot(side), "random_tape": list(tape),
                    "special_info": self._special_snapshot(message + spec["special"]) if spec["special"] else None,
                    "response_fields": {field: self.oracle.read32(message + int(field, 16), signed=True)
                                        for field in PRODUCERS[spec["boss_producer"]]["fields"]} if spec["boss_producer"] else {}}
        self.responses[key] = {"message": message, "spec": spec, "snapshot": snapshot}
        return deepcopy(snapshot)

    @_guard_mutation
    def initialize_from_response(self, response_id, *, player_cards, player_wall_hp, player_strategy,
                                 max_turns, input_source, player_extra_skills=()):
        if response_id not in self.responses or self.active_response is not None:
            raise NativeOracleError("Unknown or already used native response token")
        record = self.responses[response_id]
        if not isinstance(input_source, dict) or not input_source:
            raise NativeOracleError("Response battle requires explicit caller input source")
        side = record["message"] + record["spec"]["enemy"]
        begin, end = self.oracle.read64(side + 0x48), self.oracle.read64(side + 0x50)
        cards = []
        for pointer in range(begin, end, 64):
            wanted = {name: self.oracle.read32(pointer + offset, signed=True) for name, offset in
                      (("card_id", 8), ("level", 0x14), ("stars", 0x1C), ("blessing1", 0x24),
                       ("blessing2", 0x28), ("skin", 0x2C))}
            # Validate supported identities using native makeInfo readback, then
            # adopt the actual parsed 64-byte Card rather than reconstructing it.
            self.create_card(wanted["card_id"], wanted["level"], wanted["stars"],
                             blessing1=wanted["blessing1"], blessing2=wanted["blessing2"], skin=wanted["skin"])
            self.cards.append(pointer)
            self.card_inputs[pointer] = wanted
            cards.append(pointer)
        special_snapshot = record["snapshot"]["special_info"]
        if not cards and not (special_snapshot and any(not row["down"] for row in special_snapshot["extra_cards"])):
            raise NativeOracleError("This response adapter requires a nonempty primary enemy vector")
        enemy = record["snapshot"]["enemy"]
        strategy = enemy["strategy"]
        strategy_input = ({"id": strategy["id"], "level": strategy["level"], "round_gate": enemy["fields"]["0x28"]}
                          if strategy["id"] > 0 else None)
        options = {"tape": bytes(record["snapshot"]["random_tape"]), "wall_hp": (player_wall_hp, enemy["fields"]["0x24"]),
                   "strategies": (player_strategy, strategy_input), "max_turns": max_turns,
                   "extra_skills": (player_extra_skills, ())}
        self.active_response = {"id": response_id, "input_source": deepcopy(input_source)}
        if special_snapshot is not None:
            options["special_info"] = {"native_response_special": response_id}
        if record["spec"]["boss_producer"]:
            fields = record["snapshot"]["response_fields"]
            position = fields["0x14"]
            if not 0 <= position < len(cards):
                raise NativeOracleError("Parsed boss position does not select an enemy Card")
            options["boss_initialization"] = {"producer": record["spec"]["boss_producer"], "response_fields": fields,
                "expected_card_id": self.card_inputs[cards[position]]["card_id"],
                "input_source": {"native_parsed_response": response_id, "body_sha256": record["snapshot"]["body_sha256"]}}
            return NativeBossBattle.initialize_battle(self, player_cards, cards, **options)
        return NativeBattle.initialize_battle(self, player_cards, cards, **options)

    def _call(self, target, *arguments, **options):
        if getattr(self, "active_response", None) is not None and target == 0x9D6C88:
            record = self.responses[self.active_response["id"]]
            side = record["message"] + record["spec"]["enemy"]
            original_begin, original_end = self.oracle.read64(side + 0x48), self.oracle.read64(side + 0x50)
            copied_begin, copied_end = self.oracle.read64(arguments[2]), self.oracle.read64(arguments[2] + 8)
            original = bytes(self.oracle.uc.mem_read(original_begin, original_end - original_begin)) if original_end > original_begin else b""
            copied = bytes(self.oracle.uc.mem_read(copied_begin, copied_end - copied_begin)) if copied_end > copied_begin else b""
            if copied != original:
                raise NativeOracleError("Runtime input vector differs from native parsed 64-byte Cards")
            self.response_primary_vector_readback = {"passed": True, "card_count": len(original) // 64,
                "parsed_vector_sha256": sha256(original).hexdigest(), "runtime_input_vector_sha256": sha256(copied).hexdigest()}
        if getattr(self, "active_response", None) is not None and target == 0x9D71D8:
            record = self.responses[self.active_response["id"]]
            side = record["message"] + record["spec"]["enemy"]
            if (len(self.response_player_ctor_calls) != 2
                    or any(row["native_stats_bool_w3"] != 0 or row["logic"] != hex(arguments[0])
                           for row in self.response_player_ctor_calls)):
                raise NativeOracleError("Actual native player constructor did not use the supported bool=false route")
            # Exactly the native consumer used by all four real start callsites.
            super()._call(0x9D6F98, arguments[0], 0, side)
            special = record["spec"]["special"]
            if special is not None:
                if self.response_special_applied_id != self.active_response["id"]:
                    raise NativeOracleError("Native response SpecialInfo was not applied before preflight")
                if self._special_snapshot(arguments[0] + 0x128) != record["snapshot"]["special_info"]:
                    raise NativeOracleError("Runtime SpecialInfo differs from native parsed response")
                for index, down in ((0, True), (1, False)):
                    expected = [row for row in record["snapshot"]["special_info"]["extra_cards"] if row["down"] == down]
                    player = self.oracle.read64(arguments[0] + index * 8)
                    actual = self._pointer_deque(player + 0x68)
                    if len(expected) != len(actual):
                        raise NativeOracleError("Runtime response ExtraCard count differs from parsed source")
                    for wanted, pointer in zip(expected, actual):
                        state = self.card_snapshot(pointer)
                        if state["state"] != 2 or any(state[key] != value for key, value in wanted.items() if key != "down"):
                            raise NativeOracleError("Runtime response ExtraCard six fields/state differ from parsed source")
            up = self.oracle.read64(arguments[0] + 8)
            native_hp = _signed32(super()._call(0xA0B8AC, up) & 0xFFFFFFFF)
            native_strategy = self.strategy_snapshot(up)
            wanted = record["snapshot"]["enemy"]
            if native_hp != wanted["fields"]["0x24"]:
                raise NativeOracleError("Runtime response wall HP differs from parsed BattlePlayerInfo")
            if wanted["strategy"]["id"] > 0:
                if native_strategy is None or any(native_strategy[key] != value for key, value in
                    (("id", wanted["strategy"]["id"]), ("level", wanted["strategy"]["level"]),
                     ("round_gate", wanted["fields"]["0x28"]))):
                    raise NativeOracleError("Runtime response strategy differs from parsed BattlePlayerInfo")
            elif native_strategy is not None:
                raise NativeOracleError("Disabled response strategy unexpectedly exists")
            self.response_start_readback = {"passed": True, "response_id": self.active_response["id"],
                "runtime_enemy_wall_hp": native_hp,
                "runtime_enemy_strategy": native_strategy,
                "runtime_special_info": self._special_snapshot(arguments[0] + 0x128),
                "native_consumer_va": "0x9d6f98", "primary_card_vector_readback": deepcopy(self.response_primary_vector_readback)}
            self.response_start_readback["native_player_constructor_calls"] = deepcopy(self.response_player_ctor_calls)
        return super()._call(target, *arguments, **options)

    def receipt(self):
        result = super().receipt()
        result["executor_sources"]["native_response_sha256"] = SOURCE_SHA256
        result["response_parser"] = {"decoded": [deepcopy(record["snapshot"]) for record in self.responses.values()],
            "synthetic_fixture_writers": deepcopy(self.response_fixture_receipts),
            "native_vtable_readbacks": deepcopy(self.response_vtable_readbacks),
            "native_player_constructor_calls": deepcopy(self.response_player_ctor_calls),
            "active_response": deepcopy(self.active_response), "before_native_start": deepcopy(self.response_start_readback),
            "transport_scope": "complete decompressed message body including command; no socket or account operations",
            "limits": ["No server authentication, capture, configuration-to-server generator or score mapping",
                       "Native constructor defaults in fixtures are synthetic inputs, not missing server values",
                       "Parsed Card attack/hp must be finite float32; seven supported routes recompute base stats even for finite extreme values"]}
        return result
