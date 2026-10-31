"""Read-only rooted Rog card-choice popup; no process or account capability."""

from collections import deque
from hashlib import sha256
import json
from pathlib import Path
import struct

from .live_battle_snapshot import (_Reader, _Torn, LiveSnapshotError,
                                   SnapshotBudgets, DIRECTOR_GLOBAL)


EVIDENCE = Path(__file__).resolve().parents[2] / "evidence/native-live-rog-card-choice-layout-0433-20261031.json"
EVIDENCE_SHA256 = "1eae4557467130bbf1332b79cb666e67d2eac2fa6fb6ea265b0ec5ca57c8c39d"
SOURCE_SHA256 = sha256(Path(__file__).read_bytes()).hexdigest()
ROG_LAYER_VPTR, POPUP_VPTR = 0x11BCF90, 0x11AFA00


class LiveRogCardChoiceSnapshot:
    """Double-read stable popup view, not an atomic snapshot or server receipt."""

    def __init__(self, memory_reader, library_base, *, budgets=None):
        if not callable(memory_reader):
            raise TypeError("memory_reader must be callable")
        if (type(library_base) is not int or library_base < 4096 or library_base % 4096
                or library_base + DIRECTOR_GLOBAL + 8 >= 1 << 64):
            raise ValueError("Nonzero page-aligned bounded library_base required")
        self.budgets = SnapshotBudgets() if budgets is None else budgets
        if not isinstance(self.budgets, SnapshotBudgets):
            raise TypeError("budgets must be SnapshotBudgets")
        raw = EVIDENCE.read_bytes()
        if sha256(raw).hexdigest() != EVIDENCE_SHA256:
            raise ValueError("Rog popup layout fingerprint mismatch")
        self.evidence = json.loads(raw)
        shared = Path(__file__).with_name("live_battle_snapshot.py")
        if sha256(shared.read_bytes()).hexdigest() != self.evidence["shared_reader_source"]["sha256"]:
            raise ValueError("Shared bounded reader source differs")
        self.callback, self.base = memory_reader, library_base

    def _code(self, reader):
        reader.stage = "library_validation"
        for row in self.evidence["verification_functions"]:
            raw = reader.read(self.base + int(row["va"], 16), row["size_bytes"], observe=False)
            if sha256(raw).hexdigest() != row["sha256"]:
                raise LiveSnapshotError("library_code_mismatch", reader.stage)

    def _layer(self, reader):
        reader.stage = "scene_graph"
        director = reader.pointer(self.base + DIRECTOR_GLOBAL, allow_null=True)
        scene = reader.pointer(director + 0xB8, allow_null=True) if director else 0
        queue, seen, found = deque([scene] if scene else []), set(), []
        while queue:
            node = queue.popleft()
            if node in seen:
                raise LiveSnapshotError("scene_cycle_or_shared_node", reader.stage)
            if len(seen) >= self.budgets.max_scene_nodes:
                raise LiveSnapshotError("scene_node_budget_exceeded", reader.stage)
            seen.add(node)
            if reader.pointer(node) == self.base + ROG_LAYER_VPTR:
                found.append(node)
                if len(found) > 1:
                    raise LiveSnapshotError("ambiguous_rog_layers", reader.stage)
            children = reader.pointer(node + 0xB8, allow_null=True)
            if not children:
                continue
            data = reader.pointer(children + 0x18)
            count, capacity, values = struct.unpack("<IIQ", reader.read(data, 16))
            if count > capacity:
                raise LiveSnapshotError("invalid_scene_child_header", reader.stage)
            if count > self.budgets.max_children_per_node:
                raise LiveSnapshotError("scene_child_budget_exceeded", reader.stage)
            if count:
                if values < 4096 or values % 8:
                    raise LiveSnapshotError("invalid_scene_child_array", reader.stage)
                pointers = struct.unpack(f"<{count}Q", reader.read(values, count * 8))
                if any(v < 4096 or v % 8 for v in pointers):
                    raise LiveSnapshotError("null_or_invalid_scene_child", reader.stage)
                if len(queue) + len(seen) + count > self.budgets.max_scene_nodes:
                    raise LiveSnapshotError("scene_node_budget_exceeded", reader.stage)
                queue.extend(pointers)
        return (found[0] if found else None), seen

    def _vector(self, reader, pointer):
        begin, end, capacity = struct.unpack("<3Q", reader.read(pointer, 24))
        if not any((begin, end, capacity)):
            return []
        if (begin < 4096 or begin % 4 or not begin <= end <= capacity
                or (end - begin) % 4 or (capacity - begin) % 4):
            raise LiveSnapshotError("invalid_choice_vector", reader.stage)
        count = (end - begin) // 4
        if count > self.budgets.max_cards:
            raise LiveSnapshotError("choice_item_budget_exceeded", reader.stage)
        return list(struct.unpack(f"<{count}i", reader.read(begin, count * 4))) if count else []

    def snapshot(self, *, retries=0):
        if type(retries) is not int or not 0 <= retries <= self.budgets.max_retries:
            raise ValueError("retries outside explicit budget")
        attempts, calls, byte_count = [], 0, 0
        for index in range(retries + 1):
            reader = _Reader(self.callback, self.budgets)
            reader.calls, reader.bytes = calls, byte_count
            try:
                self._code(reader)
                layer, nodes = self._layer(reader)
                status, state = "not_rog_scene", None
                if layer:
                    reader.stage = "rog_card_choice_popup"
                    popup = reader.pointer(layer + 0x228, allow_null=True)
                    status = "not_card_choice_popup"
                    if popup:
                        if reader.pointer(popup) != self.base + POPUP_VPTR:
                            raise LiveSnapshotError("unexpected_choice_popup_vptr", reader.stage)
                        if popup not in nodes:
                            raise LiveSnapshotError("choice_popup_not_in_scene", reader.stage)
                        candidates = self._vector(reader, popup + 0x168)
                        selected = self._vector(reader, popup + 0x180)
                        required = struct.unpack("<i", reader.read(popup + 0x198, 4))[0]
                        status = "completed"
                        state = {"candidate_card_ids": candidates, "selected_card_ids": selected,
                            "required_count": required, "candidate_count": len(candidates),
                            "selected_count": len(selected),
                            "scope": "popup template CardIDs and raw requested count; no UID, ownership or recommended choice"}
                reader.verify_window()
                self._code(reader)
                result = {"status": status, "attempts": index + 1,
                    "reads": {"calls": reader.calls, "bytes": reader.bytes},
                    "sources": {"decoder_sha256": SOURCE_SHA256,
                        "layout_file": EVIDENCE.name, "layout_sha256": EVIDENCE_SHA256},
                    "consistency": "double-read stable window; ABA and callback-internal tearing remain possible"}
                if state is not None:
                    result["state"] = state
                    result["public_state_sha256"] = sha256(json.dumps(state, ensure_ascii=False,
                        sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()
                return result
            except _Torn as exc:
                attempts.append({"code": exc.code, "stage": exc.stage})
                if index < retries:
                    calls, byte_count = reader.calls, reader.bytes
                    continue
                status = "torn"
            except LiveSnapshotError as exc:
                attempts.append({"code": exc.code, "stage": exc.stage})
                status = "error"
            return {"status": status, "attempts": index + 1, "errors": attempts,
                    "reads": {"calls": reader.calls, "bytes": reader.bytes},
                    "sources": {"decoder_sha256": SOURCE_SHA256, "layout_sha256": EVIDENCE_SHA256}}
