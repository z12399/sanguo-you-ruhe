"""Version-bounded, complete configuration templates and coverage ledger.

This module indexes parameters, not natural-language skill semantics.  It can
parameterize the package's base cards and stable skill vectors, but does not
claim that all skill effects or current server rules are executable.
"""

import argparse
from collections import Counter, defaultdict
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re
import struct
import xml.etree.ElementTree as ET
import zipfile


DEFAULT_MANIFEST = Path("evidence/client-resources/game-google-0.43.3/manifest.json")
DEFAULT_LEDGER = Path("models/game-catalog-0433.json")
RUNTIME_MANIFEST = Path("evidence/client-resources/runtime-cache-google-20261031/manifest.json")
RUNTIME_LEDGER = Path("models/game-catalog-runtime-20261031.json")
DEFAULT_NATIVE = Path("evidence/native-mechanics-0433-20261031.json")
DEFAULT_ORDER = Path("evidence/native-skill-order-0433-20261031.json")
DEFAULT_KEY_RESOLUTION = Path("evidence/native-config-key-resolution-0433-20261031.json")
GOOGLE_BASE_SHA256 = "082593ddbad19ac18487e4481742200d4281ed2a09c8f007db69775c4525aae4"
NATIVE_ID = "evidence:native-mechanics-google-0433-20261031"


class GameCatalogError(ValueError):
    pass


def _digest(data):
    return hashlib.sha256(data).hexdigest()


def _write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))


def _parse(data):
    text = data.decode("utf-8-sig")
    if "<!DOCTYPE" in text.upper() or "<!ENTITY" in text.upper():
        raise GameCatalogError("DTD/entity declarations are unsupported")
    return ET.fromstring(text)


def _node(node):
    result = {"tag": node.tag, "attributes": dict(node.attrib)}
    if node.text and node.text.strip():
        result["text"] = node.text
    if len(node):
        result["children"] = [_node(child) for child in node]
    return result


def _walk(node, path=None, ancestors=()):
    path = path or f"/{node.tag}[1]"
    yield node, path, ancestors
    counters = Counter()
    for child in node:
        counters[child.tag] += 1
        yield from _walk(child, f"{path}/{child.tag}[{counters[child.tag]}]",
                         ancestors + ((node, path),))


def _float32_int(value):
    # The native getters convert each float32 configuration term to int before
    # doing the level integer multiply/add.  No star multiplier is inferred.
    value = float(Decimal(value))
    value = struct.unpack("<f", struct.pack("<f", value))[0]
    return int(value)


def freeze_google_config(apk, *, repo_root=Path.cwd(), destination=DEFAULT_MANIFEST.parent):
    """Freeze all 52 config XML members; reuse already frozen equal bytes.

    The APK remains external.  Existing snapshots and destination files are
    never overwritten with different bytes.  No account/emulator paths are read.
    """
    repo = Path(repo_root).resolve()
    apk = Path(apk).resolve()
    raw_apk = apk.read_bytes()
    if _digest(raw_apk) != GOOGLE_BASE_SHA256:
        raise GameCatalogError("The Google base APK does not match the frozen source receipt")
    destination = Path(destination)
    destination = destination if destination.is_absolute() else repo / destination
    if not destination.resolve().is_relative_to(repo):
        raise GameCatalogError("Text snapshot destination must stay inside this repository")
    aliases = [repo / "evidence/client-resources/taptap-0.43.3",
               repo / "evidence/client-resources/boss-google-0.43.3"]
    members = []
    with zipfile.ZipFile(apk) as archive:
        for item in sorted(archive.infolist(), key=lambda i: i.filename):
            if not (item.filename.startswith("assets/config/") and item.filename.endswith(".xml")):
                continue
            if ".." in Path(item.filename).parts:
                raise GameCatalogError("Unsafe archive member path")
            raw = archive.read(item)  # zipfile validates the member CRC.
            root = _parse(raw)
            equal = next((p / item.filename for p in aliases
                          if (p / item.filename).is_file() and (p / item.filename).read_bytes() == raw), None)
            target = equal or destination / item.filename
            if target.exists() and target.read_bytes() != raw:
                raise GameCatalogError(f"Refusing to overwrite a different frozen member: {target.name}")
            if not target.exists():
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(raw)
            members.append({"member": item.filename, "path": target.relative_to(repo).as_posix(),
                "bytes": len(raw), "sha256": _digest(raw), "zip_crc32": f"{item.CRC:08x}",
                "xml_root": root.tag, "storage": "existing_equal_bytes_alias" if equal else "new_original_xml"})
    manifest = {"schema_version": "1.0", "kind": "complete_packaged_config_snapshot",
        "status": "packaged_not_live", "scope": {"platform": "android", "package": "org.longs.cardgame.google",
            "release": "0.43.3", "version_code": "102", "server": None, "hot_update_included": False},
        "acquired_at": datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="seconds"),
        "acquired_at_semantics": "建立本批文字資源快照的時間；不是發布、下載或熱更新時間。",
        "source_receipt": "evidence/international-client-0433-20261030.json",
        "container": {"local_locator": str(apk), "bytes": len(raw_apk), "sha256": _digest(raw_apk),
            "member_crc_verified": True, "official_google_signing_identity_verified": False},
        "selection": "Every APK assets/config/*.xml member; fonts and binary assets are outside this batch.",
        "members": members,
        "storage_policy": "原始bytes；已有相同XML只記別名，不複製或修改既有快照。衍生完整JSON可由工具重建。"}
    target = destination / "manifest.json"
    if target.exists():
        existing = json.loads(target.read_text(encoding="utf-8"))
        if existing.get("members") != members or existing.get("container", {}).get("sha256") != _digest(raw_apk):
            raise GameCatalogError("Existing snapshot manifest differs; create a new version instead")
        return existing
    _write_json(target, manifest)
    return manifest


class GameCatalog:
    """All source configuration, with strict source checks and explicit gaps."""

    def __init__(self, manifest=DEFAULT_MANIFEST, *, repo_root=None,
                 native_evidence=DEFAULT_NATIVE, order_evidence=DEFAULT_ORDER,
                 duplicate_resolution_evidence=DEFAULT_KEY_RESOLUTION):
        self.repo = Path(repo_root or Path.cwd()).resolve()
        self.manifest_path = self._local(manifest)
        manifest_bytes = self.manifest_path.read_bytes()
        self.manifest = json.loads(manifest_bytes.decode("utf-8"))
        self.is_runtime_overlay = self.manifest.get("kind") == "runtime_cache_overlay_candidate"
        if self.manifest.get("kind") not in {"complete_packaged_config_snapshot", "runtime_cache_overlay_candidate"}:
            raise GameCatalogError("Unsupported configuration manifest")
        self.scope = deepcopy(self.manifest["scope"])
        self.provenance = {"manifest": str(Path(manifest).as_posix()), "manifest_sha256": _digest(manifest_bytes)}
        if self.is_runtime_overlay:
            base = self.manifest["base_manifest"]
            base_bytes = self._local(base["file"]).read_bytes()
            if _digest(base_bytes) != base["sha256"]:
                raise GameCatalogError("Runtime overlay base manifest mismatch")
            receipt = self._local(self.manifest["source_receipt"]).read_bytes()
            if _digest(receipt) != self.manifest["source_receipt_sha256"]:
                raise GameCatalogError("Runtime overlay source receipt mismatch")
            self.provenance.update(overlay_base_manifest=deepcopy(base),
                overlay_source_receipt={"file": self.manifest["source_receipt"], "bytes": len(receipt), "sha256": _digest(receipt)})
        self.documents, self.sources, self.locations = {}, {}, {}
        self.diagnostics = []
        self.definition_records = {}
        for item in self.manifest["members"]:
            member = item["member"]
            if member in self.documents:
                raise GameCatalogError("Duplicate resource member in manifest")
            raw = self._local(item["path"]).read_bytes()
            if len(raw) != item["bytes"] or _digest(raw) != item["sha256"]:
                raise GameCatalogError(f"Frozen resource mismatch: {member}")
            root = _parse(raw)
            self.documents[member] = root
            self.sources[member] = {k: item[k] for k in ("path", "bytes", "sha256")}
            if self.is_runtime_overlay:
                self.sources[member].update(origin=item["origin"], storage=item["storage"])
            self.locations[member] = list(_walk(root))
        if len(self.documents) != 52:
            raise GameCatalogError("Expected the complete 52-member configuration snapshot")
        self.native = self._read_evidence(native_evidence)
        self.order_evidence = self._read_evidence(order_evidence)
        self.priorities = {str(r["prototype"]): r for r in self.native["constructor_priorities"]}
        self.cards = self._index("CardBaseInfo", "Card", "ID")
        self.skills = self._index("CardSkill", "Skill", "ID")
        self.skill_records = self.definition_records["CardSkill"]
        if self.is_runtime_overlay and duplicate_resolution_evidence is not None:
            self._resolve_observed_duplicate(duplicate_resolution_evidence)
        self.skins = self._index("Skin", "Skin", "id", descendants=True)
        self.strategies = self._index("Strategy", "Strategy", "ID")
        self.inscriptions = self._index("Inscription", "Inscription", "id", descendants=True)
        self.runes = self._index("Rune", "Rune", "id", descendants=True)
        self.guide_ids = {n.get("id") for n in self.document("CardGuide") if n.tag == "Card"}
        self.encounters = self._encounters()
        self.card_encounters = defaultdict(list)
        for encounter in self.encounters.values():
            for instance in encounter["cards"]:
                self.card_encounters[instance["template_id"]].append(instance["instance_id"])
        self.pool_memberships = self._pools()
        self._check_references()

    def _local(self, path):
        result = Path(path)
        result = result if result.is_absolute() else self.repo / result
        if not result.resolve().is_relative_to(self.repo):
            raise GameCatalogError("Manifest source paths must stay inside the repository")
        return result

    def _read_evidence(self, path):
        raw = self._local(path).read_bytes()
        self.provenance[str(Path(path).as_posix())] = {"bytes": len(raw), "sha256": _digest(raw)}
        return json.loads(raw.decode("utf-8"))

    def document(self, stem):
        return self.documents[f"assets/config/{stem}.xml"]

    def _index(self, stem, tag, key, *, descendants=False):
        member = f"assets/config/{stem}.xml"
        root = self.documents[member]
        records = {}
        all_records = []
        for node, path, _ in self.locations[member]:
            if node.tag != tag or (not descendants and node not in root):
                continue
            identifier = node.get(key)
            if identifier is None:
                raise GameCatalogError(f"Missing {tag} definition ID at {member}:{path}")
            record = {"id": identifier, "attributes": dict(node.attrib),
                "children": [_node(n) for n in node], "source": {"member": member, "node_path": path}}
            all_records.append(record)
            if identifier in records:
                previous = records[identifier]
                variants = previous["variants"] if previous.get("ambiguous") else [previous]
                records[identifier] = {"id": identifier, "attributes": {key: identifier}, "children": [],
                    "source": {"member": member, "node_path": None}, "ambiguous": True,
                    "variants": [*variants, record]}
            else:
                records[identifier] = record
        self.definition_records[stem] = all_records
        for identifier, record in records.items():
            if record.get("ambiguous"):
                self.diagnostics.append({"kind": "ambiguous_definition_id", "resource": stem,
                    "id": identifier, "variant_count": len(record["variants"]),
                    "sources": [deepcopy(v["source"]) for v in record["variants"]], "selected_variant": None})
        return records

    def _skill_reference(self, identifier, source):
        return {"skill_id": identifier, "status": "ambiguous" if self.skills.get(identifier, {}).get("ambiguous") else "resolved" if identifier in self.skills else "Unknown",
                "source": deepcopy(source)}

    def _resolve_observed_duplicate(self, evidence_path):
        path = self._local(evidence_path)
        if not path.exists():
            return
        evidence = self._read_evidence(evidence_path)
        if (evidence["cache_manifest_sha256"] != self.provenance["manifest_sha256"]
                or evidence["library_sha256"] != self.native["source"]["lib_sha256"]):
            raise GameCatalogError("Native duplicate-key resolution scope mismatch")
        lookup = evidence["native_lookup_900"]
        identifier = str(lookup["id"])
        duplicate = self.skills.get(identifier, {})
        if not duplicate.get("ambiguous"):
            raise GameCatalogError("Native duplicate-key evidence does not match an ambiguous definition")
        variants = duplicate["variants"]
        raw_cases = [{"source_order": i + 1, "prototype": int(v["attributes"]["Prototype"]),
            "params": [int(n["attributes"]["Value"]) for n in v["children"]]}
            for i, v in enumerate(variants)]
        if raw_cases != evidence["raw_candidates"] or raw_cases[0]["prototype"] != lookup["prototype"] or raw_cases[0]["params"] != lookup["params"]:
            raise GameCatalogError("Native duplicate-key candidate values differ from raw XML")
        if evidence["rule"] != "first definition wins within one loadSkillConfig pass after the table is cleared":
            raise GameCatalogError("Unsupported native duplicate-key resolution rule")
        selected = deepcopy(variants[0])
        selected.update(ambiguous=False, variants=deepcopy(variants),
            duplicate_resolution={"status": "native_first_wins_candidate", "selected_source_order": 1,
                "shadowed_source_orders": list(range(2, len(variants) + 1)),
                "evidence_file": Path(evidence_path).as_posix(),
                "effective_runtime_search_path_verified": False})
        self.skills[identifier] = selected
        for diagnostic in self.diagnostics:
            if diagnostic.get("kind") == "ambiguous_definition_id" and diagnostic.get("resource") == "CardSkill" and diagnostic.get("id") == identifier:
                diagnostic.update(kind="native_resolved_duplicate_definition_id", selected_variant=1,
                    resolution=deepcopy(selected["duplicate_resolution"]))

    def _groups(self, card):
        return {n["tag"]: [self._skill_reference(s["attributes"].get("ID"), card["source"])
                            for s in n.get("children", []) if s["tag"] == "Skill"]
                for n in card["children"] if re.fullmatch(r"Skills_\d+", n["tag"])}

    def card(self, identifier):
        card = deepcopy(self.cards[str(identifier)])
        card["skill_groups"] = self._groups(card)
        card["contexts"] = {"guide_listed": str(identifier) in self.guide_ids,
            "encounter_instance_ids": list(self.card_encounters[str(identifier)]),
            "pool_memberships": deepcopy(self.pool_memberships.get(str(identifier), []))}
        card["player_usable"] = {"status": "Unknown", "value": None,
            "reason": "圖鑑、關卡、召喚池引用只證配置用途；不以名字/type自行推斷玩家合法性。"}
        card["global_role"] = {"status": "Unknown", "value": None}
        return card

    def skill(self, identifier):
        row = deepcopy(self.skills[str(identifier)])
        if row.get("ambiguous"):
            row.update(prototype=None, params=None, priority=None, hidden_text_fields=None,
                native_binding={"status": "Unknown", "reason": "ambiguous_configuration_definition"},
                execution={"status": "uncompiled", "effect": None,
                    "reason": "同一SkillID有多筆原始定義，未選擇first/last或覆蓋；variants完整保留。"})
            return row
        prototype = row["attributes"].get("Prototype")
        row["prototype"] = prototype
        row["params"] = {n["tag"]: n["attributes"].get("Value") for n in row["children"]}
        native = self.priorities.get(prototype)
        row["native_binding"] = self._native_binding(prototype)
        row["hidden_text_fields"] = not row["attributes"].get("Name") or not row["attributes"].get("Description")
        row["execution"] = {"status": "uncompiled", "effect": None,
            "reason": "SkillID/Prototype/params是參數配置，不等於可執行語義；描述文字沒有自動轉effect。"}
        row["priority"] = native["priority_at_0xc"] if native else None
        return row

    def _native_binding(self, prototype):
        native = self.priorities.get(prototype)
        if not native:
            return {"status": "Unknown", "value": None, "prototype": prototype}
        name = native["constructor"].split("::")[0]
        family = "active_class" if name.startswith("Active") else "passive_class" if name.startswith("Passive") else "other_class"
        return {"status": "native_constructor_identified", "scope": "packaged_not_live",
            "class": name, "family": family, "priority": native["priority_at_0xc"],
            "constructor_address": native["va"], "constructor_sha256": native["sha256"], "source_id": NATIVE_ID}

    def parameterize_card(self, identifier, *, level, star, skin_id=None,
                          blessing_skill_ids=(), extra_skill_ids=()):
        """Build a base template; no rune/inscription identity is guessed.

        blessing_skill_ids and extra_skill_ids are explicitly supplied SkillIDs,
        in supplied order.  A caller must establish the real account providers.
        """
        if not isinstance(level, int) or isinstance(level, bool) or level < 1:
            raise GameCatalogError("level must be a positive integer")
        if not isinstance(star, int) or isinstance(star, bool) or star < 1:
            raise GameCatalogError("star must be a positive integer")
        card = self.card(identifier)
        attrs = card["attributes"]
        effective_star = min(star, int(attrs["maxstar"]))
        group = f"Skills_{effective_star}"
        refs = card["skill_groups"].get(group)
        unresolved = []
        if refs is None:
            refs = []
            unresolved.append({"kind": "missing_star_skill_group", "group": group})
        vector = [r["skill_id"] for r in refs]
        vector_source = {"mode": "base_star_group", "group": group, "source": card["source"]}
        if skin_id is not None and str(skin_id) != "0":
            skin = self.skins[str(skin_id)]
            if skin["attributes"].get("cardid") != str(identifier):
                raise GameCatalogError("Skin belongs to a different CardID")
            vector = [n["attributes"].get("ID") for n in skin["children"] if n["tag"] == "Skill"]
            vector_source = {"mode": "skin_replaces_base_star_group", "skin": deepcopy(skin)}
            unresolved.append({"kind": "skin_stat_composition", "fields": {k: skin["attributes"].get(k) for k in ("attack", "hp")}})
        all_ids = vector + [str(s) for s in blessing_skill_ids] + [str(s) for s in extra_skill_ids]
        if any(s not in self.skills for s in all_ids):
            unresolved.extend({"kind": "unresolved_skill_reference", "skill_id": s} for s in all_ids if s not in self.skills)
        unresolved.extend({"kind": "ambiguous_skill_definition", "skill_id": s}
                          for s in all_ids if self.skills.get(s, {}).get("ambiguous"))
        rows = [self.skill(s) for s in all_ids if s in self.skills]
        unknown_priorities = [s["id"] for s in rows if s["priority"] is None]
        if unknown_priorities:
            unresolved.append({"kind": "unknown_native_priority", "skill_ids": unknown_priorities})
        # Do not invent an ordering for a vector with missing native priorities.
        sorted_rows = sorted(rows, key=lambda s: s["priority"]) if not unknown_priorities else None
        base = {"attack": _float32_int(attrs["AT"]) + (level - 1) * _float32_int(attrs["APL"]),
                "hp": _float32_int(attrs["HP"]) + (level - 1) * _float32_int(attrs["HPL"]),
                "wait": _float32_int(attrs["Pre"])}
        if len(rows) > 30:
            unresolved.append({"kind": "stable_sort_scope_exceeded", "count": len(rows), "proven_limit": 30})
            sorted_rows = None
        return {"kind": "parameterized_configuration_template", "domain": "observed_cache_candidate" if self.is_runtime_overlay else "packaged_candidate",
            "card_id": str(identifier), "name": attrs["Name"], "level": level,
            "requested_star": star, "effective_star": effective_star, "skin_id": skin_id,
            "base_stats_without_skin_or_blessings": base,
            "effective_battle_stats": None, "effective_battle_stats_status": "Unknown",
            "input_skill_ids": all_ids, "input_vector_source": vector_source,
            "sorted_skill_ids": [s["id"] for s in sorted_rows] if sorted_rows is not None else None,
            "skills": rows, "unresolved": unresolved,
            "execution_ready": False, "uncompiled_skill_ids": all_ids,
            "source": card["source"], "scope": deepcopy(self.scope),
            "ordering_source": "evidence/native-skill-order-0433-20261031.json",
            "limits": "僅配置參數與包內基值；未知skin/祝福、當前熱更新、完整效果與模式規則不能默認為零。"}

    def _encounters(self):
        result = {}
        for member, locations in self.locations.items():
            if member.endswith("CardBaseInfo.xml"):
                continue
            for node, path, ancestors in locations:
                # A Card in a reward/pool is never made an enemy by this index.
                if node.tag != "Battle":
                    continue
                identity = f"encounter:{Path(member).stem}:{path}"
                context = [{"tag": a.tag, "attributes": dict(a.attrib), "node_path": p,
                            "mechanic_children": [_node(n) for n in a if n.tag in {"SpecialInfo", "VictoryCondition", "ExtraCard"}]}
                           for a, p in ancestors if a.attrib or any(n.tag in {"SpecialInfo", "VictoryCondition", "ExtraCard"} for n in a)]
                boss = next((a for a, _ in reversed(ancestors) if a.tag == "BossInfo"), None)
                slots = []
                for index, child in enumerate(n for n in node if n.tag == "Card"):
                    identifier = child.get("id")
                    role = "boss_position" if boss is not None and str(index) == boss.get("bossPos") else "encounter_participant"
                    slots.append({"instance_id": f"{identity}/card/{index}", "template_id": identifier,
                        "template_status": "resolved" if identifier in self.cards else "placeholder_unresolved" if not child.attrib else "Unknown",
                        "role": role, "raw_overrides": dict(child.attrib),
                        "source": {"member": member, "node_path": f"{path}/Card[{index+1}]"}})
                result[identity] = {"id": identity, "source": {"member": member, "node_path": path},
                    "battle_attributes": dict(node.attrib), "context": context, "cards": slots,
                    "other_battle_nodes": [_node(n) for n in node if n.tag != "Card"],
                    "override_binding_status": "raw_context_preserved_not_applied_to_global_card",
                    "execution_ready": False}
        # The packaged introductory replay expresses its two sides directly,
        # rather than through Battle nodes.  Preserve its ExtraCard script and
        # random tape as configuration; do not manufacture live observations.
        member = "assets/config/FirstBattle.xml"
        replay = self.documents[member]
        identity = f"encounter:FirstBattle:/{replay.tag}[1]"
        sides = []
        slots = []
        for side in replay:
            if side.tag not in {"Player1", "Player2"}:
                continue
            sides.append(_node(side))
            for index, card in enumerate(side):
                if card.tag == "Card":
                    identifier = card.get("id")
                    slots.append({"instance_id": f"{identity}/{side.tag}/card/{index}",
                        "template_id": identifier, "template_status": "resolved" if identifier in self.cards else "Unknown",
                        "role": "configured_replay_side", "side_label": side.tag,
                        "raw_overrides": dict(card.attrib),
                        "source": {"member": member, "node_path": f"/{replay.tag}[1]/{side.tag}[1]/Card[{index+1}]"}})
        result[identity] = {"id": identity, "source": {"member": member, "node_path": f"/{replay.tag}[1]"},
            "battle_attributes": {}, "context": [], "cards": slots, "configured_sides": sides,
            "other_battle_nodes": [_node(n) for n in replay if n.tag not in {"Player1", "Player2"}],
            "override_binding_status": "raw_context_preserved_not_applied_to_global_card", "execution_ready": False}
        return result

    def encounter(self, identifier):
        return deepcopy(self.encounters[identifier])

    def _pools(self):
        by_card = defaultdict(list)
        for stem in ("CardPool", "RandomCard"):
            member = f"assets/config/{stem}.xml"
            for node, path, ancestors in self.locations[member]:
                if node.tag != "Card" or not ancestors:
                    continue
                parent, parent_path = ancestors[-1]
                by_card[node.get("id")].append({"resource": stem, "pool_tag": parent.tag,
                    "pool_attributes": dict(parent.attrib), "card_attributes": dict(node.attrib),
                    "source": {"member": member, "node_path": path}, "pool_node_path": parent_path})
        return dict(by_card)

    def _check_references(self):
        for card in self.cards.values():
            for group, refs in self._groups(card).items():
                for ref in refs:
                    if ref["status"] != "resolved":
                        raw = ref["skill_id"]
                        trimmed = raw.strip() if isinstance(raw, str) else None
                        self.diagnostics.append({"kind": "ambiguous_card_skill" if ref["status"] == "ambiguous" else "missing_card_skill", "card_id": card["id"],
                            "group": group, "skill_id": raw,
                            "trimmed_candidate": trimmed if trimmed != raw and trimmed in self.skills and not self.skills[trimmed].get("ambiguous") else None,
                            "candidate_applied": False, "source": card["source"]})
        for encounter in self.encounters.values():
            for instance in encounter["cards"]:
                if instance["template_status"] == "Unknown":
                    self.diagnostics.append({"kind": "missing_encounter_card", "instance": instance})

    def resource(self, stem):
        """Return every node, including currently uninterpreted configuration."""
        member = f"assets/config/{stem}.xml"
        return {"source": deepcopy(self.sources[member]), "member": member, "node": _node(self.documents[member])}

    def summary(self):
        counts = Counter(s["attributes"].get("Prototype") for s in self.skill_records)
        prototypes = []
        families = Counter()
        for prototype in sorted(counts, key=int):
            binding = self._native_binding(prototype)
            families[binding.get("family", "unknown_native_class")] += counts[prototype]
            prototypes.append({"prototype": prototype, "skill_records": counts[prototype],
                "native_binding": binding, "execution_status": "uncompiled", "executed_skill_records": 0})
        groups = Counter(n["tag"] for c in self.cards.values() for n in c["children"]
                         if re.fullmatch(r"Skills_\d+", n["tag"]))
        refs = sum(len(r) for c in self.cards.values() for r in self._groups(c).values())
        result = {"schema_version": "1.0", "kind": "global_configuration_coverage_ledger",
            "domain": "observed_cache_candidate" if self.is_runtime_overlay else "packaged_not_live", "scope": deepcopy(self.scope),
            "provenance": deepcopy(self.provenance),
            "resources": {m: {**s, "root_tag": self.documents[m].tag,
                "tag_counts": dict(Counter(n.tag for n in self.documents[m].iter()))}
                for m, s in self.sources.items()},
            "counts": {"resources": len(self.documents), "cards": len(self.cards),
                "skills": len(self.skill_records), "prototypes": len(counts), "star_skill_groups": dict(groups),
                "skill_reference_occurrences": refs, "blank_name_or_description_skills": sum(
                    not s["attributes"].get("Name") or not s["attributes"].get("Description") for s in self.skill_records),
                "skins": len(self.skins), "strategies": len(self.strategies),
                "inscriptions": len(self.inscriptions), "runes": len(self.runes),
                "guide_listed_cards": len(self.guide_ids), "encounters": len(self.encounters),
                "encounter_card_instances": sum(len(e["cards"]) for e in self.encounters.values()),
                "unresolved_encounter_placeholder_slots": sum(c["template_status"] == "placeholder_unresolved" for e in self.encounters.values() for c in e["cards"]),
                "native_classified_skill_records": sum(v for k, v in families.items() if k != "unknown_native_class"),
                "uncompiled_global_skill_records": len(self.skill_records)},
            "prototype_record_families": dict(families), "prototypes": prototypes,
            "diagnostics": deepcopy(self.diagnostics),
            "coverage_policy": {"configuration_complete_for_manifest": True,
                "text_is_not_executable": True, "hidden_skills_preserved": True,
                "unresolved_references_are_not_trimmed": True, "global_player_legality": "Unknown",
                "global_effect_semantics": "uncompiled", "full_game_executable": False,
                "server_or_hot_update_equivalence_verified": False,
                "unknown_effects_are_not_noops": True},
            "rebuild": "PYTHONPATH=src python -m sanguo.game_catalog ledger --output models/game-catalog-0433.json",
            "full_export_policy": "全部模板以API查詢或在outputs/機器重建；不重複提交多MB完整衍生JSON。"}
        if self.is_runtime_overlay:
            result["counts"].update(distinct_skill_ids=len(self.skills),
                ambiguous_skill_ids=sum(bool(r.get("ambiguous")) for r in self.skills.values()),
                duplicate_skill_ids=sum("variants" in r for r in self.skills.values()),
                native_resolved_duplicate_skill_ids=sum("duplicate_resolution" in r for r in self.skills.values()),
                shadowed_raw_skill_records=sum(len(r["variants"]) - 1 for r in self.skills.values() if "duplicate_resolution" in r),
                distinct_effective_prototypes=len({r["attributes"]["Prototype"] for r in self.skills.values() if not r.get("ambiguous")}))
            result["rebuild"] = ("PYTHONPATH=src python -m sanguo.game_catalog --manifest " +
                self.provenance["manifest"] + " ledger --output " + RUNTIME_LEDGER.as_posix())
            result["coverage_policy"].update(effective_search_path_verified=False,
                server_equivalence_verified=False, native_code_configuration_version_equivalence_verified=False)
            result["resource_origins"] = dict(Counter(s["origin"] for s in self.sources.values()))
            result["overlay_selection_policy"] = self.manifest["selection"]
        return result

    def write_ledger(self, path=None):
        ledger = self.summary()
        _write_json(path or (RUNTIME_LEDGER if self.is_runtime_overlay else DEFAULT_LEDGER), ledger)
        return ledger


def main(argv=None):
    parser = argparse.ArgumentParser(description="全量包內配置模板；技能文字不轉成執行效果。")
    parser.add_argument("--manifest", default=str(DEFAULT_MANIFEST))
    subs = parser.add_subparsers(dest="command", required=True)
    subs.add_parser("summary")
    subs.add_parser("card").add_argument("id")
    subs.add_parser("skill").add_argument("id")
    template = subs.add_parser("template")
    template.add_argument("id")
    template.add_argument("--level", type=int, required=True)
    template.add_argument("--star", type=int, required=True)
    template.add_argument("--skin")
    template.add_argument("--blessing-skill", action="append", default=[])
    template.add_argument("--extra-skill", action="append", default=[])
    subs.add_parser("resource").add_argument("stem")
    subs.add_parser("encounter").add_argument("id")
    ledger = subs.add_parser("ledger")
    ledger.add_argument("--output")
    freeze = subs.add_parser("freeze")
    freeze.add_argument("--apk", required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "freeze":
            result = freeze_google_config(args.apk)
        else:
            catalog = GameCatalog(args.manifest)
            if args.command == "summary": result = catalog.summary()
            elif args.command == "card": result = catalog.card(args.id)
            elif args.command == "skill": result = catalog.skill(args.id)
            elif args.command == "template":
                result = catalog.parameterize_card(args.id, level=args.level, star=args.star,
                    skin_id=args.skin, blessing_skill_ids=args.blessing_skill, extra_skill_ids=args.extra_skill)
            elif args.command == "resource": result = catalog.resource(args.stem)
            elif args.command == "encounter": result = catalog.encounter(args.id)
            else: result = catalog.write_ledger(args.output)
    except (GameCatalogError, OSError, KeyError, ET.ParseError) as exc:
        print(json.dumps({"status": "error", "message": str(exc)}, ensure_ascii=False))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
