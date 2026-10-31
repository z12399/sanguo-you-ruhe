from copy import deepcopy
from datetime import datetime, timezone
import json
import struct
import unittest

from sanguo.game_catalog import GameCatalog, RUNTIME_MANIFEST
from sanguo.owned_roster import OwnedRosterError, build_owned_roster


def node(uid, *, card_id=4, unnamed=0):
    data = bytearray(64)
    struct.pack_into("<Qiff9iHH", data, 0, uid, card_id, 1493.0, 5800.0,
                     70, 1200, 5, 0, 2000, 0, 0, 5, 0, 1, unnamed)
    return {"uid": uid, "node": 0x20000000, "payload_hex": data.hex()}


def snapshot(nodes):
    return {"nodes": nodes, "map_header_hex": struct.pack("<QQQ", 0x20000000, 0x20000000, len(nodes)).hex(),
            "recorded_at_utc": datetime(2026, 10, 31, 10, 48, tzinfo=timezone.utc).isoformat(),
            "max_cost": 166, "slots_raw": 8, "memory_writes_or_native_calls": False,
            "account_identity_exported": False, "private_extra": {"must_not_leak": "private-marker"}}


class OwnedRosterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = GameCatalog(RUNTIME_MANIFEST)

    def build(self, data):
        return build_owned_roster(data, self.catalog, snapshot_id="test-roster:001",
                                  raw_source={"file": "outputs/private-capture.json", "bytes": 100, "sha256": "a" * 64})

    def test_export_keeps_full_gameplay_inputs_but_drops_private_uids_and_addresses(self):
        identifiers = (9000000000000019, 9000000000000020)
        result = self.build(snapshot([node(uid) for uid in identifiers]))
        serialized = json.dumps(result)
        for private in (*map(str, identifiers), "private-marker", str(0x20000000)):
            self.assertNotIn(private, serialized)
        self.assertEqual([row["player_json"]["uid"] for row in result["cards"]], [1, 2])
        fields = result["cards"][0]["player_json"]
        self.assertEqual(len(fields), 14)
        self.assertEqual((fields["evolve"], fields["locked"], fields["exp"]), (5, 1, 1200))
        self.assertEqual(result["counts"]["instances"], 2)
        self.assertEqual(result["counts"]["distinct_templates"], 1)
        self.assertTrue(result["cards"][0]["ownership"]["value"])
        self.assertIsNone(result["cards"][0]["client_constraints"]["player_legal"])

    def test_anonymous_identity_is_stable_within_this_snapshot_and_not_deck_order(self):
        original = snapshot([node(31), node(29, card_id=10)])
        before = deepcopy(original)
        first = self.build(original)
        original["nodes"].reverse()
        second = self.build(original)
        self.assertEqual(first["cards"], second["cards"])
        self.assertEqual(before["nodes"], list(reversed(original["nodes"])))
        self.assertTrue(first["privacy"]["instance_ids_are_snapshot_local"])

    def test_unknown_live_field_is_preserved_and_blocks_json_bridge(self):
        result = self.build(snapshot([node(31, unnamed=3)]))
        self.assertEqual(result["counts"]["unknown_json_field_instances"], 1)
        self.assertEqual(result["cards"][0]["unnamed_u16_at_0x3a"]["value"], 3)
        self.assertTrue(result["cards"][0]["full_json_initialization_blockers"])

    def test_duplicate_key_size_mismatch_and_key_payload_mismatch_are_rejected(self):
        data = snapshot([node(31), node(31)])
        with self.assertRaises(OwnedRosterError): self.build(data)
        data = snapshot([node(31)])
        data["map_header_hex"] = struct.pack("<QQQ", 0x20000000, 0x20000000, 2).hex()
        with self.assertRaises(OwnedRosterError): self.build(data)
        data = snapshot([node(31)])
        data["nodes"][0]["uid"] = 32
        with self.assertRaises(OwnedRosterError): self.build(data)

    def test_zero_uid_sentinel_cannot_become_a_positive_owned_identity(self):
        with self.assertRaisesRegex(OwnedRosterError, "Invalid private Card map key"):
            self.build(snapshot([node(0)]))

    def test_nonfinite_or_unconfigured_card_does_not_become_owned_model_input(self):
        data = snapshot([node(31)])
        raw = bytearray.fromhex(data["nodes"][0]["payload_hex"])
        struct.pack_into("<f", raw, 0xC, float("nan"))
        data["nodes"][0]["payload_hex"] = raw.hex()
        with self.assertRaises(OwnedRosterError): self.build(data)
        with self.assertRaises(OwnedRosterError): self.build(snapshot([node(31, card_id=999999)]))

    def test_unattributed_or_nonreadonly_source_is_rejected(self):
        for key, value in (("memory_writes_or_native_calls", True), ("account_identity_exported", True),
                           ("recorded_at_utc", "private-marker"), ("slots_raw", True)):
            data = snapshot([node(31)])
            data[key] = value
            with self.subTest(key=key), self.assertRaises(OwnedRosterError): self.build(data)
