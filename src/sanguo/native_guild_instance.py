"""Strict request/config/response composition; original native code stays frozen."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import json
import struct
from uuid import uuid4
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "outputs/native-oracle-deps")]
from sanguo.native_response import NativeResponseBattle
from sanguo.native_battle import _guard_mutation
from sanguo.native_oracle import NativeOracleError

SOURCE_SHA256 = sha256(Path(__file__).read_bytes()).hexdigest()
REQUEST_CTOR, REQUEST_CREATE, REQUEST_PARSE = 0xA71A60, 0xA71A7C, 0xA71B28
CONFIG_CTOR, CONFIG_LOAD, CONFIG_GET = 0xA22D14, 0xA22E1C, 0xA23138


def integer(value, low, high, name):
    if type(value) is not int or not low <= value <= high:
        raise NativeOracleError(name + " outside explicit integer domain")
    return value


def source(value, *, allowed):
    if (not isinstance(value, dict) or set(value) != {"kind", "source_ref"}
            or value["kind"] not in allowed
            or not isinstance(value["source_ref"], str)
            or not 1 <= len(value["source_ref"].encode("utf-8")) <= 1024):
        raise NativeOracleError("Explicit bounded kind/source_ref is required")
    return deepcopy(value)


def ascii_strcasecmp(left, right):
    """C NUL-terminated comparison in the explicitly supported ASCII locale."""
    if not isinstance(left, bytes) or not isinstance(right, bytes):
        raise NativeOracleError("strcasecmp requires byte strings")
    left, right = left.split(b"\0", 1)[0], right.split(b"\0", 1)[0]
    if any(value > 127 for value in left + right):
        raise NativeOracleError("Non-ASCII strcasecmp input is unsupported")
    for index in range(max(len(left), len(right)) + 1):
        a = left[index] if index < len(left) else 0
        b = right[index] if index < len(right) else 0
        a = a + 32 if 65 <= a <= 90 else a
        b = b + 32 if 65 <= b <= 90 else b
        if a != b:
            return a - b
        if a == 0:
            return 0
    raise NativeOracleError("Unreachable ASCII C-string comparison")


class GuildInstanceContextBattle(NativeResponseBattle):
    """Only the six selected GuildInstance receiver contexts, not a server model."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.guild_config = None
        self.guild_definitions = {}
        self.guild_config_readbacks = []
        self.guild_requests = {}
        self.guild_request_issuer = uuid4().hex
        self.guild_request_fixture_records = []
        self.guild_context = None
        self.guild_context_readbacks = []
        self.guild_context_in_progress = False
        self.guild_config_loading = False
        self.guild_strcasecmp_calls = []

        def bounded_strcasecmp(oracle, arguments):
            return_va = oracle.uc.reg_read(oracle.regs.UC_ARM64_REG_LR) - oracle.BASE
            allowed_returns = range(0xA8A9F8, 0xA8AC81, 0x18)
            if not self.guild_config_loading or return_va not in allowed_returns:
                raise NativeOracleError("strcasecmp outside declared GeneralRewardInfo XML-load callsites")
            left = oracle.string(arguments[0], maximum=256)
            right = oracle.string(arguments[1], maximum=256)
            result = ascii_strcasecmp(left, right)
            if len(self.guild_strcasecmp_calls) >= 10000:
                raise NativeOracleError("Bounded strcasecmp observation budget")
            self.guild_strcasecmp_calls.append({"return_va": hex(return_va),
                "left_XML_tag": left.decode("ascii"), "right_type_literal": right.decode("ascii"),
                "result_sign": (result > 0) - (result < 0)})
            return result

        if "strcasecmp" in self.oracle.stub_handlers:
            raise NativeOracleError("strcasecmp boundary already installed")
        self.oracle.stub_handlers["strcasecmp"] = bounded_strcasecmp
        self.boundaries.append({"kind": "libc_dependency", "symbol": "strcasecmp",
            "semantics": "ASCII-only C string case-insensitive signed comparison; NUL termination; non-ASCII rejected",
            "allowed_consumer": "GeneralRewardInfo.load0xa8a9cc, 28 statically proven callsites only while native GuildInstance XML loader is active",
            "not_game_effect_or_generic_zero_stub": True})

    def _guild_request_key(self, body):
        return f"guild-request:{self.guild_request_issuer}:{len(self.guild_requests) + 1}:{sha256(body).hexdigest()}"

    def _new_guild_request(self):
        request = self.oracle.allocate(0x30)
        self._call(REQUEST_CTOR, request)
        expected = self.oracle.symbols.get("_ZTV25MessageGuildInstanceStart")
        if expected is None or self.oracle.read64(request) != expected + 16:
            raise NativeOracleError("Original GuildInstance request vtable differs")
        return request

    @_guard_mutation
    def load_guild_instance_context(self):
        if self.guild_config is not None or self.logic is not None:
            raise NativeOracleError("Guild context is duplicate or battle already exists")
        raw = self.provider.read("GuildInstanceLevelInfo.xml", reason="guild_context_definition_binding")
        root = ET.fromstring(raw)
        nodes = list(root.findall("LevelInfo"))
        if root.tag != "GuildInstanceLevelInfo" or len(nodes) != 6:
            raise NativeOracleError("Selected GuildInstance definition scope must contain six LevelInfo")
        definitions = {}
        for index, node in enumerate(nodes, 1):
            required = {"id", "limitTurn", "baseHP", "bossPos"}
            if not required <= node.attrib.keys():
                raise NativeOracleError("Selected mode row lacks consumed context fields")
            fields = {key: integer(int(node.attrib[key]), -(1 << 31), (1 << 31) - 1, key)
                      for key in required}
            identifier = integer(fields["id"], 1, (1 << 31) - 1, "selected config ID")
            if identifier in definitions or not 1 <= fields["limitTurn"] <= ((1 << 31) - 1) // 2:
                raise NativeOracleError("Duplicate selected ID or unsupported limitTurn")
            definitions[identifier] = {"fields": fields, "raw_attributes": dict(node.attrib),
                "source": {"manifest_sha256": self.provider.manifest_sha256,
                           "member": "assets/config/GuildInstanceLevelInfo.xml",
                           "member_bytes": len(raw), "member_sha256": sha256(raw).hexdigest(),
                           "node_path": f"/GuildInstanceLevelInfo[1]/LevelInfo[{index}]"}}
        # Object size72 is the original STT_OBJECT singleton extent. This is a
        # separately constructed isolated instance; no live singleton is touched.
        pointer = self.oracle.allocate(72)
        self._call(CONFIG_CTOR, pointer)
        self.guild_config_loading = True
        try:
            self._call(CONFIG_LOAD, pointer, self.oracle.cpp_string("config/GuildInstanceLevelInfo.xml"),
                       instruction_limit=100_000_000)
        finally:
            self.guild_config_loading = False
        if self.oracle.read64(pointer + 0x40) != len(definitions):
            raise NativeOracleError("Native GuildInstance map count differs from source")
        self.guild_config = pointer
        self.guild_definitions = definitions
        readbacks = [self.guild_config_row(identifier) for identifier in sorted(definitions)]
        self.guild_config_readbacks = deepcopy(readbacks)
        return deepcopy(readbacks)

    def guild_config_row(self, identifier):
        integer(identifier, 1, (1 << 31) - 1, "selected config ID")
        if self.guild_config is None or identifier not in self.guild_definitions:
            raise NativeOracleError("ID is not a loaded selected GuildInstance context")
        pointer = self._call(CONFIG_GET, self.guild_config, identifier)
        if not pointer:
            raise NativeOracleError("Original GuildInstance getter returned null")
        actual = {key: self.oracle.read32(pointer + offset, signed=True) for key, offset in
                  (("id", 0x30), ("limitTurn", 0x38), ("baseHP", 0x3C), ("bossPos", 0x40))}
        expected = self.guild_definitions[identifier]
        if actual != expected["fields"]:
            raise NativeOracleError("Native GuildInstance row differs from exact XML definition")
        return {"selected_config_ID": identifier, "native_fields": actual,
                "native_max_turns": actual["limitTurn"] * 2, "source": deepcopy(expected["source"]),
                "XML_baseHP_not_response_HP": True, "XML_bossPos_not_response_position": True}

    @_guard_mutation
    def create_guild_request_fixture(self, *, selected_config_ID, opaque_20, opaque_24, input_source):
        attribution = source(input_source, allowed={"synthetic_offline_fixture"})
        self.guild_config_row(selected_config_ID)
        integer(opaque_20, 0, 65535, "request opaque+20")
        integer(opaque_24, -(1 << 31), (1 << 31) - 1, "request opaque+24")
        # 0x30 is the bounded caller stack/object extent. Not claimed sizeof.
        request = self._new_guild_request()
        self.oracle.uc.mem_write(request + 0x20, struct.pack("<H", opaque_20))
        self.oracle.write32(request + 0x24, opaque_24)
        self.oracle.write32(request + 0x28, selected_config_ID)
        body = self._serialize_message(request, {"create": REQUEST_CREATE})
        self.guild_request_fixture_records.append({"body_bytes": len(body), "body_sha256": sha256(body).hexdigest(),
            "selected_config_ID": selected_config_ID, "opaque_20": opaque_20, "opaque_24": opaque_24,
            "input_source": attribution, "header_scope": "original native constructor/allocation defaults in a synthetic fixture; not real user/header facts"})
        return body

    @_guard_mutation
    def parse_guild_request(self, body, *, mode_selector, input_source):
        attribution = source(input_source, allowed={"synthetic_offline_fixture", "explicit_external_body"})
        if type(mode_selector) is not int or mode_selector != 10:
            raise NativeOracleError("Only original GuildInstance battleStart mode10 is bound")
        if not isinstance(body, bytes) or not 4 <= len(body) <= 4096:
            raise NativeOracleError("Bounded complete request body is required")
        if self.guild_config is None:
            raise NativeOracleError("Load and verify GuildInstance configuration before parsing context")
        request = self._new_guild_request()
        expected_command = self.oracle.read32(request + 8)
        packet = self.oracle.allocate(0x30)
        self._call(0xA48D18, packet, self.oracle.bytes(body), len(body), 1)
        if (self._call(0xA48FD4, packet, packet + 8, 4, 1) != 1
                or self.oracle.read32(packet + 8) != expected_command):
            raise NativeOracleError("Request command differs from native GuildInstance command")
        if self._call(REQUEST_PARSE, request, packet) != 1:
            raise NativeOracleError("Original GuildInstance request parser rejected body")
        consumed = self.oracle.read32(packet + 0x10)
        if consumed != len(body) or self._serialize_message(request, {"create": REQUEST_CREATE}) != body:
            raise NativeOracleError("Original request did not consume/roundtrip exact complete body")
        selected = self.oracle.read32(request + 0x28, signed=True)
        row = self.guild_config_row(selected)
        key = self._guild_request_key(body)
        snapshot = {"id": key, "mode_selector": mode_selector, "command": expected_command,
            "body_bytes": len(body), "body_sha256": sha256(body).hexdigest(), "native_bytes_consumed": consumed,
            "complete_native_roundtrip_equal": True, "selected_config_ID": selected,
            "original_request_vtable_verified": True,
            "opaque_20": struct.unpack("<H", bytes(self.oracle.uc.mem_read(request + 0x20, 2)))[0],
            "opaque_24": self.oracle.read32(request + 0x24, signed=True),
            "configuration": row, "input_source": attribution,
            "native_source": "battleStart7bab38 Client+15d8 -> request+28; response consumer7c8a34 reads same Client field",
            "source_status": "explicit_body_and_mode_not_authenticated_request_or_same_event_verification"}
        self.guild_requests[key] = {"snapshot": snapshot, "request": request}
        return deepcopy(snapshot)

    @_guard_mutation
    def initialize_guild_instance(self, request_id, response_id, *, response_time_selected_config_ID,
                                  player_cards, player_wall_hp, player_strategy, input_source):
        attribution = source(input_source, allowed={"synthetic_offline_fixture", "explicit_external_pair"})
        if (not isinstance(request_id, str) or not isinstance(response_id, str)
                or request_id not in self.guild_requests or response_id not in self.responses
                or self.guild_context is not None or self.logic is not None):
            raise NativeOracleError("Owned request/response tokens and a fresh battle are required")
        record = self.responses[response_id]
        if record["snapshot"]["kind"] != "guild_instance_start":
            raise NativeOracleError("Only guild_instance_start response can bind this context")
        request = self.guild_requests[request_id]["snapshot"]
        expected_source = ("synthetic_offline_fixture" if attribution["kind"] == "synthetic_offline_fixture"
                           else "explicit_external_body")
        if (request["input_source"]["kind"] != expected_source
                or record["snapshot"]["input_source"].get("kind") != expected_source):
            raise NativeOracleError("Pair source domain differs from parsed request/response inputs")
        request_row = self.guild_config_row(request["selected_config_ID"])
        if request_row != request["configuration"]:
            raise NativeOracleError("GuildInstance configuration changed after request parse")
        # The callback reads Client+15d8 again; asynchronous equality with the
        # request-time value is not implied by sharing the same field.
        row = self.guild_config_row(response_time_selected_config_ID)
        self.guild_context = {"request": deepcopy(request), "response_id": response_id,
            "response_body_sha256": record["snapshot"]["body_sha256"], "configuration": row,
            "response_time_selected_config_ID": response_time_selected_config_ID,
            "request_and_response_selector_equal": request["selected_config_ID"] == response_time_selected_config_ID,
            "input_source": attribution, "association_status": "caller_explicit_not_server_authenticated",
            "response_fields": deepcopy(record["snapshot"]["response_fields"]),
            "server_generation_reconstructed": False}
        self.guild_context_in_progress = True
        try:
            return super().initialize_from_response(response_id, player_cards=player_cards,
                player_wall_hp=player_wall_hp, player_strategy=player_strategy,
                max_turns=row["native_max_turns"], input_source=attribution)
        finally:
            self.guild_context_in_progress = False

    @_guard_mutation
    def initialize_from_response(self, *args, **kwargs):
        raise NativeOracleError("Use initialize_guild_instance with the owned selected request context")

    @_guard_mutation
    def initialize_battle(self, *args, **kwargs):
        raise NativeOracleError("Direct initialization cannot claim the GuildInstance context producer")

    def _call(self, target, *arguments, **options):
        checking = getattr(self, "guild_context_in_progress", False)
        if checking and target == 0x9D91D8:
            if len(arguments) != 2 or arguments[1] != self.guild_context["configuration"]["native_max_turns"]:
                raise NativeOracleError("Native maxTurn setter input differs from selected config")
            result = super()._call(target, *arguments, **options)
            actual = self.oracle.read32(arguments[0] + 0x38, signed=True)
            if actual != arguments[1]:
                raise NativeOracleError("Original maxTurn setter readback differs")
            self.guild_context_readbacks.append({"stage": "after_original_setMaxTurn", "native_max_turns": actual,
                                                "passed": True})
            return result
        if checking and target == 0x9D71D8:
            wanted = self.guild_context["configuration"]["native_max_turns"]
            actual = self.oracle.read32(arguments[0] + 0x38, signed=True)
            if actual != wanted or len(self.guild_context_readbacks) != 1:
                raise NativeOracleError("GuildInstance context maxTurn was not verified before original start")
            self.guild_context_readbacks.append({"stage": "before_original_start", "native_max_turns": actual,
                                                "passed": True})
        return super()._call(target, *arguments, **options)

    def receipt(self):
        result = super().receipt()
        result["executor_sources"]["guild_instance_context_sha256"] = SOURCE_SHA256
        result["guild_instance_context"] = {"bounded_strcasecmp_XML_calls": deepcopy(self.guild_strcasecmp_calls),
            "config_readbacks": deepcopy(self.guild_config_readbacks),
            "requests": [deepcopy(v["snapshot"]) for v in self.guild_requests.values()],
            "synthetic_request_writers": deepcopy(self.guild_request_fixture_records),
            "active_context": deepcopy(self.guild_context), "readbacks": deepcopy(self.guild_context_readbacks),
            "boundaries": ["Original GuildInstanceConfig load/getter executed on separate72-byte object",
                "Mode10, same-event request/response association and callback-time selectedID remain explicit caller input; requestID does not fill callbackID",
                "Native original request writer/parser preserve the complete body; unknown request fields are not named",
                "Final BP/Card/RNG/tuple comes from native parsed response; XML baseHP/bossPos/Card candidates are not substituted",
                "No live/server generator, account, scoring, reward or all20-mode completion claim"]}
        return result
