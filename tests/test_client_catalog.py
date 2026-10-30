"""Artificial XML fixtures only; no game values are asserted as current rules."""

import contextlib
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest

from sanguo.client_catalog import CatalogError, ClientCatalog, FILES, main


CARDS = '''<?xml version="1.0" encoding="UTF-8"?>
<CardRoot extra="preserved">
<!-- an original comment -->
<Card ID="007" Name="同名將" AT="0123" APL="7" cost="09" desc="原文{cg color='123'}文字{/cg}">
<Skills_1 custom="do-not-interpret"><Skill ID="1"/><Skill ID="2"/></Skills_1>
<Skills_5><Skill ID="2"/></Skills_5><Other Flag="unknown">原始子節點</Other>
</Card>
<Card ID="99" Name="同名將"><Skills_2><Skill ID="3"/></Skills_2></Card>
</CardRoot>'''
SKILLS = '''<SkillRoot>
<Skill ID="1" Name="人工技能1" Description="造成{cg color='123'}12{/cg}點"><param1 Value="12"/><param1 Value="34"/></Skill>
<Skill ID="2" Name="人工技能2" Description="第二等級"><param1 Value="24"/></Skill>
<Skill ID="3" Name="另一技能" Description="原始描述"/>
</SkillRoot>'''


def fixture(root, cards=CARDS, skills=SKILLS):
    for resource, relative in FILES.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        content = cards if resource == "cards" else skills if resource == "skills" else '<Root key="root"><Child Name="人工文字">原始內文</Child></Root>'
        path.write_text(content, encoding="utf-8")


def snapshot_manifest(root):
    payload = {
        "schema_version": "1.0",
        "kind": "packaged_client_resource_snapshot",
        "status": "packaged_not_live",
        "acquired_at": "2026-10-30T12:00:00+08:00",
        "metadata": {"origin": "operator_declared", "package": "org.example.fixture",
                     "release": "fixture-1", "version_code": "7"},
        "members": [],
    }
    for relative in FILES.values():
        data = (root / relative).read_bytes()
        payload["members"].append({"member": relative, "bytes": len(data),
                                   "sha256": hashlib.sha256(data).hexdigest()})
    path = root / "manifest.json"
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return payload


class ClientCatalogTests(unittest.TestCase):
    def test_summary_records_are_not_independent_skills_or_release_order(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture(root)
            result = ClientCatalog(root, "org.example.fixture", "fixture-1", "7").summary()
            self.assertEqual(result["counts"]["card_records"], 2)
            self.assertEqual(result["counts"]["skill_records_including_levels_and_variants"], 3)
            self.assertIsNone(result["independent_skill_count"])
            self.assertEqual(result["latest_ten_generals"], {"status": "Unknown", "value": None})
            self.assertIsNone(result["scope"]["server_rules_release"])
            self.assertEqual(result["scope"]["release"], "fixture-1")
            self.assertFalse(result["snapshot_manifest_verified"])
            self.assertFalse(result["snapshot_manifest"]["present"])
            self.assertEqual(result["files"]["cards"]["sha256"], hashlib.sha256((root / FILES["cards"]).read_bytes()).hexdigest())

    def test_card_keeps_numeric_strings_original_fields_and_grouped_links(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture(Path(directory))
            result = ClientCatalog(directory).lookup("cards", "007")
            record = result["records"][0]
            attributes = record["node"]["attributes"]
            self.assertEqual(attributes["AT"], "0123")
            self.assertEqual(attributes["APL"], "7")
            self.assertEqual(attributes["cost"], "09")
            self.assertNotIn("attack", attributes)
            self.assertEqual(attributes["desc"], "原文{cg color='123'}文字{/cg}")
            self.assertEqual(record["display_attributes"]["desc"], "原文文字")
            groups = record["skill_groups"]
            self.assertEqual([group["xml_tag"] for group in groups], ["Skills_1", "Skills_5"])
            self.assertEqual(groups[0]["attributes"], {"custom": "do-not-interpret"})
            self.assertEqual([ref["client_id"] for ref in groups[0]["references"]], ["1", "2"])
            self.assertEqual(groups[0]["references"][0]["matches"][0]["node"]["children"][1]["attributes"]["Value"], "34")
            self.assertEqual(record["node"]["children"][-1]["text"], "原始子節點")
            self.assertFalse(ClientCatalog(directory).lookup("cards", "7")["found"])

    def test_same_name_cards_remain_separate_and_search_is_bounded(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture(Path(directory))
            catalog = ClientCatalog(directory)
            result = catalog.search("同名將", resource="cards", limit=1)
            self.assertEqual(result["total_matches"], 2)
            self.assertEqual(result["returned"], 1)
            self.assertTrue(result["truncated"])
            self.assertEqual(catalog.search("同名將", resource="cards")["matches"][1]["client_id"], "99")
            self.assertTrue(catalog.search("造成12點", resource="skills")["matches"])

    def test_duplicate_definitions_remain_visible_and_references_are_ambiguous(self):
        duplicate = SKILLS.replace('</SkillRoot>', '<Skill ID="1" Name="重複記錄"/></SkillRoot>')
        with tempfile.TemporaryDirectory() as directory:
            fixture(Path(directory), skills=duplicate)
            catalog = ClientCatalog(directory)
            result = catalog.lookup("skills", "1")
            self.assertEqual(len(result["records"]), 2)
            self.assertTrue(result["ambiguous"])
            self.assertIn("duplicate_id", [item["code"] for item in result["diagnostics"]])
            linked = catalog.lookup("cards", "007")["records"][0]["skill_groups"][0]["references"][0]
            self.assertEqual(linked["status"], "ambiguous")
            self.assertEqual(len(linked["matches"]), 2)

    def test_duplicate_card_id_does_not_overwrite_either_record(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture(Path(directory), cards=CARDS.replace('ID="99"', 'ID="007"'))
            result = ClientCatalog(directory).lookup("cards", "007")
            self.assertEqual(len(result["records"]), 2)
            self.assertTrue(result["ambiguous"])

    def test_missing_skill_reference_is_reported_and_preserved(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture(Path(directory), skills=SKILLS.replace('ID="2"', 'ID="500"'))
            result = ClientCatalog(directory).lookup("cards", "007")
            missing = [item for item in result["diagnostics"] if item["code"] == "skill_reference_missing"]
            self.assertEqual(len(missing), 2)
            self.assertEqual(missing[0]["skill_id"], "2")
            self.assertEqual(result["records"][0]["skill_groups"][0]["references"][1]["status"], "missing")

    def test_whitespace_reference_reports_candidate_without_changing_original_id(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture(Path(directory), cards=CARDS.replace('Skill ID="2"', 'Skill ID=" 2"'))
            result = ClientCatalog(directory).lookup("cards", "007")
            reference = result["records"][0]["skill_groups"][0]["references"][1]
            self.assertEqual(reference["client_id"], " 2")
            self.assertEqual(reference["status"], "missing")
            warning = next(row for row in result["diagnostics"] if row["code"] == "skill_reference_missing")
            self.assertEqual(warning["whitespace_trimmed_candidate"], "2")
            self.assertFalse(warning["candidate_applied"])

    def test_bad_xml_reports_resource_hash_and_incomplete_status(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture(Path(directory), skills="<SkillRoot><broken></SkillRoot>")
            result = ClientCatalog(directory).summary()
            self.assertEqual(result["status"], "incomplete")
            self.assertFalse(result["files"]["skills"]["parsed"])
            self.assertIn("invalid_xml", [item["code"] for item in result["diagnostics"]])
            self.assertIsNotNone(result["files"]["skills"]["sha256"])

    def test_missing_resource_is_never_silently_accepted_as_empty(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture(Path(directory))
            (Path(directory) / FILES["help"]).unlink()
            result = ClientCatalog(directory).summary()
            self.assertEqual(result["status"], "incomplete")
            self.assertTrue(any(row["code"] == "resource_unreadable" and row["resource"] == "help" for row in result["diagnostics"]))

    def test_dtd_is_rejected_without_entity_expansion(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture(Path(directory), skills='<!DOCTYPE a [<!ENTITY data "expanded">]><SkillRoot>&data;</SkillRoot>')
            result = ClientCatalog(directory).summary()
            self.assertEqual(result["status"], "incomplete")
            self.assertFalse(result["files"]["skills"]["parsed"])

    def test_export_keeps_full_tree_comments_and_refuses_overwrite_or_other_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture(root)
            catalog = ClientCatalog(root)
            output_root = root / "outputs"
            destination = output_root / "derived.json"
            result = catalog.export(destination, output_root=output_root)
            binary = destination.read_bytes()
            self.assertFalse(binary.startswith(b"\xef\xbb\xbf"))
            payload = json.loads(binary)
            self.assertEqual(payload["documents"]["cards"]["attributes"], {"extra": "preserved"})
            self.assertEqual(payload["documents"]["cards"]["children"][0]["tag"], "#comment")
            self.assertEqual(payload["documents"]["cards"]["children"][0]["text"], " an original comment ")
            self.assertTrue(payload["exported_at"].endswith("+08:00"))
            self.assertEqual(result["sha256"], hashlib.sha256(binary).hexdigest())
            with self.assertRaisesRegex(CatalogError, "拒絕覆寫"):
                catalog.export(destination, output_root=output_root)
            self.assertEqual(destination.read_bytes(), binary)
            with self.assertRaises(CatalogError):
                catalog.export(root / "data" / "forbidden.json", output_root=output_root)
            self.assertFalse((root / "data").exists())

    def test_rog_help_and_text_are_searchable_without_becoming_rules(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture(Path(directory))
            catalog = ClientCatalog(directory)
            for resource in ("rog", "help", "text", "text_t", "runes", "inscriptions", "strategies"):
                with self.subTest(resource=resource):
                    result = catalog.search("人工文字", resource=resource)
                    self.assertEqual(result["total_matches"], 1)
                    self.assertEqual(result["matches"][0]["node"]["attributes"]["Name"], "人工文字")
                    self.assertIsNone(result["scope"]["server_rules_release"])

    def test_cli_bad_resource_prints_structured_report_and_returns_two(self):
        with tempfile.TemporaryDirectory() as directory, contextlib.redirect_stdout(io.StringIO()) as output:
            fixture(Path(directory), skills="bad XML")
            code = main(["--resources", directory, "summary"])
        self.assertEqual(code, 2)
        self.assertEqual(json.loads(output.getvalue())["status"], "incomplete")

    def test_valid_snapshot_supplies_version_and_reports_manifest_hash_and_nine_matches(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture(root)
            snapshot_manifest(root)
            result = ClientCatalog(root).lookup("cards", "007")
            self.assertTrue(result["snapshot_manifest_verified"])
            self.assertEqual(result["scope"]["package"], "org.example.fixture")
            self.assertEqual(result["scope"]["release"], "fixture-1")
            self.assertEqual(result["scope"]["version_code"], "7")
            self.assertEqual(result["scope"]["metadata_origin"], "snapshot_manifest_operator_declared")
            self.assertIsNone(result["scope"]["server_rules_release"])
            snapshot = result["snapshot_manifest"]
            self.assertEqual(snapshot["sha256"], hashlib.sha256((root / "manifest.json").read_bytes()).hexdigest())
            self.assertEqual(len(snapshot["resource_results"]), 9)
            self.assertTrue(all(item["size_matches"] and item["sha256_matches"] for item in snapshot["resource_results"]))
            self.assertFalse(snapshot["container_apk_reverified"])
            self.assertFalse(snapshot["server_rules_verified"])
            self.assertTrue(result["found"])

    def test_same_size_xml_tampering_blocks_all_queries_and_export(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture(root)
            snapshot_manifest(root)
            target = root / FILES["cards"]
            target.write_bytes(target.read_bytes().replace(b'AT="0123"', b'AT="0124"'))
            catalog = ClientCatalog(root)
            summary = catalog.summary()
            self.assertEqual(summary["status"], "incomplete")
            self.assertFalse(summary["snapshot_manifest_verified"])
            compared = next(item for item in summary["snapshot_manifest"]["resource_results"] if item["member"] == FILES["cards"])
            self.assertTrue(compared["size_matches"])
            self.assertFalse(compared["sha256_matches"])
            search = catalog.search("同名將")
            self.assertTrue(search["query_blocked"])
            self.assertIsNone(search["total_matches"])
            self.assertEqual(search["matches"], [])
            for resource, identity in (("cards", "007"), ("skills", "1")):
                result = catalog.lookup(resource, identity)
                self.assertTrue(result["query_blocked"])
                self.assertIsNone(result["found"])
                self.assertEqual(result["records"], [])
            output = root / "outputs" / "blocked.json"
            self.assertTrue(catalog.export(output, output_root=root / "outputs")["query_blocked"])
            self.assertFalse(output.exists())

    def test_cli_metadata_conflicts_are_errors_without_overriding_either_identity(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture(root)
            snapshot_manifest(root)
            for key, value in (("package", "org.example.other"), ("release", "wrong-release"), ("version_code", "999")):
                with self.subTest(field=key):
                    result = ClientCatalog(root, **{key: value}).lookup("cards", "007")
                    self.assertEqual(result["status"], "incomplete")
                    self.assertFalse(result["snapshot_manifest_verified"])
                    self.assertEqual(result["scope"][key], value)
                    self.assertTrue(result["query_blocked"])
                    conflict = next(row for row in result["diagnostics"] if row["code"] == "snapshot_metadata_conflict")
                    self.assertEqual(conflict["cli_value"], value)
                    self.assertEqual(conflict["field"], key)

    def test_manifest_missing_or_duplicate_member_does_not_verify(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture(root)
            manifest = snapshot_manifest(root)
            manifest["members"][-1] = dict(manifest["members"][0])
            (root / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            result = ClientCatalog(root).summary()
            self.assertFalse(result["snapshot_manifest_verified"])
            self.assertEqual(result["status"], "incomplete")
            codes = [row["code"] for row in result["diagnostics"]]
            self.assertIn("snapshot_manifest_member_duplicate", codes)
            self.assertIn("snapshot_manifest_member_invalid_or_missing", codes)

    def test_bad_manifest_cannot_fall_back_to_unbound_external_xml(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture(root)
            (root / "manifest.json").write_text("not JSON", encoding="utf-8")
            result = ClientCatalog(root).search("同名將")
            self.assertEqual(result["status"], "incomplete")
            self.assertTrue(result["snapshot_manifest"]["present"])
            self.assertTrue(result["query_blocked"])
            self.assertFalse(result["snapshot_manifest_verified"])

    def test_cli_tampered_snapshot_returns_two_and_keeps_verification_details(self):
        with tempfile.TemporaryDirectory() as directory, contextlib.redirect_stdout(io.StringIO()) as output:
            root = Path(directory)
            fixture(root)
            snapshot_manifest(root)
            target = root / FILES["help"]
            target.write_bytes(target.read_bytes() + b"\n")
            code = main(["--resources", str(root), "search", "同名將"])
        result = json.loads(output.getvalue())
        self.assertEqual(code, 2)
        self.assertTrue(result["query_blocked"])
        self.assertIsNotNone(result["snapshot_manifest"]["sha256"])
        self.assertEqual(len(result["snapshot_manifest"]["resource_results"]), 9)

    def test_matching_explicit_identity_and_export_preserve_snapshot_binding(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture(root)
            snapshot_manifest(root)
            catalog = ClientCatalog(root, "org.example.fixture", "fixture-1", "7")
            output = root / "outputs" / "verified.json"
            receipt = catalog.export(output, output_root=root / "outputs")
            exported = json.loads(output.read_text(encoding="utf-8"))
            self.assertTrue(receipt["snapshot_manifest_verified"])
            self.assertTrue(exported["snapshot_manifest_verified"])
            self.assertEqual(exported["snapshot_manifest"]["cli_fields_confirmed"], ["package", "release", "version_code"])
            self.assertEqual(exported["scope"]["metadata_origin"], "snapshot_manifest_operator_declared")


if __name__ == "__main__":
    unittest.main()
