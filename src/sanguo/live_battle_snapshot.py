"""Bounded read-only decoding of the audited 0.43.3 AArch64 live structures.

The caller supplies the only IO capability: memory_reader(address, length).
This module never calls native functions or writes process memory. A successful
double read is an observed-stable window, not an atomicity or replay guarantee.
"""

from collections import deque
from dataclasses import asdict, dataclass
from hashlib import sha256
import json
from pathlib import Path
import struct


LIBRARY_SHA256 = "31ee9c660dfabc1e324d89e23dcdbf4e2c4cb44eb49e5c0cd6c2079c2c0a1e4a"
EVIDENCE_SHA256 = "c98ebe3bb51f3a51885240740eaa682469fd1baca714c14954412824fdf6d28d"
EVIDENCE = Path(__file__).resolve().parents[2] / "evidence/native-live-structure-0433-20261031.json"
POSITION_EVIDENCE = Path(__file__).resolve().parents[2] / "evidence/native-live-position-layout-0433-20261031.json"
POSITION_EVIDENCE_SHA256 = "5e68f73dc597af5ba8418c8d428c8a9e6eedfd739f4934894528993719f7d272"
DECODER_REVISION = 3
SOURCE_SHA256 = sha256(Path(__file__).read_bytes()).hexdigest()
DIRECTOR_GLOBAL = 0x127A1A0
BATTLE_LAYER_VPTR = 0x1162038
ZONES = {"deck": 0x08, "hand": 0x38, "field": 0x68, "grave": 0x98}


class LiveSnapshotError(ValueError):
    """Public errors contain fixed codes, never callback messages or addresses."""

    def __init__(self, code, stage):
        super().__init__(code)
        self.code, self.stage = code, stage


class _Torn(LiveSnapshotError):
    pass


@dataclass(frozen=True)
class SnapshotBudgets:
    max_scene_nodes: int = 2048
    max_children_per_node: int = 512
    max_deque_items: int = 512
    max_cards: int = 1024
    max_tape_bytes: int = 262144
    max_read_calls: int = 24000
    max_read_bytes: int = 4194304
    max_retries: int = 2

    def __post_init__(self):
        for key, value in asdict(self).items():
            if type(value) is not int or value < (0 if key == "max_retries" else 1):
                raise ValueError("Budgets require positive integers; max_retries may be zero")


class _Reader:
    def __init__(self, callback, budget):
        self.callback, self.budget = callback, budget
        self.calls = self.bytes = 0
        self.regions = {}
        self.stage = "library_validation"

    def read(self, address, size, *, observe=True):
        if (type(address) is not int or address < 4096 or address >= 1 << 64
                or type(size) is not int or size < 0 or address + size > 1 << 64):
            raise LiveSnapshotError("invalid_read_range", self.stage)
        if not size:
            return b""
        if (self.calls + 1 > self.budget.max_read_calls
                or self.bytes + size > self.budget.max_read_bytes):
            raise LiveSnapshotError("read_budget_exceeded", self.stage)
        self.calls += 1
        self.bytes += size
        try:
            raw = self.callback(address, size)
        except Exception:
            raise LiveSnapshotError("memory_read_failed", self.stage) from None
        if not isinstance(raw, (bytes, bytearray, memoryview)):
            raise LiveSnapshotError("short_or_invalid_memory_read", self.stage)
        try:
            raw = bytes(raw)
        except Exception:
            raise LiveSnapshotError("short_or_invalid_memory_read", self.stage) from None
        if len(raw) != size:
            raise LiveSnapshotError("short_or_invalid_memory_read", self.stage)
        if observe:
            previous = self.regions.setdefault((address, size), raw)
            if previous != raw:
                raise _Torn("memory_changed_during_capture", self.stage)
        return raw

    def pointer(self, address, *, allow_null=False):
        value = struct.unpack("<Q", self.read(address, 8))[0]
        if value == 0 and allow_null:
            return value
        if value < 4096 or value % 8:
            raise LiveSnapshotError("invalid_pointer", self.stage)
        return value

    def verify_window(self):
        self.stage = "consistency_check"
        for (address, size), expected in tuple(self.regions.items()):
            if self.read(address, size, observe=False) != expected:
                raise _Torn("memory_changed_during_capture", self.stage)


class LiveBattleSnapshot:
    """Decode a rooted battle view; no account, UID, or process adapter is included.

    snapshot(retries=0) returns completed, torn, not_battle_scene, or error.
    Only completed includes state. Optional private diagnostics are explicitly
    isolated under private_diagnostics and must not be published or committed.
    """

    def __init__(self, memory_reader, library_base, *, budgets=None):
        if not callable(memory_reader):
            raise TypeError("memory_reader must be callable")
        if type(library_base) is not int or library_base < 4096 or library_base % 4096:
            raise ValueError("library_base must be a nonzero page-aligned integer")
        if library_base + DIRECTOR_GLOBAL + 8 >= 1 << 64:
            raise ValueError("library_base overflows address space")
        if budgets is None:
            budgets = SnapshotBudgets()
        if not isinstance(budgets, SnapshotBudgets):
            raise TypeError("budgets must be SnapshotBudgets")
        raw = EVIDENCE.read_bytes()
        if sha256(raw).hexdigest() != EVIDENCE_SHA256:
            raise ValueError("Live structure evidence fingerprint mismatch")
        self.evidence = json.loads(raw.decode("utf-8"))
        if self.evidence["source"]["library_sha256"] != LIBRARY_SHA256:
            raise ValueError("Live structure library binding mismatch")
        raw_position = POSITION_EVIDENCE.read_bytes()
        if sha256(raw_position).hexdigest() != POSITION_EVIDENCE_SHA256:
            raise ValueError("Live position evidence fingerprint mismatch")
        self.position_evidence = json.loads(raw_position.decode("utf-8"))
        if self.position_evidence["scope"]["library_sha256"] != LIBRARY_SHA256:
            raise ValueError("Live position library binding mismatch")
        self.memory_reader, self.library_base, self.budgets = memory_reader, library_base, budgets

    def _validate_library(self, reader):
        reader.stage = "library_validation"
        for entry in (self.evidence["verification_functions"]
                      + self.position_evidence["verification_functions"]):
            raw = reader.read(self.library_base + int(entry["va"], 16), entry["size_bytes"], observe=False)
            if sha256(raw).hexdigest() != entry["sha256"]:
                raise LiveSnapshotError("library_code_mismatch", reader.stage)

    def _find_layer(self, reader, private):
        reader.stage = "scene_graph"
        director = reader.pointer(self.library_base + DIRECTOR_GLOBAL, allow_null=True)
        private["director"] = director
        if not director:
            return None
        scene = reader.pointer(director + 0xB8, allow_null=True)
        private["running_scene"] = scene
        if not scene:
            return None
        queue, visited, found = deque([scene]), set(), []
        while queue:
            node = queue.popleft()
            if node in visited:
                raise LiveSnapshotError("scene_cycle_or_shared_node", reader.stage)
            if len(visited) >= self.budgets.max_scene_nodes:
                raise LiveSnapshotError("scene_node_budget_exceeded", reader.stage)
            visited.add(node)
            vptr = reader.pointer(node)
            if vptr == self.library_base + BATTLE_LAYER_VPTR:
                found.append(node)
                if len(found) > 1:
                    raise LiveSnapshotError("ambiguous_battle_layers", reader.stage)
            children = reader.pointer(node + 0xB8, allow_null=True)
            if not children:
                continue
            data = reader.pointer(children + 0x18)
            raw = reader.read(data, 16)
            count, capacity, pointers = struct.unpack("<IIQ", raw)
            if count > capacity:
                raise LiveSnapshotError("invalid_scene_child_header", reader.stage)
            if count > self.budgets.max_children_per_node:
                raise LiveSnapshotError("scene_child_budget_exceeded", reader.stage)
            if count:
                if pointers < 4096 or pointers % 8:
                    raise LiveSnapshotError("invalid_scene_child_array", reader.stage)
                values = struct.unpack(f"<{count}Q", reader.read(pointers, count * 8))
                if any(value < 4096 or value % 8 for value in values):
                    raise LiveSnapshotError("null_or_invalid_scene_child", reader.stage)
                if len(queue) + len(visited) + count > self.budgets.max_scene_nodes:
                    raise LiveSnapshotError("scene_node_budget_exceeded", reader.stage)
                queue.extend(values)
        return found[0] if found else None

    def _deque(self, reader, base):
        raw = reader.read(base, 0x30)
        allocation_begin, begin, end, allocation_end, start, size = struct.unpack("<6Q", raw)
        if size > self.budgets.max_deque_items:
            raise LiveSnapshotError("deque_item_budget_exceeded", reader.stage)
        pointers = (allocation_begin, begin, end, allocation_end)
        if not any(pointers):
            if start or size:
                raise LiveSnapshotError("invalid_empty_deque_header", reader.stage)
            return []
        if (any(pointer < 4096 or pointer % 8 for pointer in pointers)
                or not allocation_begin <= begin <= end <= allocation_end):
            raise LiveSnapshotError("invalid_deque_map_header", reader.stage)
        blocks = (end - begin) // 8
        if start > blocks * 512:
            raise LiveSnapshotError("deque_map_bounds", reader.stage)
        if not size:
            return []
        if not blocks or (start + size - 1) // 512 >= blocks:
            raise LiveSnapshotError("deque_map_bounds", reader.stage)
        values = []
        for index in range(start, start + size):
            block = reader.pointer(begin + (index // 512) * 8)
            values.append(reader.pointer(block + (index % 512) * 8, allow_null=True))
        return values

    def _card(self, reader, pointer, cards, aliases):
        if pointer in aliases:
            return aliases[pointer]
        if len(cards) >= self.budgets.max_cards:
            raise LiveSnapshotError("card_budget_exceeded", reader.stage)
        alias = f"card-{len(cards) + 1:04d}"
        aliases[pointer] = alias
        # This signed native field is independent of a compacted deque index.
        # Include the separate region in the same capture/reread fence.
        position = struct.unpack("<i", reader.read(pointer + 0x10, 4))[0]
        raw = reader.read(pointer + 0x48, 0x50)
        def signed(offset):
            return struct.unpack_from("<i", raw, offset - 0x48)[0]
        attack = (signed(0x78) + signed(0x80)) & 0xFFFFFFFF
        if attack >= 1 << 31:
            attack -= 1 << 32
        cards[alias] = {
            "position": position,
            "card_id": signed(0x48), "level": signed(0x4C), "stars": signed(0x50),
            "blessing1": signed(0x54), "blessing2": signed(0x58), "skin": signed(0x5C),
            "remaining_wait": signed(0x70), "evolve": signed(0x74),
            "attack": attack, "attack_base": signed(0x7C),
            "hp": signed(0x84), "hp_base": signed(0x88), "max_hp": signed(0x8C),
            "state": signed(0x94),
        }
        return alias

    def _capture(self, reader, private):
        layer = self._find_layer(reader, private)
        if layer is None:
            return None
        private["battle_layer"] = layer
        reader.stage = "battle_state"
        logic = reader.pointer(layer + 0x1D8, allow_null=True)
        private["battle_logic"] = logic
        if not logic:
            raise LiveSnapshotError("battle_not_initialized", reader.stage)
        return self._capture_logic(reader, private, logic)

    def _capture_logic(self, reader, private, logic):
        """Shared field/container view after an explicitly identified locator."""
        reader.stage = "battle_state"
        private["battle_logic"] = logic
        down, up, current, _ = struct.unpack("<4Q", reader.read(logic, 0x20))
        if down < 4096 or up < 4096 or down % 8 or up % 8 or down == up:
            raise LiveSnapshotError("invalid_battle_players", reader.stage)
        if current not in (0, down, up):
            raise LiveSnapshotError("unknown_current_player", reader.stage)
        control = reader.read(logic + 0x20, 0x22)
        phase, next_phase, turn = struct.unpack_from("<3i", control)
        maximum = struct.unpack_from("<i", control, 0x18)[0]
        flags = control[0x1C:0x22]
        if any(flag not in (0, 1) for flag in flags):
            raise LiveSnapshotError("invalid_battle_boolean", reader.stage)
        random_header = reader.read(logic + 0x108, 0x20)
        position = struct.unpack_from("<i", random_header)[0]
        begin, end, capacity = struct.unpack_from("<3Q", random_header, 8)
        if end < begin or capacity < end or (begin == 0 and (end or capacity)):
            raise LiveSnapshotError("invalid_rng_header", reader.stage)
        if end - begin > self.budgets.max_tape_bytes:
            raise LiveSnapshotError("rng_tape_budget_exceeded", reader.stage)
        if position < 0:
            raise LiveSnapshotError("invalid_rng_position", reader.stage)
        tape = reader.read(begin, end - begin) if end > begin else b""
        cards, aliases, players = {}, {}, {}
        private["player_down"], private["player_up"] = down, up
        for side, player in (("down", down), ("up", up)):
            hp, maximum_hp = struct.unpack("<2i", reader.read(player + 0x1B8, 8))
            zones = {}
            for name, offset in ZONES.items():
                zones[name] = [self._card(reader, card, cards, aliases) if card else None
                               for card in self._deque(reader, player + offset)]
            players[side] = {"wall_hp": hp, "wall_max_hp": maximum_hp, "zones": zones}
        private["card_addresses"] = {alias: pointer for pointer, alias in aliases.items()}
        return {
            "turn_internal": turn, "phase": phase, "next_phase": next_phase,
            "max_native_turns": maximum,
            "current_side": "down" if current == down else "up" if current == up else None,
            **dict(zip(("battle_end", "player_down_win", "condition_success", "time_over",
                        "player_died", "extra_card_started"), map(bool, flags))),
            "random": {"position": position, "tape": [byte if byte < 128 else byte - 256 for byte in tape],
                       "length": len(tape), "bytes_sha256": sha256(tape).hexdigest(),
                       "position_within_tape": position <= len(tape),
                       "normal_generated_domain": bool(tape) and all(1 <= byte <= 100 for byte in tape)},
            "players": players, "cards": cards,
        }

    def snapshot(self, *, retries=0, include_private=False):
        """Locate the unique live scene layer, then decode its BattleLogic."""
        return self._snapshot(retries=retries, include_private=include_private)

    def snapshot_logic(self, logic_pointer, *, retries=0, include_private=False):
        """Decode a caller-owned offline model logic pointer, without scene IO.

        Uses the same version checks, budgets, sparse zone slots, aliases and
        consistency fence as snapshot(). It does not locate a live scene.
        """
        if (type(logic_pointer) is not int or logic_pointer < 4096 or logic_pointer % 8
                or logic_pointer + 0x128 >= 1 << 64):
            raise ValueError("logic_pointer must be a bounded nonzero aligned model pointer")
        return self._snapshot(retries=retries, include_private=include_private,
                              logic_pointer=logic_pointer)

    def _snapshot(self, *, retries, include_private, logic_pointer=None):
        if type(retries) is not int or not 0 <= retries <= self.budgets.max_retries:
            raise ValueError("retries must fit the explicit retry budget")
        if type(include_private) is not bool:
            raise TypeError("include_private must be bool")
        reader = _Reader(self.memory_reader, self.budgets)
        result = {
            "schema_version": 1, "kind": ("read_only_live_battle_snapshot" if logic_pointer is None
                                          else "read_only_model_logic_snapshot"),
            "locator": ("cocos_scene_graph" if logic_pointer is None
                        else "explicit_model_logic_pointer"),
            "scope": "audited_google_0.43.3_arm64_layout",
            "source": {"library_sha256": LIBRARY_SHA256, "structure_evidence_sha256": EVIDENCE_SHA256,
                       "position_evidence_sha256": POSITION_EVIDENCE_SHA256,
                       "decoder_revision": DECODER_REVISION,
                       "decoder_sha256": SOURCE_SHA256,
                       "library_check": "selected_original_function_bytes_not_whole_live_file"},
            "consistency": {"atomic": False, "method": "capture_then_reread_every_observed_region"},
            "coverage": {"zones": list(ZONES), "card_identity": "snapshot_local_alias",
                         "card_position": "signed32 BattleCard+0x10; distinct from deque index; may be stale until end-phase compaction",
                         "not_decoded": ["account_UIDs", "strategy", "statuses", "skills",
                                         "pending_event_queue", "full_replay_checkpoint"]},
        }
        private, failures = {}, []
        try:
            self._validate_library(reader)
            for attempt in range(retries + 1):
                private = {}
                reader.regions = {}
                try:
                    state = (self._capture(reader, private) if logic_pointer is None
                             else self._capture_logic(reader, private, logic_pointer))
                    reader.verify_window()
                    result["status"] = "completed" if state is not None else "not_battle_scene"
                    if state is not None:
                        result["state"] = state
                    result["consistency"]["observed_regions_stable"] = True
                    break
                except _Torn as exc:
                    failures.append({"attempt": attempt + 1, "code": exc.code, "stage": exc.stage})
                    if attempt == retries:
                        result["status"] = "torn"
                        result["consistency"]["observed_regions_stable"] = False
        except LiveSnapshotError as exc:
            result["status"] = "error"
            result["error"] = {"code": exc.code, "stage": exc.stage}
        result["attempts"] = (len(failures) + (1 if result["status"] not in ("torn",) else 0)
                              if result["status"] != "error" else len(failures) + 1)
        result["torn_attempts"] = failures
        result["reads"] = {"calls": reader.calls, "bytes": reader.bytes,
                           "budgets": asdict(self.budgets)}
        if include_private:
            result["private_diagnostics"] = {"publishable": False,
                                              "library_base": self.library_base, **private}
        return result
