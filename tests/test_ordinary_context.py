"""Pure source-identity tests. No native executor, process or network calls."""

from copy import deepcopy
import hashlib
from pathlib import Path
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

from sanguo.game_catalog import GameCatalog
import sanguo.ordinary_context as binder


ROOT = Path(__file__).resolve().parents[1]


class OrdinaryContextBinderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogs = {name: GameCatalog(spec["manifest"], repo_root=ROOT)
                        for name, spec in binder.SNAPSHOTS.items()}
        cls.binders = {name: binder.OrdinaryContextBinder(cls.catalogs[name], snapshot=name)
                       for name in binder.SNAPSHOTS}

    def assert_code(self, expected, callback):
        with self.assertRaisesRegex(binder.OrdinaryContextError, "^" + expected + "$"):
            callback()

    def test_both_snapshots_all_552_existing_identities(self):
        for snapshot, item in self.binders.items():
            with self.subTest(snapshot=snapshot):
                catalog = self.catalogs[snapshot]
                raw = (ROOT / binder.SNAPSHOTS[snapshot]["xml"]).read_bytes()
                root = ET.fromstring(raw)
                expected = []
                # Independent traversal of original ET; no binder-internal rows.
                story_ordinal = 0
                for story in root:
                    if story.tag != "Story":
                        continue
                    story_ordinal += 1
                    for index, difficulty in enumerate(node for node in story if node.tag == "Difficulty"):
                        battle = [node for node in difficulty if node.tag == "Battle"]
                        self.assertEqual(len(battle), 1)
                        path = f"/Levels[1]/Story[{story_ordinal}]/Difficulty[{index + 1}]/Battle[1]"
                        identity = "encounter:LevelInfo:" + path
                        expected.append({"story_id": int(story.attrib["id"]),
                                         "difficulty_index": index, "encounter_id": identity})
                        result = item.bind(route=0, story_id=int(story.attrib["id"]),
                                           difficulty_index=index, opaque_u16=65535)
                        self.assertEqual(result["encounter_id"], identity)
                        self.assertEqual(result["source"], catalog.encounters[identity]["source"])
                        self.assertEqual(result["raw"]["story_attributes"], story.attrib)
                        self.assertEqual(result["raw"]["difficulty"]["attributes"], difficulty.attrib)
                        self.assertEqual(result["raw"]["battle"]["attributes"], battle[0].attrib)
                        self.assertEqual([node["attributes"] for node in result["raw"]["battle"].get("children", [])
                                          if node["tag"] == "Card"],
                                         [node.attrib for node in battle[0] if node.tag == "Card"])
                        for node in result["nodes"].values():
                            location = node["position"]
                            fragment = raw[location["start_byte"]:location["end_byte_exclusive"]]
                            self.assertEqual(hashlib.sha256(fragment).hexdigest(), location["fragment_sha256"])
                            ET.fromstring(fragment)  # All original spans are full elements.
                        self.assertFalse(result["execution_ready"])
                        self.assertFalse(result["runtime_cards_generated"])
                        self.assertFalse(result["server_producer_verified"])
                self.assertEqual(len(expected), 552)
                self.assertEqual(story_ordinal, 206)
                self.assertEqual(item.contexts(), expected)
                self.assertEqual(item.summary()["difficulty_count_distribution"], {"1": 28, "2": 10, "3": 168})

    def test_index_zero_is_not_xml_difficulty_level_or_value(self):
        for snapshot, item in self.binders.items():
            result = item.bind(route=0, story_id=0, difficulty_index=0, opaque_u16=0)
            self.assertEqual(result["raw"]["difficulty"]["attributes"]["level"], "1")
            self.assertEqual(result["raw"]["difficulty"]["attributes"]["value"], "1")
            self.assertTrue(result["encounter_id"].endswith("/Story[1]/Difficulty[1]/Battle[1]"))
            self.assert_code("difficulty_index_out_of_range",
                             lambda: item.bind(route=0, story_id=0, difficulty_index=1, opaque_u16=0))

    def test_same_identity_does_not_merge_different_snapshots(self):
        a, b = [item.bind(route=0, story_id=0, difficulty_index=0, opaque_u16=1)
                for item in self.binders.values()]
        self.assertEqual(a["encounter_id"], b["encounter_id"])
        self.assertEqual(a["provenance"]["ordinary_context_source_sha256"], binder.SOURCE_SHA256)
        self.assertEqual(a["provenance"]["native_semantic_evidence"]["path"], binder.STATIC_RECEIPT)
        self.assertNotEqual(a["provenance"]["manifest"]["sha256"], b["provenance"]["manifest"]["sha256"])
        self.assertNotEqual(a["provenance"]["original_xml"]["sha256"], b["provenance"]["original_xml"]["sha256"])

    def test_strict_caller_types_and_bounds(self):
        item = self.binders["packaged_0433"]
        base = dict(route=0, story_id=0, difficulty_index=0, opaque_u16=0)
        for field, values in {
            "route": [True, False, 0.0, "0", None, -(1 << 31) - 1, 1 << 31],
            "story_id": [True, 0.0, "0", None, -(1 << 31) - 1, 1 << 31],
            "difficulty_index": [True, 0.0, "0", None, -1, 1 << 31],
            "opaque_u16": [True, 0.0, "0", None, -1, 65536],
        }.items():
            for value in values:
                with self.subTest(field=field, value=value):
                    args = {**base, field: value}
                    self.assert_code("invalid_" + field, lambda: item.bind(**args))
        for value in [-1, 1, 11]:
            self.assert_code("route_not_ordinary_zero", lambda: item.bind(**{**base, "route": value}))
        self.assert_code("unknown_root_direct_story_id", lambda: item.bind(**{**base, "story_id": 999999}))
        self.assert_code("difficulty_index_out_of_range", lambda: item.bind(**{**base, "difficulty_index": (1 << 31) - 1}))
        for value in [0, 65535]:
            self.assertEqual(item.bind(**{**base, "opaque_u16": value})["request_context"]["opaque_u16"], value)

    def test_no_shared_output_or_catalog_mutation(self):
        item = self.binders["packaged_0433"]
        catalog = self.catalogs["packaged_0433"]
        before = deepcopy(catalog.encounters)
        args = dict(route=0, story_id=0, difficulty_index=0, opaque_u16=9)
        a = item.bind(**args)
        a["raw"]["battle"]["attributes"]["invented"] = "bad"
        a["provenance"]["manifest"]["sha256"] = "bad"
        item.contexts()[0]["story_id"] = 444
        item.summary()["provenance"]["snapshot"] = "bad"
        b = item.bind(**args)
        self.assertNotIn("invented", b["raw"]["battle"]["attributes"])
        self.assertNotEqual(b["provenance"]["manifest"]["sha256"], "bad")
        self.assertEqual(item.contexts()[0]["story_id"], 0)
        self.assertEqual(catalog.encounters, before)

    def test_only_exact_verified_catalog_and_snapshot(self):
        catalog = self.catalogs["packaged_0433"]
        for value in [None, {}, object()]:
            self.assert_code("verified_game_catalog_required",
                             lambda: binder.OrdinaryContextBinder(value, snapshot="packaged_0433"))
        for value in [None, True, [], "other"]:
            self.assert_code("unsupported_snapshot", lambda: binder.OrdinaryContextBinder(catalog, snapshot=value))
        self.assert_code("catalog_snapshot_path_mismatch", lambda: binder.OrdinaryContextBinder(catalog, snapshot="runtime_cache_20261031"))

    def test_modified_file_bytes_rejected_without_writing_sources(self):
        original = Path.read_bytes
        catalog = self.catalogs["packaged_0433"]
        spec = binder.SNAPSHOTS["packaged_0433"]
        for relative in [spec["manifest"], spec["xml"], binder.STATIC_RECEIPT]:
            target = (ROOT / relative).resolve()

            def modified(path):
                raw = original(path)
                return raw + b" " if path.resolve() == target else raw

            with self.subTest(file=relative), patch.object(Path, "read_bytes", modified):
                self.assert_code("frozen_source_mismatch",
                                 lambda: binder.OrdinaryContextBinder(catalog, snapshot="packaged_0433"))

    def test_catalog_identity_and_provenance_mismatch_rejected(self):
        catalog = self.catalogs["packaged_0433"]
        identity = self.binders["packaged_0433"].contexts()[0]["encounter_id"]
        with patch.dict(catalog.provenance, manifest_sha256="0" * 64):
            self.assert_code("catalog_manifest_provenance_mismatch",
                             lambda: binder.OrdinaryContextBinder(catalog, snapshot="packaged_0433"))
        with patch.dict(catalog.sources[binder.MEMBER], sha256="0" * 64):
            self.assert_code("catalog_levelinfo_binding_mismatch",
                             lambda: binder.OrdinaryContextBinder(catalog, snapshot="packaged_0433"))
        for value in [None, {"id": identity, "source": {"member": binder.MEMBER, "node_path": "wrong"}}]:
            with patch.dict(catalog.encounters, {identity: value}):
                self.assert_code("catalog_encounter_identity_mismatch",
                                 lambda: binder.OrdinaryContextBinder(catalog, snapshot="packaged_0433"))

    def test_structural_fail_closed_and_direct_child_scope(self):
        invalid = [
            (b'<Other/>', "unexpected_levelinfo_root"),
            (b'<Levels/>', "no_root_direct_story"),
            (b'<Levels><Wrapper><Story id="1"><Difficulty><Battle/></Difficulty></Story></Wrapper></Levels>', "no_root_direct_story"),
            (b'<Levels><Story><Difficulty><Battle/></Difficulty></Story></Levels>', "noncanonical_story_id"),
            (b'<Levels><Story id="01"><Difficulty><Battle/></Difficulty></Story></Levels>', "noncanonical_story_id"),
            (b'<Levels><Story id="2147483648"><Difficulty><Battle/></Difficulty></Story></Levels>', "invalid_raw_story_id"),
            (b'<Levels><Story id="1"/></Levels>', "story_without_direct_difficulty"),
            (b'<Levels><Story id="1"><Difficulty/></Story></Levels>', "nonunique_direct_battle"),
            (b'<Levels><Story id="1"><Difficulty><Wrapper><Battle/></Wrapper></Difficulty></Story></Levels>', "nonunique_direct_battle"),
            (b'<Levels><Story id="1"><Difficulty><Battle/><Battle/></Difficulty></Story></Levels>', "nonunique_direct_battle"),
            (b'<Levels><Story id="1"><Difficulty><Battle/></Difficulty></Story><Story id="1"><Difficulty><Battle/></Difficulty></Story></Levels>', "duplicate_story_id"),
        ]
        for raw, code in invalid:
            root, positions = binder._parse_positions(raw)
            self.assert_code(code, lambda: binder._index_ordinary_root(root, positions))
        raw = b'<Levels><Wrapper><Story id="99"/></Wrapper><Story id="7"><Difficulty level="999"><Battle/></Difficulty></Story></Levels>'
        root, positions = binder._parse_positions(raw)
        indexed = binder._index_ordinary_root(root, positions)
        self.assertEqual(list(indexed), [7])
        self.assertEqual(indexed[7][0]["encounter_id"], "encounter:LevelInfo:/Levels[1]/Story[1]/Difficulty[1]/Battle[1]")
        self.assert_code("missing_original_xml_location", lambda: binder._index_ordinary_root(root, {}))

    def test_xml_span_quotes_crlf_and_invalid_inputs(self):
        raw = b'<?xml version="1.0"?><Levels>\r\n<Story id="1" label="a&gt;b"><Difficulty><Battle x="&gt;"/></Difficulty></Story></Levels>'
        root, positions = binder._parse_positions(raw)
        row = binder._index_ordinary_root(root, positions)[1][0]
        self.assertEqual(row["nodes"]["story"]["position"]["line_1based"], 2)
        self.assertEqual(row["raw"]["story_attributes"]["label"], "a>b")
        for value, code in [("<Levels/>", "invalid_xml_bytes"), (b'\xff', "invalid_xml"),
                            (b'<Levels>', "invalid_xml"),
                            (b'<!DOCTYPE Levels><Levels/>', "unsupported_xml_declaration"),
                            (b'<!DOCTYPE Levels [<!ENTITY x "a">]><Levels/>', "unsupported_xml_declaration")]:
            self.assert_code(code, lambda: binder._parse_positions(value))


if __name__ == "__main__":
    unittest.main(verbosity=2)
