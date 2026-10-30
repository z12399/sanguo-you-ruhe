"""Query version-bounded XML resources without promoting them to server rules."""

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET


FILES = {
    "cards": "assets/config/CardBaseInfo.xml",
    "skills": "assets/config/CardSkill.xml",
    "inscriptions": "assets/config/Inscription.xml",
    "runes": "assets/config/Rune.xml",
    "strategies": "assets/config/Strategy.xml",
    "rog": "assets/config/RogInfo.xml",
    "help": "assets/fonts/help.xml",
    "text": "assets/fonts/TextStrings.xml",
    "text_t": "assets/fonts/TextStringsT.xml",
}
LIMITATIONS = [
    "僅描述所列 SHA-256 的客戶端 XML；不代表現行伺服器配置或實戰結算已驗證。",
    "Skill 記錄包含等級或變體，記錄筆數不等於獨立技能數。",
    "Skills_1 等分組名稱按原 XML 保留，尚不解讀為星級。",
    "AT、APL、cost 等屬性保持原鍵名及字串值，未驗證語義不自行翻譯。",
    "同名卡不合併；ID 大小不代表推出日期，最新十張順序仍未知。",
    "RogInfo、help 與文字表僅是客戶端原節點或文字，不升格為現行模式規則。",
]
COLOR_MARKUP = re.compile(r"\{cg\b[^{}]*\}|\{/cg\}", re.IGNORECASE)
DISPLAY_KEYS = {"name", "description", "desc", "text", "string", "title"}


class CatalogError(Exception):
    pass


def display_text(value):
    """Remove only known color wrappers; preserve the original separately."""
    return COLOR_MARKUP.sub("", value)


def tag_name(element):
    if element.tag is ET.Comment:
        return "#comment"
    if element.tag is ET.ProcessingInstruction:
        return "#processing-instruction"
    return element.tag


def raw_node(element):
    return {
        "tag": tag_name(element),
        "attributes": dict(element.attrib),
        "text": element.text,
        "tail": element.tail,
        "children": [raw_node(child) for child in element],
    }


def walk(element, path=None):
    path = path or f"/{tag_name(element)}[1]"
    yield path, element
    counts = Counter()
    for child in element:
        tag = tag_name(child)
        counts[tag] += 1
        yield from walk(child, f"{path}/{tag}[{counts[tag]}]")


class ClientCatalog:
    def __init__(self, resources, package=None, release=None, version_code=None):
        self.resources = Path(resources).expanduser().resolve()
        self.scope = {
            "platform": "android_client_assets",
            "package": package,
            "release": release,
            "version_code": version_code,
            "metadata_origin": "operator_declared",
            "channel": None,
            "server": None,
            "server_rules_release": None,
        }
        self.documents = {}
        self.sources = {}
        self.diagnostics = []
        self.snapshot_manifest = {
            "present": False,
            "verified": False,
            "sha256": None,
            "verification_scope": "nine_local_resources_against_manifest_only",
            "resource_results": [],
            "container_apk_reverified": False,
            "server_rules_verified": False,
        }
        self.indexes = {"cards": defaultdict(list), "skills": defaultdict(list)}
        for resource, relative in FILES.items():
            self._load(resource, relative)
        self._verify_snapshot_manifest()
        self._check_card_references()

    def report(self, code, resource, severity="warning", **details):
        self.diagnostics.append({"code": code, "severity": severity, "resource": resource, **details})

    def _verify_snapshot_manifest(self):
        path = self.resources / "manifest.json"
        if not path.exists() and not path.is_symlink():
            return
        self.snapshot_manifest["present"] = True
        if path.is_symlink():
            self.report("snapshot_manifest_symlink", "manifest", "error")
            return
        try:
            data = path.read_bytes()
            self.snapshot_manifest["sha256"] = hashlib.sha256(data).hexdigest()
            manifest = json.loads(data.decode("utf-8-sig"))
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            self.report("snapshot_manifest_unreadable", "manifest", "error", detail=str(exc))
            return
        if (not isinstance(manifest, dict) or manifest.get("schema_version") != "1.0"
                or manifest.get("kind") != "packaged_client_resource_snapshot"
                or manifest.get("status") != "packaged_not_live"):
            self.report("snapshot_manifest_schema_invalid", "manifest", "error")
            return
        error_start = sum(item["severity"] == "error" for item in self.diagnostics)
        self.snapshot_manifest["snapshot_status"] = manifest["status"]
        self.snapshot_manifest["acquired_at"] = manifest.get("acquired_at")
        descriptors = manifest.get("members")
        if not isinstance(descriptors, list):
            self.report("snapshot_manifest_members_invalid", "manifest", "error")
            return
        by_path = {}
        allowed_paths = set(FILES.values())
        for item in descriptors:
            if (not isinstance(item, dict) or not isinstance(item.get("member"), str)
                    or item["member"] not in allowed_paths):
                self.report("snapshot_manifest_member_unexpected", "manifest", "error")
                continue
            member = item["member"]
            if member in by_path:
                self.report("snapshot_manifest_member_duplicate", "manifest", "error", member=member)
                continue
            by_path[member] = item
        for resource, relative in FILES.items():
            item = by_path.get(relative)
            actual = self.sources.get(resource)
            descriptor_valid = (item is not None and type(item.get("bytes")) is int and item["bytes"] >= 0
                                and isinstance(item.get("sha256"), str)
                                and re.fullmatch(r"[0-9a-fA-F]{64}", item["sha256"]) is not None)
            if not descriptor_valid:
                self.report("snapshot_manifest_member_invalid_or_missing", "manifest", "error", member=relative)
            size_matches = bool(descriptor_valid and actual and item["bytes"] == actual["bytes"])
            hash_matches = bool(descriptor_valid and actual and item["sha256"].lower() == actual["sha256"])
            comparison = {
                "member": relative,
                "expected_bytes": item.get("bytes") if item else None,
                "actual_bytes": actual["bytes"] if actual else None,
                "expected_sha256": item.get("sha256") if item else None,
                "actual_sha256": actual["sha256"] if actual else None,
                "size_matches": size_matches,
                "sha256_matches": hash_matches,
            }
            self.snapshot_manifest["resource_results"].append(comparison)
            if not size_matches or not hash_matches:
                self.report("snapshot_resource_mismatch", resource, "error", member=relative,
                            size_matches=size_matches, sha256_matches=hash_matches)
        metadata = manifest.get("metadata")
        if not isinstance(metadata, dict) or metadata.get("origin") != "operator_declared":
            self.report("snapshot_metadata_invalid", "manifest", "error")
        else:
            for key in ("package", "release", "version_code"):
                value = metadata.get(key)
                if not isinstance(value, str) or not value:
                    self.report("snapshot_metadata_invalid", "manifest", "error", field=key)
                elif self.scope[key] is not None and self.scope[key] != value:
                    self.report("snapshot_metadata_conflict", "manifest", "error", field=key,
                                cli_value=self.scope[key], manifest_value=value)
        errors_now = sum(item["severity"] == "error" for item in self.diagnostics)
        if errors_now == error_start:
            self.snapshot_manifest["verified"] = True
            self.snapshot_manifest["cli_fields_confirmed"] = [key for key in ("package", "release", "version_code")
                                                               if self.scope[key] is not None]
            for key in ("package", "release", "version_code"):
                self.scope[key] = metadata[key]
            self.scope["metadata_origin"] = "snapshot_manifest_operator_declared"

    def snapshot_blocks_queries(self):
        return self.snapshot_manifest["present"] and not self.snapshot_manifest["verified"]

    def blocked_result(self, **request):
        return self.envelope(query_blocked=True,
                             message="快照 manifest 或聲明身分驗證失敗；拒絕以此版本查詢或匯出內容。請查看 diagnostics。",
                             **request)

    def _load(self, resource, relative):
        path = self.resources / relative
        try:
            data = path.read_bytes()
        except OSError:
            self.report("resource_unreadable", resource, "error", path=relative)
            return
        self.sources[resource] = {"path": relative, "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}
        try:
            text = data.decode("utf-8-sig")
            if "<!DOCTYPE" in text.upper() or "<!ENTITY" in text.upper():
                raise CatalogError("DTD/entity declarations are unsupported")
            parser = ET.XMLParser(target=ET.TreeBuilder(insert_comments=True, insert_pis=True))
            root = ET.fromstring(text, parser=parser)
        except (UnicodeError, ET.ParseError, CatalogError) as exc:
            self.report("invalid_xml", resource, "error", path=relative, detail=str(exc))
            return
        self.documents[resource] = root
        self._check_sibling_ids(resource, root)
        if resource in self.indexes:
            expected = "Card" if resource == "cards" else "Skill"
            direct_children = set(root)
            for node_path, element in walk(root):
                if element.tag != expected or element not in direct_children:
                    continue
                client_id = element.get("ID")
                if client_id is None or client_id == "":
                    self.report("missing_definition_id", resource, "error", node_path=node_path)
                else:
                    self.indexes[resource][client_id].append((node_path, element))

    def _check_sibling_ids(self, resource, root):
        for parent_path, parent in walk(root):
            seen = defaultdict(list)
            counts = Counter()
            for element in parent:
                tag = tag_name(element)
                counts[tag] += 1
                for key in ("ID", "id", "key"):
                    if element.get(key) is not None:
                        seen[(tag, key, element.get(key))].append(f"{parent_path}/{tag}[{counts[tag]}]")
                        break
            for (tag, key, client_id), locations in seen.items():
                if len(locations) > 1:
                    self.report("duplicate_id", resource, "warning", tag=tag, id_attribute=key,
                                client_id=client_id, node_paths=locations,
                                note="同一父節點內重複，全部保留，不選擇其中一筆覆蓋。")

    def skill_groups(self, card, include_matches=True):
        groups = []
        for group in card:
            if not isinstance(group.tag, str) or not re.fullmatch(r"Skills(?:_.*)?", group.tag):
                continue
            references = []
            for reference in group.iter("Skill"):
                client_id = reference.get("ID")
                matches = self.indexes["skills"].get(client_id, [])
                item = {
                    "client_id": client_id,
                    "reference_node": raw_node(reference),
                    "status": "resolved" if len(matches) == 1 else "missing" if not matches else "ambiguous",
                    "match_count": len(matches),
                }
                if include_matches:
                    item["matches"] = [self.record("skills", path, node) for path, node in matches]
                references.append(item)
            groups.append({"xml_tag": group.tag, "attributes": dict(group.attrib), "references": references})
        return groups

    def _check_card_references(self):
        for definitions in self.indexes["cards"].values():
            for node_path, card in definitions:
                for group in self.skill_groups(card, include_matches=False):
                    for reference in group["references"]:
                        if reference["status"] != "resolved":
                            candidate = reference["client_id"].strip() if isinstance(reference["client_id"], str) else None
                            candidate_exists = bool(candidate and self.indexes["skills"].get(candidate))
                            self.report("skill_reference_" + reference["status"], "cards",
                                        node_path=node_path, card_id=card.get("ID"), group=group["xml_tag"],
                                        skill_id=reference["client_id"], match_count=reference["match_count"],
                                        whitespace_trimmed_candidate=candidate if candidate_exists else None,
                                        candidate_applied=False)

    def record(self, resource, path, element):
        return {
            "resource": resource,
            "node_path": path,
            "source": self.sources[resource],
            "client_id": next((element.get(key) for key in ("ID", "id", "key") if element.get(key) is not None), None),
            "display_attributes": {key: display_text(value) for key, value in element.attrib.items()
                                   if key.casefold() in DISPLAY_KEYS},
            "node": raw_node(element),
        }

    def envelope(self, **payload):
        errors = sum(item["severity"] == "error" for item in self.diagnostics)
        return {
            "schema_version": "1.0",
            "kind": "client_catalog_derived",
            "status": "incomplete" if errors else "loaded_with_diagnostics" if self.diagnostics else "loaded",
            "query_blocked": self.snapshot_blocks_queries(),
            "scope": self.scope,
            "snapshot_manifest_verified": self.snapshot_manifest["verified"],
            "snapshot_manifest": self.snapshot_manifest,
            "limitations": LIMITATIONS,
            "latest_ten_generals": {"status": "Unknown", "value": None},
            "diagnostics": self.diagnostics,
            **payload,
        }

    def summary(self):
        files = {}
        for resource, source in self.sources.items():
            root = self.documents.get(resource)
            files[resource] = {**source, "parsed": root is not None}
            if root is not None:
                files[resource]["root_tag"] = tag_name(root)
                files[resource]["tag_counts"] = dict(Counter(tag_name(node) for node in root.iter()))
        return self.envelope(
            files=files,
            counts={
                "card_records": sum(len(matches) for matches in self.indexes["cards"].values()),
                "skill_records_including_levels_and_variants": sum(len(matches) for matches in self.indexes["skills"].values()),
                "distinct_card_client_ids": len(self.indexes["cards"]),
                "distinct_skill_record_client_ids": len(self.indexes["skills"]),
            },
            independent_skill_count=None,
            diagnostic_counts=dict(Counter(item["code"] for item in self.diagnostics)),
        )

    def search(self, query, resource="all", limit=50):
        if not query:
            raise CatalogError("查詢文字不可空白。")
        if self.snapshot_blocks_queries():
            return self.blocked_result(query=query, resource=resource, total_matches=None,
                                       returned=0, truncated=False, matches=[])
        matches = []
        total = 0
        needle = query.casefold()
        for name, root in self.documents.items():
            if resource != "all" and name != resource:
                continue
            direct_children = set(root)
            for path, node in walk(root):
                if not isinstance(node.tag, str):
                    continue
                if name in self.indexes and node not in direct_children:
                    continue
                values = list(node.attrib.values()) + ([node.text] if node.text else [])
                if any(needle in display_text(value).casefold() for value in values):
                    total += 1
                    if len(matches) < limit:
                        matches.append(self.record(name, path, node))
        return self.envelope(query=query, resource=resource, total_matches=total, returned=len(matches),
                             truncated=total > len(matches), matches=matches)

    def lookup(self, resource, client_id):
        if self.snapshot_blocks_queries():
            return self.blocked_result(resource=resource, requested_client_id=client_id,
                                       found=None, ambiguous=None, records=[])
        records = []
        for path, element in self.indexes[resource].get(client_id, []):
            item = self.record(resource, path, element)
            if resource == "cards":
                item["skill_groups"] = self.skill_groups(element)
            records.append(item)
        return self.envelope(resource=resource, requested_client_id=client_id,
                             found=bool(records), ambiguous=len(records) > 1, records=records)

    def export(self, output, output_root=None):
        if self.snapshot_blocks_queries():
            return self.blocked_result(output=None, exported=False)
        destination = Path(output).expanduser().resolve()
        allowed = Path(output_root or Path.cwd() / "outputs").resolve()
        if not destination.is_relative_to(allowed) or destination.suffix.lower() != ".json":
            raise CatalogError("匯出只允許 outputs/ 內的新 .json 檔案。")
        if destination.exists():
            raise CatalogError("匯出檔已存在；拒絕覆寫。")
        payload = self.envelope(
            exported_at=datetime.now(timezone(timedelta(hours=8), "Asia/Taipei")).isoformat(timespec="seconds"),
            sources=self.sources,
            documents={name: raw_node(root) for name, root in self.documents.items()},
        )
        destination.parent.mkdir(parents=True, exist_ok=True)
        try:
            with destination.open("x", encoding="utf-8", newline="\n") as stream:
                json.dump(payload, stream, ensure_ascii=False, indent=2)
                stream.write("\n")
        except FileExistsError as exc:
            raise CatalogError("匯出檔已存在；拒絕覆寫。") from exc
        return self.envelope(output=str(destination), sha256=hashlib.sha256(destination.read_bytes()).hexdigest(),
                             bytes=destination.stat().st_size)


def positive_limit(value):
    try:
        number = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("limit 必須是正整數。") from exc
    if number < 1:
        raise argparse.ArgumentTypeError("limit 必須是正整數。")
    return number


def main(argv=None):
    parser = argparse.ArgumentParser(description="讀取指定版本的客戶端 XML，不改動正式 data/。")
    parser.add_argument("--resources", required=True, help="包含 assets/ 子目錄的資源根目錄。")
    parser.add_argument("--package", help="由 APK 另外核實的套件名；未知保留 null。")
    parser.add_argument("--release", help="由 APK 另外核實的 versionName；未知保留 null。")
    parser.add_argument("--version-code", help="由 APK 另外核實的 versionCode；按原值保留。")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("summary")
    search_parser = commands.add_parser("search")
    search_parser.add_argument("query")
    search_parser.add_argument("--resource", choices=["all", *FILES], default="all")
    search_parser.add_argument("--limit", type=positive_limit, default=50)
    for command in ("card", "skill"):
        commands.add_parser(command).add_argument("id")
    commands.add_parser("export").add_argument("--output", required=True)
    args = parser.parse_args(argv)
    try:
        catalog = ClientCatalog(args.resources, args.package, args.release, args.version_code)
        if args.command == "summary":
            result = catalog.summary()
        elif args.command == "search":
            result = catalog.search(args.query, args.resource, args.limit)
        elif args.command in {"card", "skill"}:
            result = catalog.lookup("cards" if args.command == "card" else "skills", args.id)
        else:
            result = catalog.export(args.output)
    except (CatalogError, OSError) as exc:
        print(json.dumps({"status": "error", "message": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 2 if result["status"] == "incomplete" else 0


if __name__ == "__main__":
    raise SystemExit(main())
