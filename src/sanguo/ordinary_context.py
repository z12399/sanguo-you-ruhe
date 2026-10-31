"""Pure, source-frozen ordinary request context -> configuration identity model.

This is not a request codec or a runtime Card producer.  Only two audited XML
snapshots are admitted.  Nothing from native execution or a device is imported.
"""

from collections import Counter
from copy import deepcopy
import hashlib
import inspect
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET
from xml.parsers import expat

from sanguo.game_catalog import GameCatalog


SOURCE_SHA256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
MEMBER = "assets/config/LevelInfo.xml"
CATALOG_SHA256 = "f735306c5804f2f34438b2a918fdd9c98ccac4e34a9eb9e63b05db230b6f3019"
STATIC_RECEIPT = "evidence/native-legacy-encounter-producer-static-0433-20261031.json"
STATIC_RECEIPT_SHA256 = "a35268364b7ea1e2a2f6fdf0aef6344877fb89888b30075ad3d98e0d6735116e"
LIBRARY_SHA256 = "31ee9c660dfabc1e324d89e23dcdbf4e2c4cb44eb49e5c0cd6c2079c2c0a1e4a"
SNAPSHOTS = {
    "packaged_0433": {
        "manifest": "evidence/client-resources/game-google-0.43.3/manifest.json",
        "manifest_sha256": "dabf62aba1d18d846e2fd044f6201a155f238201ec3d21fca8132def3032b149",
        "xml": "evidence/client-resources/game-google-0.43.3/assets/config/LevelInfo.xml",
        "xml_bytes": 500820,
        "xml_sha256": "d65875d92139d286201dc2b753cf1def068852108d4c55b9617d711a97c6fe8a",
    },
    "runtime_cache_20261031": {
        "manifest": "evidence/client-resources/runtime-cache-google-20261031/manifest.json",
        "manifest_sha256": "ab00122a0cd62afd6d3d4a5c3010a95b12029d46fd210cbca15d063ab94abfaf",
        "xml": "evidence/client-resources/runtime-cache-google-20261031/assets/config/LevelInfo.xml",
        "xml_bytes": 500844,
        "xml_sha256": "a69fc772b0ad10b3aebef586ba21eefb8d836e90efa1b343ffcdaaf3f63ad8a0",
    },
}


class OrdinaryContextError(ValueError):
    """A stable failure code; no best-effort context substitution."""


def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _fail(code):
    raise OrdinaryContextError(code)


def _integer(value, field, minimum, maximum):
    if type(value) is not int or not minimum <= value <= maximum:
        _fail("invalid_" + field)
    return value


def _raw_id(value):
    # Deliberately narrower than tinyxml2's general IntAttribute conversion.
    # This audited-source binder rejects other spellings, not normalizes them.
    if not isinstance(value, str) or re.fullmatch(r"0|-?[1-9][0-9]*", value) is None:
        _fail("noncanonical_story_id")
    return _integer(int(value), "raw_story_id", -(1 << 31), (1 << 31) - 1)


def _raw_node(node):
    result = {"tag": node.tag, "attributes": dict(node.attrib)}
    if node.text and node.text.strip():
        result["text"] = node.text
    if len(node):
        result["children"] = [_raw_node(child) for child in node]
    return result


def _tag_end(raw, start):
    quote = None
    for index in range(start, len(raw)):
        value = raw[index]
        if quote is not None:
            if value == quote:
                quote = None
        elif value in (ord('"'), ord("'")):
            quote = value
        elif value == ord(">"):
            return index + 1
    _fail("invalid_xml_tag_span")


def _parse_positions(raw):
    """Original-byte locations; XPath counters match GameCatalog._walk.

    Expat byte offsets point into the original CRLF UTF-8 file, not a rewritten
    ET serialization.  End offsets are exclusive and include the closing tag.
    """
    if not isinstance(raw, bytes):
        _fail("invalid_xml_bytes")
    try:
        text = raw.decode("utf-8-sig")
        if "<!DOCTYPE" in text.upper() or "<!ENTITY" in text.upper():
            _fail("unsupported_xml_declaration")
        root = ET.fromstring(raw)
        parser = expat.ParserCreate()
        stack, positions = [], {}

        def start(name, attributes):
            if stack:
                stack[-1]["children"][name] += 1
                path = stack[-1]["path"] + f"/{name}[{stack[-1]['children'][name]}]"
            else:
                path = f"/{name}[1]"
            offset = parser.CurrentByteIndex
            end = _tag_end(raw, offset)
            stack.append({"path": path, "children": Counter(), "start_byte": offset,
                          "start_tag_end_byte": end, "line_1based": parser.CurrentLineNumber,
                          "column_0based": parser.CurrentColumnNumber,
                          "self_closing": raw[offset:end].rstrip().endswith(b"/>")})

        def end(name):
            item = stack.pop()
            stop = item["start_tag_end_byte"] if item["self_closing"] else _tag_end(raw, parser.CurrentByteIndex)
            positions[item["path"]] = {key: item[key] for key in (
                "start_byte", "start_tag_end_byte", "line_1based", "column_0based")}
            positions[item["path"]].update(end_byte_exclusive=stop,
                fragment_sha256=_sha(raw[item["start_byte"]:stop]))

        parser.StartElementHandler, parser.EndElementHandler = start, end
        parser.Parse(raw, True)
        return root, positions
    except (UnicodeError, ET.ParseError, expat.ExpatError, IndexError):
        _fail("invalid_xml")


def _index_ordinary_root(root, positions):
    """Pure structural validator, also used for bounded malformed fixtures.

    Only root-direct Story and direct Difficulty/Battle siblings are indexed.
    Missing/duplicate Battle is rejected rather than taking the first node.
    No parser rule here authorizes arbitrary new manifests in the public API.
    """
    if root.tag != "Levels":
        _fail("unexpected_levelinfo_root")
    result = {}
    story_count = 0
    for story in root:
        if story.tag != "Story":
            continue
        story_count += 1
        story_id = _raw_id(story.get("id"))
        if story_id in result:
            _fail("duplicate_story_id")
        story_path = f"/Levels[1]/Story[{story_count}]"
        rows = []
        for difficulty in story:
            if difficulty.tag != "Difficulty":
                continue
            index = len(rows)
            difficulty_path = story_path + f"/Difficulty[{index + 1}]"
            battles = [node for node in difficulty if node.tag == "Battle"]
            if len(battles) != 1:
                _fail("nonunique_direct_battle")
            battle_path = difficulty_path + "/Battle[1]"
            paths = {"story": story_path, "difficulty": difficulty_path, "battle": battle_path}
            if any(path not in positions for path in paths.values()):
                _fail("missing_original_xml_location")
            rows.append({"story_id": story_id, "difficulty_index": index,
                "encounter_id": f"encounter:LevelInfo:{battle_path}",
                "source": {"member": MEMBER, "node_path": battle_path},
                "nodes": {name: {"member": MEMBER, "node_path": path,
                                  "position": deepcopy(positions[path])}
                          for name, path in paths.items()},
                "raw": {"root_attributes": dict(root.attrib),
                        "story_attributes": dict(story.attrib),
                        "difficulty": _raw_node(difficulty),
                        "battle": _raw_node(battles[0])}})
        if not rows:
            _fail("story_without_direct_difficulty")
        result[story_id] = rows
    if not result:
        _fail("no_root_direct_story")
    return result


def _checked_read(repo, path, expected_sha, expected_bytes=None):
    file = (repo / path).resolve()
    if not file.is_relative_to(repo):
        _fail("source_outside_repository")
    try:
        raw = file.read_bytes()
    except OSError:
        _fail("missing_source_file")
    if _sha(raw) != expected_sha or (expected_bytes is not None and len(raw) != expected_bytes):
        _fail("frozen_source_mismatch")
    return raw


class OrdinaryContextBinder:
    """Snapshot-bound identity lookup; a successful bind cannot execute a fight.

    Constructor captures independent verified source bytes.  Later bind calls
    use that captured snapshot and do not claim the files remain live/current.
    """

    def __init__(self, catalog, *, snapshot):
        if type(catalog) is not GameCatalog:
            _fail("verified_game_catalog_required")
        if type(snapshot) is not str or snapshot not in SNAPSHOTS:
            _fail("unsupported_snapshot")
        spec = deepcopy(SNAPSHOTS[snapshot])
        repo = catalog.repo.resolve()
        if catalog.manifest_path.resolve() != (repo / spec["manifest"]).resolve():
            _fail("catalog_snapshot_path_mismatch")
        catalog_file = Path(inspect.getfile(GameCatalog)).resolve()
        if _sha(catalog_file.read_bytes()) != CATALOG_SHA256:
            _fail("unaudited_game_catalog_source")
        manifest_raw = _checked_read(repo, spec["manifest"], spec["manifest_sha256"])
        manifest = json.loads(manifest_raw.decode("utf-8"))
        if catalog.provenance.get("manifest_sha256") != spec["manifest_sha256"]:
            _fail("catalog_manifest_provenance_mismatch")
        matches = [row for row in manifest["members"] if row.get("member") == MEMBER]
        expected_member = {"path": spec["xml"], "bytes": spec["xml_bytes"], "sha256": spec["xml_sha256"]}
        if len(matches) != 1 or any(matches[0].get(key) != value for key, value in expected_member.items()):
            _fail("manifest_levelinfo_binding_mismatch")
        source = catalog.sources.get(MEMBER, {})
        if any(source.get(key) != value for key, value in expected_member.items()):
            _fail("catalog_levelinfo_binding_mismatch")
        xml_raw = _checked_read(repo, spec["xml"], spec["xml_sha256"], spec["xml_bytes"])
        static_raw = _checked_read(repo, STATIC_RECEIPT, STATIC_RECEIPT_SHA256)
        static = json.loads(static_raw.decode("utf-8"))
        if static.get("library", {}).get("sha256") != LIBRARY_SHA256:
            _fail("native_semantic_evidence_scope_mismatch")
        root, positions = _parse_positions(xml_raw)
        rows = _index_ordinary_root(root, positions)
        for items in rows.values():
            for row in items:
                existing = catalog.encounters.get(row["encounter_id"])
                if (not isinstance(existing, dict) or existing.get("id") != row["encounter_id"]
                        or existing.get("source") != row["source"]
                        or existing.get("battle_attributes") != row["raw"]["battle"]["attributes"]):
                    _fail("catalog_encounter_identity_mismatch")
        self._rows, self._snapshot = rows, snapshot
        self._provenance = {"snapshot": snapshot, "manifest": {
            "path": spec["manifest"], "bytes": len(manifest_raw), "sha256": spec["manifest_sha256"]},
            "original_xml": {"member": MEMBER, **expected_member},
            "scope": deepcopy(manifest["scope"]),
            "game_catalog_source_sha256": CATALOG_SHA256,
            "ordinary_context_source_sha256": SOURCE_SHA256,
            "native_semantic_evidence": {"path": STATIC_RECEIPT, "bytes": len(static_raw),
                "sha256": STATIC_RECEIPT_SHA256, "library_sha256": LIBRARY_SHA256},
            "source_capture": "verified original bytes captured at constructor; bind is not a live-file freshness check"}

    def contexts(self):
        return [{key: row[key] for key in ("story_id", "difficulty_index", "encounter_id")}
                for rows in self._rows.values() for row in rows]

    def summary(self):
        return {"snapshot": self._snapshot, "root_direct_stories": len(self._rows),
                "ordinary_contexts": sum(map(len, self._rows.values())),
                "difficulty_count_distribution": {str(count): amount for count, amount in
                    sorted(Counter(map(len, self._rows.values())).items())},
                "provenance": deepcopy(self._provenance), "execution_ready": False}

    def bind(self, *, route, story_id, difficulty_index, opaque_u16):
        _integer(route, "route", -(1 << 31), (1 << 31) - 1)
        if route != 0:
            _fail("route_not_ordinary_zero")
        _integer(story_id, "story_id", -(1 << 31), (1 << 31) - 1)
        _integer(difficulty_index, "difficulty_index", 0, (1 << 31) - 1)
        _integer(opaque_u16, "opaque_u16", 0, 65535)
        if story_id not in self._rows:
            _fail("unknown_root_direct_story_id")
        if difficulty_index >= len(self._rows[story_id]):
            _fail("difficulty_index_out_of_range")
        result = deepcopy(self._rows[story_id][difficulty_index])
        result.update(kind="ordinary_request_context_source_identity", status="identity_bound_only",
            request_context={"route": route, "story_id": story_id,
                             "difficulty_index": difficulty_index, "opaque_u16": opaque_u16},
            provenance=deepcopy(self._provenance), runtime_cards_generated=False,
            execution_ready=False, server_producer_verified=False,
            unknowns=["request+20 semantic meaning", "request/response same-session association",
                      "server or other actual XML-to-Card producer", "runtime rune and other full Card fields",
                      "Card construction random-return sequence", "authoritative response RNG tape/seed",
                      "mode/account legality and current server applicability"])
        return result
