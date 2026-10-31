"""Read-only, bounded decoding of the original client's initial Replay backup.

Only the supplied memory_reader performs IO. Names are never read. UID values
are replaced by capture-local ordinals before a public result is constructed.
Two equal reads prove an observed-stable window, not process-wide atomicity.
"""

from dataclasses import asdict, dataclass
from hashlib import sha256
import json
import math
from pathlib import Path
import struct


LIBRARY_SHA256 = "31ee9c660dfabc1e324d89e23dcdbf4e2c4cb44eb49e5c0cd6c2079c2c0a1e4a"
CLIENT_GLOBAL = 0x126D590
CLIENT_GUARD = 0x126F0B0
CLIENT_GOT = 0x125AA50
GUARD_GOT = 0x1254490
REPLAY_OFFSET = 0x1908
EVIDENCE = Path(__file__).resolve().parents[2] / "evidence/native-live-replay-source-0433-20261031.json"
EVIDENCE_SHA256 = "4bf0687693de81ce8a914d94e32308e7103e3bdc73180a789e47c37a1e942fef"
METADATA_EVIDENCE = EVIDENCE.with_name("native-live-replay-metadata-0433-20261031.json")
METADATA_EVIDENCE_SHA256 = "26a7b880ab112e97cebcd1217aac39a6ed0606fe5abf9c5c57467b75abfa7927"
DATETIME_EVIDENCE = EVIDENCE.with_name("native-replay-extra-fields-layout-0433-20261031.json")
DATETIME_EVIDENCE_SHA256 = "3e0ae7d26cdaefc0a5a5cc9b1ab601e741d131c9c46988eb016dd0ef42dd2cb8"
SOURCE_SHA256 = sha256(Path(__file__).read_bytes()).hexdigest()
SIDE_FIELDS = (0x18, 0x1C, 0x20, 0x24, 0x28, 0x2C, 0x60)
TIME_FIELDS = ("year", "month", "day", "hour", "minute", "second", "weekday", "year_day")


class ReplaySnapshotError(ValueError):
    """Fixed public error codes never contain callback messages or addresses."""

    def __init__(self, code, stage):
        super().__init__(code)
        self.code, self.stage = code, stage


class _Torn(ReplaySnapshotError):
    pass


@dataclass(frozen=True)
class ReplayBudgets:
    max_cards_per_side: int = 512
    max_total_cards: int = 1024
    max_tape_bytes: int = 262144
    max_extra_cards: int = 64
    max_victory_conditions: int = 256
    max_strategy_commands: int = 512
    max_read_calls: int = 10000
    max_read_bytes: int = 4194304
    max_retries: int = 2

    def __post_init__(self):
        if any(type(value) is not int or value < (0 if key == "max_retries" else 1)
               for key, value in asdict(self).items()):
            raise ValueError("Positive integer budgets required; max_retries may be zero")


class _Reader:
    def __init__(self, callback, budgets):
        self.callback, self.budgets = callback, budgets
        self.calls = self.byte_count = 0
        self.regions = {}
        self.forbidden = []
        self.stage = "library_validation"

    def read(self, address, size, *, observe=True):
        if (type(address) is not int or type(size) is not int or address < 4096
                or size < 0 or address + size >= 1 << 64):
            raise ReplaySnapshotError("invalid_read_range", self.stage)
        if not size:
            return b""
        if any(address < stop and address + size > start for start, stop in self.forbidden):
            raise ReplaySnapshotError("privacy_range_overlap", self.stage)
        if self.calls + 1 > self.budgets.max_read_calls or self.byte_count + size > self.budgets.max_read_bytes:
            raise ReplaySnapshotError("read_budget_exceeded", self.stage)
        self.calls += 1
        self.byte_count += size
        try:
            result = self.callback(address, size)
            if not isinstance(result, (bytes, bytearray, memoryview)):
                raise TypeError()
            raw = bytes(result)
        except Exception:
            raise ReplaySnapshotError("memory_read_failed", self.stage) from None
        if len(raw) != size:
            raise ReplaySnapshotError("short_memory_read", self.stage)
        if observe and self.regions.setdefault((address, size), raw) != raw:
            raise _Torn("memory_changed_during_capture", self.stage)
        return raw

    def verify(self):
        self.stage = "consistency_check"
        for (address, size), expected in tuple(self.regions.items()):
            if self.read(address, size, observe=False) != expected:
                raise _Torn("memory_changed_during_capture", self.stage)


def _pointer(value, stage, *, nullable=False):
    if value == 0 and nullable:
        return
    if value < 4096 or value % 8:
        raise ReplaySnapshotError("invalid_pointer", stage)


class LiveReplaySnapshot:
    """snapshot(includePrivate=False) returns no state unless both reads agree.

    Nonzero Card['uid'] aliases are shared across both sides. Strategy UIDs use
    a separate namespace; zero remains zero. Raw UID/address diagnostics require includePrivate
    to be exactly True and are explicitly marked private and not committable.
    """

    def __init__(self, memory_reader, library_base, *, budgets=None):
        if not callable(memory_reader):
            raise TypeError("memory_reader must be callable")
        if (type(library_base) is not int or library_base < 4096 or library_base % 4096
                or library_base + CLIENT_GUARD + 8 >= 1 << 64):
            raise ValueError("library_base must be a bounded nonzero page-aligned integer")
        self.budgets = budgets if budgets is not None else ReplayBudgets()
        if not isinstance(self.budgets, ReplayBudgets):
            raise TypeError("budgets must be ReplayBudgets")
        raw = EVIDENCE.read_bytes()
        if sha256(raw).hexdigest() != EVIDENCE_SHA256:
            raise ValueError("Replay source evidence fingerprint mismatch")
        self.evidence = json.loads(raw.decode("utf-8"))
        if self.evidence["source"]["library_sha256"] != LIBRARY_SHA256:
            raise ValueError("Replay library source binding mismatch")
        raw = METADATA_EVIDENCE.read_bytes()
        if sha256(raw).hexdigest() != METADATA_EVIDENCE_SHA256:
            raise ValueError("Replay metadata evidence fingerprint mismatch")
        self.metadata = json.loads(raw.decode("utf-8"))
        raw = DATETIME_EVIDENCE.read_bytes()
        if sha256(raw).hexdigest() != DATETIME_EVIDENCE_SHA256:
            raise ValueError("Replay eight-short DateTime evidence fingerprint mismatch")
        self.datetime_evidence = json.loads(raw.decode("utf-8"))
        if self.datetime_evidence["library_sha256"] != LIBRARY_SHA256:
            raise ValueError("Replay eight-short DateTime library binding mismatch")
        self.callback, self.base = memory_reader, library_base

    def _validate(self, reader):
        for entry in (self.evidence["verification_functions"] + self.metadata["verification_functions"]
                      + self.datetime_evidence["verification_functions"]):
            raw = reader.read(self.base + int(entry["va"], 16), entry["size_bytes"])
            if sha256(raw).hexdigest() != entry["sha256"]:
                raise ReplaySnapshotError("library_code_mismatch", reader.stage)

    def _vector(self, reader, pointer, stride, limit):
        begin, end, capacity = struct.unpack("<3Q", reader.read(pointer, 24))
        if not any((begin, end, capacity)):
            return 0, b""
        _pointer(begin, reader.stage)
        if not begin <= end <= capacity or (end - begin) % stride or (capacity - begin) % stride:
            raise ReplaySnapshotError("invalid_vector_header", reader.stage)
        count = (end - begin) // stride
        if count > limit:
            raise ReplaySnapshotError("vector_item_budget_exceeded", reader.stage)
        return begin, reader.read(begin, count * stride)

    def _list(self, reader, sentinel, payload_size, limit, convert):
        previous, current, count = struct.unpack("<3Q", reader.read(sentinel, 24))
        if count > limit:
            raise ReplaySnapshotError("list_item_budget_exceeded", reader.stage)
        if not count:
            if previous != sentinel or current != sentinel:
                raise ReplaySnapshotError("invalid_empty_list", reader.stage)
            return []
        values, seen, last = [], set(), sentinel
        for _ in range(count):
            _pointer(current, reader.stage)
            if current == sentinel or current in seen:
                raise ReplaySnapshotError("list_cycle_or_short_count", reader.stage)
            seen.add(current)
            raw = reader.read(current, 16 + payload_size)
            back, next_node = struct.unpack_from("<2Q", raw)
            if back != last:
                raise ReplaySnapshotError("list_backlink_mismatch", reader.stage)
            values.append(convert(raw[16:]))
            last, current = current, next_node
        if current != sentinel or previous != last:
            raise ReplaySnapshotError("list_count_mismatch", reader.stage)
        return values

    @staticmethod
    def _alias(raw, aliases):
        if not raw:
            return 0
        if raw not in aliases:
            aliases[raw] = len(aliases) + 1
        return aliases[raw]

    def _side(self, reader, pointer, aliases, private, label):
        # BP+0..17 is the player name std::string and is deliberately never read.
        fields = {hex(offset): struct.unpack("<i", reader.read(pointer + offset, 4))[0] for offset in SIDE_FIELDS}
        private["side_identifiers"][label] = {"playerid": fields["0x18"], "serverid": fields["0x2c"]}
        fields["0x18"] = self._alias(fields["0x18"], aliases["player"])
        fields["0x2c"] = self._alias(fields["0x2c"], aliases["server"])
        raw = reader.read(pointer + 0x30, 22)
        uid, strategy_id, level, exp, locked = struct.unpack("<QiiiH", raw)
        strategy = {"uid": self._alias(uid, aliases["strategy"]), "id": strategy_id, "level": level, "exp": exp, "locked": locked}
        start, raw = self._vector(reader, pointer + 0x48, 64, self.budgets.max_cards_per_side)
        cards = []
        for index in range(len(raw) // 64):
            value = raw[index * 64:(index + 1) * 64]
            uid = struct.unpack_from("<Q", value)[0]
            attack, hp = struct.unpack_from("<2f", value, 12)
            if not math.isfinite(attack) or not math.isfinite(hp):
                raise ReplaySnapshotError("nonfinite_card_float32", reader.stage)
            card = {"uid": self._alias(uid, aliases["card"]), "attack": attack, "hp": hp}
            card.update({key: struct.unpack_from("<i", value, offset)[0] for key, offset in
                         (("id", 8), ("level", 0x14), ("exp", 0x18), ("stars", 0x1C),
                          ("bless", 0x20), ("inscription", 0x24), ("rune", 0x28),
                          ("skin", 0x2C), ("evolve", 0x30), ("lucky", 0x34))})
            card["locked"] = struct.unpack_from("<H", value, 0x38)[0]
            cards.append({"slot": index, "instance_alias": f"{label}-{index:04d}", "card": card,
                          "uid_alias": f"card-uid-{card['uid']:04d}",
                          "unknown_u16_at_3a": struct.unpack_from("<H", value, 0x3A)[0],
                          "unserialized_tail_at_3c": "compared_only_not_exposed; no global padding/unused claim"})
        private["side_card_vectors"][label] = {"address": start, "count": len(cards)}
        return {"fields": fields, "field_policy": {"0x18": "anonymized_playerid", "0x2c": "anonymized_serverid",
                    "others": "exact native numeric source values"},
                "strategy": strategy, "strategy_round_gate": fields["0x28"],
                "strategy_uid_alias": f"strategy-uid-{strategy['uid']:04d}",
                "initial_wall_hp": fields["0x24"], "cards": cards,
                "name": "not_read_for_privacy"}

    def _capture(self, reader, private):
        reader.stage = "singleton_root"
        for offset, expected in ((CLIENT_GOT, CLIENT_GLOBAL), (GUARD_GOT, CLIENT_GUARD)):
            if struct.unpack("<Q", reader.read(self.base + offset, 8))[0] != self.base + expected:
                raise ReplaySnapshotError("singleton_relocation_mismatch", reader.stage)
        guard = reader.read(self.base + CLIENT_GUARD, 1)[0]
        if not guard & 1:
            return None, "client_singleton_not_initialized"
        replay = self.base + CLIENT_GLOBAL + REPLAY_OFFSET
        reader.forbidden = [(replay, replay + 0x18), (replay + 0x68, replay + 0x80)]
        private["replay_address"] = replay
        reader.stage = "initial_replay"
        aliases = {"card": {}, "strategy": {}, "player": {}, "server": {}}
        players = {side: self._side(reader, replay + offset, aliases, private, side)
                   for side, offset in (("down", 0), ("up", 0x68))}
        if sum(len(side["cards"]) for side in players.values()) > self.budgets.max_total_cards:
            raise ReplaySnapshotError("total_card_budget_exceeded", reader.stage)
        position = struct.unpack("<i", reader.read(replay + 0xD0, 4))[0]
        _, tape = self._vector(reader, replay + 0xD8, 1, self.budgets.max_tape_bytes)
        if not 0 <= position <= len(tape):
            raise ReplaySnapshotError("invalid_random_position", reader.stage)

        def boolean(value):
            if value[0] not in (0, 1):
                raise ReplaySnapshotError("invalid_native_bool", reader.stage)
            return bool(value[0])

        def extra(value):
            return dict({"down": boolean(value)}, **dict(zip(
                ("id", "level", "stars", "inscription", "rune", "skin"), struct.unpack_from("<6i", value, 4))))

        def victory(value):
            kind, number = struct.unpack_from("<2i", value, 4)
            return {"down": boolean(value), "type": kind, "value": number}

        special = {"dialog_id": struct.unpack("<i", reader.read(replay + 0xF0, 4))[0],
                   "extra_cards": self._list(reader, replay + 0xF8, 28, self.budgets.max_extra_cards, extra),
                   "victory_conditions": self._list(reader, replay + 0x110, 12, self.budgets.max_victory_conditions, victory)}
        commands = self._list(reader, replay + 0x128, 4, self.budgets.max_strategy_commands,
                              lambda value: struct.unpack("<i", value)[0])
        timestamp = reader.read(replay + 0x140, 16)
        native_time = dict(zip(TIME_FIELDS, struct.unpack("<8h", timestamp)))
        private["uid_mapping"] = {kind: [{"alias": alias, "raw_uid": str(raw)} for raw, alias in aliases[kind].items()]
                                  for kind in ("card", "strategy")}
        if not tape and not any(side["cards"] for side in players.values()) and not special["extra_cards"]:
            return None, "replay_empty"
        if not tape:
            raise ReplaySnapshotError("incomplete_replay_without_tape", reader.stage)
        return {"players": players, "random": {"position": position, "tape": list(tape),
                    "signed_byte_getter_values": [byte if byte < 128 else byte - 256 for byte in tape],
                    "existing_native_runner_tape_domain": all(1 <= byte <= 100 for byte in tape)},
                "special_info": special,
                "strategy_command_turns": {"values": commands, "scope": "preserved native signed list; not interpreted or automatically scheduled"},
                "time": {"json_fields": {key: native_time[key] for key in TIME_FIELDS[:6]},
                    "native_fields": native_time,
                    "json_omits_native_fields": list(TIME_FIELDS[6:]),
                    "scope": "eight raw native signed16 fields; no calendar validation or derivation; JSON keeps only six keys; saveReplayToString updates DateTime.now"},
                "external_inputs": {"boss_initialization_tuple": None, "max_native_turns": None,
                    "source": "must be supplied from separately rooted LiveBattleSnapshot/mode producer; absent from BattleReplay"}}, None

    def snapshot(self, *, includePrivate=False, retries=0):
        if type(includePrivate) is not bool:
            raise TypeError("includePrivate must be bool")
        if type(retries) is not int or not 0 <= retries <= self.budgets.max_retries:
            raise ValueError("retries outside configured budget")
        result = {"schema_version": "1.1", "kind": "live_initial_replay_snapshot",
                  "decoder_revision": "datetime-eight-short-20261031",
                  "sources": {"decoder_sha256": SOURCE_SHA256, "evidence_sha256": EVIDENCE_SHA256,
                              "metadata_evidence_sha256": METADATA_EVIDENCE_SHA256,
                              "datetime_evidence_sha256": DATETIME_EVIDENCE_SHA256,
                              "frozen_library_sha256": LIBRARY_SHA256},
                  "scope": {"status": "packaged_layout_applied_to_supplied_reader", "game_calibrated": False,
                            "names_read": False, "uid_policy": "zero preserved; Card, Strategy, playerid, serverid use separate ordinal namespaces; Card UIDs shared across sides; instances side+slot",
                            "stability": "two-pass observed equality; not atomicity/ABA proof",
                            "battle_usable": "requires external mode inputs and executor validation"}}
        for attempt in range(retries + 1):
            reader = _Reader(self.callback, self.budgets)
            private = {"contains_private_data": True, "do_not_publish_or_commit": True, "side_card_vectors": {}, "side_identifiers": {}}
            try:
                self._validate(reader)
                state, unavailable = self._capture(reader, private)
                reader.verify()
                result.update({"status": "completed" if state is not None else "not_available",
                               "attempts": attempt + 1, "read_calls": reader.calls, "read_bytes": reader.byte_count,
                               "code_fingerprint_functions": (len(self.evidence["verification_functions"])
                                    + len(self.metadata["verification_functions"])
                                    + len(self.datetime_evidence["verification_functions"]))})
                if state is not None:
                    result["state"] = state
                    result["public_state_sha256"] = sha256(json.dumps(state, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()
                else:
                    result["reason"] = unavailable
                if includePrivate:
                    private["observed_regions"] = [{"address": address, "bytes": size} for address, size in reader.regions]
                    result["private_diagnostics"] = private
                return result
            except ReplaySnapshotError as failure:
                if not isinstance(failure, _Torn):
                    try:
                        reader.verify()
                    except _Torn as changed:
                        failure = changed
                    except ReplaySnapshotError:
                        pass
                torn = isinstance(failure, _Torn)
                if torn and attempt < retries:
                    continue
                result.update({"status": "torn" if torn else "error", "error_code": failure.code,
                               "stage": failure.stage, "attempts": attempt + 1,
                               "read_calls": reader.calls, "read_bytes": reader.byte_count})
                if includePrivate:
                    result["private_diagnostics"] = private
                return result
