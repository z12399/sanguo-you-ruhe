"""Source-bound RogInfo state, through the client's original wire methods.

This adapter models received client state, not the server's run progression.
It never infers the next floor, restores cards, spends currency or contacts the
game. Full response replacement uses the original RogInfo assignment operator.
V2 retains source-proven empty0 slots and compares only positive CardIDs with
its original compact current-deck getter; all source wire fields stay intact.
"""

from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import struct

from .native_battle import _guard_mutation
from .native_oracle import NativeOracleError
from .native_player import NativePlayerBattle
from .native_response import NativeResponseBattle


SOURCE_SHA256 = sha256(Path(__file__).read_bytes()).hexdigest()
INFO_SIZE = 0x248
INFO_FIELDS = (0, 4, 8, 12, 0x20, 0x24, 0x28, 0x2C, 0x30, 0x44)
DATE_OFFSETS = (0x10, 0x34)
STATE_MESSAGES = {
    "rog_get": (0xA76994, 0xA769E0, 0xA76A38, 0x18),
    "rog_reset": (0xA76F4C, 0xA76F98, 0xA76FF0, 0x18),
    "rog_refresh": (0xA7707C, 0xA77128, 0xA7718C, 0x1E8),
    "rog_restart": (0xA77228, 0xA772F4, 0xA77364, 0x1E8),
    "rog_event_pay": (0xA77410, 0xA774DC, 0xA7754C, 0x1E8),
    "rog_end": (0xA76D64, 0xA76E30, 0xA76EA0, 0x1E8),
}


def _integer(value, bits, *, signed=True):
    minimum, maximum = (-(1 << (bits-1)), 1 << (bits-1)) if signed else (0, 1 << bits)
    if type(value) is not int or not minimum <= value < maximum:
        raise NativeOracleError("Rog typed input outside explicit integer width")
    return value


def validate_rog_fixture(payload):
    """All state fields are explicit. Empty vectors/decks are values, not defaults."""
    keys = {"fields", "dates", "cards", "vector_60", "vector_78", "decks", "current_deck_index"}
    if not isinstance(payload, dict) or set(payload) != keys:
        raise NativeOracleError("Rog fixture requires all state fields; no unknown/default keys")
    if not isinstance(payload["fields"], dict) or set(payload["fields"]) != {hex(v) for v in INFO_FIELDS}:
        raise NativeOracleError("Rog fixture requires exactly ten signed32 source fields")
    for value in payload["fields"].values():
        _integer(value, 32)
    if not isinstance(payload["dates"], dict) or set(payload["dates"]) != {hex(v) for v in DATE_OFFSETS}:
        raise NativeOracleError("Both original Rog DateTime values are required")
    for date in payload["dates"].values():
        if not isinstance(date, list) or len(date) != 8:
            raise NativeOracleError("DateTime needs all eight signed16 native fields")
        for value in date:
            _integer(value, 16)
    if not isinstance(payload["cards"], list) or len(payload["cards"]) > 500:
        raise NativeOracleError("Rog Card pool is explicitly bounded to500")
    for name in ("vector_60", "vector_78"):
        if not isinstance(payload[name], list) or len(payload[name]) > 1000:
            raise NativeOracleError("Rog int vector is explicitly bounded to1000")
        for value in payload[name]:
            _integer(value, 32)
    if not isinstance(payload["decks"], list) or len(payload["decks"]) != 6:
        raise NativeOracleError("RogInfo contains exactly six original Deck objects")
    for deck in payload["decks"]:
        if not isinstance(deck, dict) or set(deck) != {"name", "field_18", "card_ids", "strategy_id", "strategy_start_turn"}:
            raise NativeOracleError("All original Deck wire fields are required")
        if not isinstance(deck["name"], str) or len(deck["name"].encode("utf-8")) > 1000:
            raise NativeOracleError("Deck name must be bounded UTF-8")
        _integer(deck["field_18"], 32)
        _integer(deck["strategy_id"], 64)
        if not 0 <= deck["strategy_id"] < 1 << 31:
            raise NativeOracleError("Rog strategy raw signed64 must be source-proven0 or positive signed32")
        _integer(deck["strategy_start_turn"], 32)
        if not isinstance(deck["card_ids"], list) or len(deck["card_ids"]) > 100:
            raise NativeOracleError("Deck ID vector is explicitly bounded to100")
        for identifier in deck["card_ids"]:
            _integer(identifier, 32)  # actual consumer reads lowW0 as CardID
            if identifier < 0:
                raise NativeOracleError("Operational Rog slot must be source-proven empty0 or positive CardID")
    index = _integer(payload["current_deck_index"], 32)
    if not 0 <= index < 6:
        raise NativeOracleError("Current Rog Deck index must select one of six objects")
    return deepcopy(payload)


class NativeRogStateV2(NativePlayerBattle, NativeResponseBattle):
    """Full Card JSON support plus original Rog state wire/parser/getters."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.rog_states = {}
        self.rog_fixture_writers = []
        self.rog_current = None
        self.rog_replacements = []

    def _rog_message(self, kind):
        if not isinstance(kind, str) or kind not in STATE_MESSAGES:
            raise NativeOracleError("Unsupported Rog state response kind")
        ctor, create, parse, offset = STATE_MESSAGES[kind]
        # Bounded wrapper storage, not a claim that sizeof every response=0x2000.
        message = self.oracle.allocate(0x2000)
        self._call(ctor, message)
        vtable = self.oracle.read64(message)
        methods = [self.oracle.read64(vtable + i*8)-self.oracle.BASE for i in range(6)]
        if create not in methods or parse not in methods:
            raise NativeOracleError("Rog response vtable differs from declared original methods")
        return message, {"create": create, "parse": parse, "offset": offset,
                         "vtable_methods": [hex(v) for v in methods]}

    def _vector(self, pointer, stride, limit):
        begin, end, capacity = [self.oracle.read64(pointer + n) for n in (0, 8, 16)]
        if not begin and not end and not capacity:
            return []
        if not begin or end < begin or capacity < end or (end-begin) % stride or (capacity-begin) % stride:
            raise NativeOracleError("Invalid Rog native vector layout")
        if (end-begin)//stride > limit:
            raise NativeOracleError("Rog native vector exceeds explicit read budget")
        return list(range(begin, end, stride))

    def _write_int_vector(self, target, values, bits):
        size = bits//8
        data = self.oracle.allocate(max(1, len(values)*size))
        for index, value in enumerate(values):
            self.oracle.uc.mem_write(data+index*size, value.to_bytes(size, "little", signed=True))
        for offset, value in ((0, data), (8, data+len(values)*size), (16, data+len(values)*size)):
            self.oracle.write64(target+offset, value)

    def _raw_state(self, pointer):
        oracle = self.oracle
        fields = {hex(n): oracle.read32(pointer+n, signed=True) for n in INFO_FIELDS}
        dates = {hex(n): list(struct.unpack("<8h", bytes(oracle.uc.mem_read(pointer+n, 16)))) for n in DATE_OFFSETS}
        cards = [self._raw_card_snapshot(p) for p in self._vector(pointer+0x48, 64, 500)]
        decks = []
        for index in range(6):
            p = pointer+0x90+index*0x48
            name = oracle.read_cpp_string(p)
            if len(name) > 1000:
                raise NativeOracleError("Rog Deck name exceeds source budget")
            decks.append({"name": name.decode("utf-8"), "field_18": oracle.read32(p+0x18, signed=True),
                "strategy_id": int.from_bytes(oracle.uc.mem_read(p+0x20, 8), "little", signed=True),
                "strategy_start_turn": oracle.read32(p+0x28, signed=True),
                "card_ids": [int.from_bytes(oracle.uc.mem_read(v,8), "little", signed=True)
                             for v in self._vector(p+0x30,8,100)]})
        index = oracle.read32(pointer+0x240, signed=True)
        if not 0 <= index < 6:
            raise NativeOracleError("Parsed current Rog Deck index is outside the actual six objects")
        result = {"fields": fields, "dates": dates, "cards": cards, "decks": decks,
                  "current_deck_index": index}
        for offset in (0x60,0x78):
            result["vector_"+format(offset,"x")] = [oracle.read32(v,signed=True) for v in self._vector(pointer+offset,4,1000)]
        return result

    @_guard_mutation
    def create_rog_fixture(self, kind, payload, *, header_field_c, result_code, input_source):
        if not isinstance(input_source, dict) or input_source.get("kind") != "synthetic_offline_fixture":
            raise NativeOracleError("Rog writer accepts only explicit offline artificial fixtures")
        payload = validate_rog_fixture(payload)
        if any(card not in self.cards for card in payload["cards"]):
            raise NativeOracleError("Rog pool inputs must be existing owned native Card objects")
        header_field_c, result_code = _integer(header_field_c,32), _integer(result_code,32)
        message, spec = self._rog_message(kind)
        self.oracle.write32(message+12,header_field_c)
        self.oracle.write32(message+16,result_code)
        state = message+spec["offset"]
        for key,value in payload["fields"].items():
            self.oracle.write32(state+int(key,16),value)
        for key,values in payload["dates"].items():
            self.oracle.uc.mem_write(state+int(key,16),struct.pack("<8h",*values))
        vector = self._card_vector(payload["cards"])
        self.oracle.uc.mem_write(state+0x48,bytes(self.oracle.uc.mem_read(vector,24)))
        for offset in (0x60,0x78):
            self._write_int_vector(state+offset,payload["vector_"+format(offset,"x")],32)
        for index, deck in enumerate(payload["decks"]):
            target=state+0x90+index*0x48
            name=self.oracle.cpp_string(deck["name"])
            self.oracle.uc.mem_write(target,bytes(self.oracle.uc.mem_read(name,24)))
            self.oracle.write32(target+0x18,deck["field_18"])
            self.oracle.uc.mem_write(target+0x20,struct.pack("<q",deck["strategy_id"]))
            self.oracle.write32(target+0x28,deck["strategy_start_turn"])
            self._write_int_vector(target+0x30,deck["card_ids"],64)
        self.oracle.write32(state+0x240,payload["current_deck_index"])
        before=self._raw_state(state)
        body=self._serialize_message(message,spec)
        self.rog_fixture_writers.append({"kind":kind,"source":deepcopy(input_source),
            "body_sha256":sha256(body).hexdigest(),"body_bytes":len(body),"native_state":before,
            "opaque_header_c":header_field_c,"result_code":result_code,
            "other_response_fields":"Native RoleBase/Rewards constructor defaults are artificial fixture inputs, not server facts",
            "wrapper_allocation_bytes":0x2000,"claimed_exact_response_size":False})
        return body

    @_guard_mutation
    def parse_rog_body(self, kind, body, *, input_source):
        if not isinstance(body,bytes) or not 4<=len(body)<=0x40000:
            raise NativeOracleError("Rog input requires bounded complete uncompressed response body")
        if not isinstance(input_source,dict) or not input_source:
            raise NativeOracleError("Rog response needs explicit source attribution")
        message,spec=self._rog_message(kind)
        command=self.oracle.read32(message+8)
        packet=self.oracle.allocate(0x30)
        self._call(0xA48D18,packet,self.oracle.bytes(body),len(body),1)
        if self._call(0xA48FD4,packet,packet+8,4,1)!=1 or self.oracle.read32(packet+8)!=command:
            raise NativeOracleError("Rog body command does not match original message constructor")
        if self._call(spec["parse"],message,packet,instruction_limit=100_000_000)!=1:
            raise NativeOracleError("Original Rog response parser rejected input")
        consumed=self.oracle.read32(packet+0x10)
        if consumed!=len(body):
            raise NativeOracleError("Original Rog parser did not consume complete body")
        if self._serialize_message(message,spec)!=body:
            raise NativeOracleError("Original Rog parse/create roundtrip differs from source bytes")
        if self.oracle.read32(message+16,signed=True)!=0:
            raise NativeOracleError("Rog response result code is not successful")
        pointer=message+spec["offset"]
        raw=self._raw_state(pointer)
        key="rog-state:"+str(len(self.rog_states)+1)+":"+sha256(body).hexdigest()[:12]
        result={"id":key,"kind":kind,"command":command,"input_source":deepcopy(input_source),
            "body_bytes":len(body),"body_sha256":sha256(body).hexdigest(),"native_consumed":consumed,
            "complete_roundtrip_equal":True,"state":raw,"vtable_methods":spec["vtable_methods"],
            "source_status":"explicit_body_not_authenticated_server_response"}
        self.rog_states[key]={"pointer":pointer,"message":message,"snapshot":result}
        return deepcopy(result)

    @_guard_mutation
    def accept_state(self, state_id):
        if state_id not in self.rog_states:
            raise NativeOracleError("Rog replacement requires an existing native-parsed state token")
        source=self.rog_states[state_id]
        if self.rog_current is None:
            self.rog_current=self.oracle.allocate(INFO_SIZE)
            self._call(0xA95BB0,self.rog_current)
        before=self._raw_state(self.rog_current)
        self._call(0x6FC518,self.rog_current,source["pointer"])
        after=self._raw_state(self.rog_current)
        if after!=source["snapshot"]["state"]:
            raise NativeOracleError("Original RogInfo assignment did not preserve complete parsed state")
        receipt={"state_id":state_id,"before":before,"after":after,
                 "native_assignment_va":"0x6fc518","host_predicted_server_transition":False}
        self.rog_replacements.append(receipt)
        return deepcopy(receipt)

    @_guard_mutation
    def resolve_current_deck(self, state_id):
        if state_id not in self.rog_states:
            raise NativeOracleError("Unknown native Rog state token")
        pointer=self.rog_states[state_id]["pointer"]
        before=self._raw_state(pointer)
        vector=self.oracle.allocate(24)
        self.oracle.uc.reg_write(self.oracle.regs.UC_ARM64_REG_X8,vector)
        self._call(0xA96470,pointer)
        cards=[self._raw_card_snapshot(p) for p in self._vector(vector,64,100)]
        requested=before["decks"][before["current_deck_index"]]
        ids=[r["0x8"] for r in cards]
        raw_slots=requested["card_ids"]
        if any(type(v) is not int or not 0<=v<1<<31 for v in raw_slots):
            raise NativeOracleError("Unproven negative/large raw Rog slot cannot be silently truncated or skipped")
        active_ids=[identifier for identifier in raw_slots if identifier>0]
        if ids!=active_ids:
            raise NativeOracleError("Original Rog current-deck getter omitted/mismatched requested positive CardIDs")
        expected=[next(r for r in before["cards"] if r["0x8"]==identifier) for identifier in ids]
        if cards!=expected:
            raise NativeOracleError("Original Rog current-deck getter changed full64-byte pool Card fields")
        strategy=self.oracle.allocate(24)
        self.oracle.uc.reg_write(self.oracle.regs.UC_ARM64_REG_X8,strategy)
        self._call(0xA965C4,pointer)
        strategy_result={"uid":self.oracle.read64(strategy),"id":self.oracle.read32(strategy+8,signed=True),
            "level":self.oracle.read32(strategy+12,signed=True),"field_10":self.oracle.read32(strategy+16,signed=True),
            "field_14":struct.unpack("<H",self.oracle.uc.mem_read(strategy+20,2))[0]}
        raw_strategy=requested["strategy_id"]
        if type(raw_strategy) is not int or not 0<=raw_strategy<1<<31:
            raise NativeOracleError("Unproven negative/large raw Rog strategy cannot be silently truncated")
        if strategy_result["id"]!=raw_strategy:
            raise NativeOracleError("Original Rog strategy getter did not resolve source ID")
        if raw_strategy==0 and any(strategy_result.values()):
            raise NativeOracleError("Original no-strategy0 getter unexpectedly supplied nonzero fields")
        turn=self._call(0xA965E4,pointer)&0xFFFFFFFF
        turn=turn if turn<1<<31 else turn-(1<<32)
        if turn!=requested["strategy_start_turn"] or before!=self._raw_state(pointer):
            raise NativeOracleError("Rog getters changed source or mismatch strategy start-turn")
        return {"state_id":state_id,"cards":cards,"strategy":strategy_result,"strategy_start_turn":turn,
            "raw_slot_ids":deepcopy(raw_slots),"active_card_ids":deepcopy(active_ids),
            "empty_slot_indices":[i for i,identifier in enumerate(raw_slots) if identifier==0],
            "raw_strategy_id":raw_strategy,"strategy_enabled":raw_strategy>0,
            "full64_pool_cards_equal":True,
            "source_unchanged":True,"selection_identity":"native CardID lookup in received RogInfo pool, not owned account UID",
            "stats_route":"Rog onWebRogStart uses ordinary initPlayers; Card floats are not a cross-layer BattleCard checkpoint",
            "max_cost":None,"wall_hp":None,"player_level":None,
            "blocked_dependencies":["Derived player level/cost/wall need original CommonConfig+RoleExp loaders; not fabricated here"],
            "server_progression_inferred":False}

    def advance_without_response(self, *args, **kwargs):
        raise NativeOracleError("Next floor/lives/payment/reset result require a complete attributed response; no server transition model")

    def receipt(self):
        result=super().receipt()
        result["executor_sources"]["native_rog_state_sha256"]=SOURCE_SHA256
        result["rog_mode_state"]={"parsed":[deepcopy(v["snapshot"]) for v in self.rog_states.values()],
            "fixture_writers":deepcopy(self.rog_fixture_writers),"replacements":deepcopy(self.rog_replacements),
            "scope":"received state and original getters only, not complete Rog/server progression",
            "account_or_network_operations":False,"cost_wall_level_defaults_used":False}
        return result
