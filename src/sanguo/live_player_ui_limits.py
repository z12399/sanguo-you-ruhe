"""Three-field, callback-only projection; this never proves player legality."""
from hashlib import sha256
import json
from pathlib import Path
import struct

SOURCE = Path(__file__).resolve().parents[2] / "evidence/native-player-ui-limits-source-0433-20261101.json"
SOURCE_SHA256 = "3495d1e6a90efd4c502e134bcada13c2580e9a43b38aa4a56f66d38a13cabc35"
CLIENT, CLIENT_GUARD = 0x126D590, 0x126F0B0
COMMON, COMMON_GUARD = 0x126FBC0, 0x126FE60


class CapSnapshotError(ValueError):
    def __init__(self, code, stage):
        super().__init__(code)
        self.code, self.stage = code, stage


class PlayerCapSnapshot:
    """No process launcher, transport, game call, write, retry or account fields."""
    def __init__(self, memory_reader, library_base, *, max_read_calls=64, max_read_bytes=65536):
        if not callable(memory_reader):
            raise TypeError("memory_reader must be callable")
        if type(library_base) is not int or library_base < 4096 or library_base % 4096 or library_base + COMMON_GUARD + 1 >= 1 << 64:
            raise ValueError("library_base must be page aligned and bounded")
        if type(max_read_calls) is not int or max_read_calls < 1 or type(max_read_bytes) is not int or max_read_bytes < 1:
            raise ValueError("positive integer budgets required")
        raw = SOURCE.read_bytes()
        if sha256(raw).hexdigest() != SOURCE_SHA256:
            raise ValueError("Cap source binding mismatch")
        self.source = json.loads(raw.decode("utf8"))
        self.callback, self.base = memory_reader, library_base
        self.max_calls, self.max_bytes = max_read_calls, max_read_bytes

    def snapshot(self):
        calls, total = 0, 0
        regions = {}
        stage = "code_validation"

        def read(address, size, *, retain=True):
            nonlocal calls, total
            if type(address) is not int or type(size) is not int or address < 4096 or size < 1 or address + size >= 1 << 64:
                raise CapSnapshotError("invalid_read_range", stage)
            if calls + 1 > self.max_calls or total + size > self.max_bytes:
                raise CapSnapshotError("read_budget_exceeded", stage)
            calls += 1
            total += size
            try:
                raw = self.callback(address, size)
                if not isinstance(raw, (bytes, bytearray, memoryview)):
                    raise TypeError()
                raw = bytes(raw)
            except Exception:
                raise CapSnapshotError("memory_read_failed", stage) from None
            if len(raw) != size:
                raise CapSnapshotError("short_memory_read", stage)
            if retain:
                previous = regions.setdefault((address, size), raw)
                if raw != previous:
                    raise CapSnapshotError("torn_capture", stage)
            return raw

        result = {
            "kind": "stable_player_cap_cache_projection_0433",
            "source_sha256": SOURCE_SHA256,
            "scope": {
                "locator": "exact_ELF_global_GOT_and_initialized_byte_guard",
                "authenticated_login_or_account_session_verified": False,
                "loaded_CommonConfig_manifest_verified": False,
                "held_card_ownership_or_loadout_verified": False,
                "server_acceptance_verified": False,
                "all_mode_legality_verified": False,
                "player_legal": None,
                "B_server_producer_closure_increment": 0,
            },
        }
        try:
            selected = set(self.source["verification_function_names"])
            for fn in self.source["functions"]:
                if fn["name"] in selected:
                    raw = read(self.base + fn["va"], fn["bytes"])
                    if sha256(raw).hexdigest() != fn["sha256"]:
                        raise CapSnapshotError("code_fingerprint_mismatch", stage)
            stage = "typed_roots"
            for root in self.source["got_relocations"]:
                value, = struct.unpack("<Q", read(self.base + int(root["got_va"], 16), 8))
                if value != self.base + int(root["symbol_va"], 16):
                    raise CapSnapshotError("root_GOT_mismatch", stage)
            stage = "initialized_guard"
            for owner, guard in (("Client", CLIENT_GUARD), ("Common", COMMON_GUARD)):
                if not read(self.base + guard, 1)[0] & 1:
                    raise CapSnapshotError(owner + "_guard_bit0_unset", stage)
            stage = "three_cap_fields"
            max_cost, slots = struct.unpack("<ii", read(self.base + CLIENT + 0x58, 8))
            further_evolve, = struct.unpack("<i", read(self.base + COMMON + 0x17C, 4))
            stage = "all_regions_second_pass"
            for (address, size), expected in tuple(regions.items()):
                if read(address, size, retain=False) != expected:
                    raise CapSnapshotError("torn_capture", stage)
            result.update({
                "status": "completed",
                "state": {
                    "standard_deck_max_cost": max_cost,
                    "standard_deck_unlocked_slots_raw": slots,
                    "standard_deck_UI_signed_min8": min(slots, 8),
                    "standard_deck_UI_active_slot_loop_enters": slots >= 1,
                    "further_evolve_UI_threshold_raw": further_evolve,
                    "positive_cap_rule_domain": max_cost > 0 and slots > 0 and further_evolve > 0,
                },
                "consistency": {"all_consumed_regions_equal_second_pass": True, "regions": len(regions), "retries": 0},
            })
        except CapSnapshotError as error:
            result.update({"status": "error", "error": {"code": error.code, "stage": error.stage}})
        result["reads"] = {"calls": calls, "bytes": total}
        return result
