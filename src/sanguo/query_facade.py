"""Draft read-only join: configuration, native subclauses and observed sources."""

from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import re

from . import native_evidence as native_layer_module
from .native_evidence import (NativeEvidenceError, NativeEvidenceLayer, local_path,
                                     strict_json, unknown, verified_bytes)

MODULE_FINGERPRINT = {"bytes": len(Path(__file__).read_bytes()),
                      "sha256": sha256(Path(__file__).read_bytes()).hexdigest()}


def positive_id(value):
    if type(value) is not int or not 0 < value < 1 << 31:
        raise NativeEvidenceError("ID_requires_positive_signed32_integer")
    return str(value)


class GameQuery:
    """No VM, network, private files, input defaulting or confidence promotion."""

    def __init__(self, catalog, root, bindings_path):
        self.root = Path(root).resolve()
        self.catalog = catalog
        raw = local_path(self.root, bindings_path).read_bytes()
        self.bindings_source = {"file": bindings_path, "bytes": len(raw), "sha256": sha256(raw).hexdigest()}
        bindings = strict_json(raw)
        if (set(bindings) != {"schema_version", "kind", "overlay", "owned", "acquisition", "limits"}
                or bindings["schema_version"] != "1.0-draft" or bindings["kind"] != "query_source_bindings"):
            raise NativeEvidenceError("unsupported_query_bindings")
        for reference in [bindings["overlay"], bindings["owned"], bindings["acquisition"]]:
            verified_bytes(self.root, reference)
        self.bindings = bindings
        self.implementation_sources = [
            {"file": Path(__file__).resolve().relative_to(self.root).as_posix(), **MODULE_FINGERPRINT},
            {"file": Path(native_layer_module.__file__).resolve().relative_to(self.root).as_posix(),
             **native_layer_module.MODULE_FINGERPRINT}]
        self.layer = NativeEvidenceLayer(self.root, bindings["overlay"]["file"],
                             configuration_manifest_sha256=catalog.provenance["manifest_sha256"])
        if catalog.native["source"]["lib_sha256"] != self.layer.library_sha256:
            raise NativeEvidenceError("catalog_native_library_scope_mismatch")
        self.owned = strict_json(verified_bytes(self.root, bindings["owned"]))
        self.acquisition = strict_json(verified_bytes(self.root, bindings["acquisition"]))
        privacy = self.owned.get("privacy", {})
        if (self.owned.get("kind") != "anonymized_observed_owned_roster"
                or privacy.get("original_uid_exported") is not False
                or privacy.get("original_uid_hash_exported") is not False
                or privacy.get("process_addresses_exported") is not False
                or privacy.get("account_identity_exported") is not False
                or privacy.get("instance_ids_are_snapshot_local") is not True):
            raise NativeEvidenceError("owned_source_not_proven_anonymous")
        self.owned_by_template = {}
        instance_ids = set()
        for row in self.owned["cards"]:
            if (row["instance_id"] in instance_ids or type(row["template_id"]) is not int
                    or row["template_id"] != row["player_json"]["id"]
                    or row["ownership"].get("value") is not True
                    or row["ownership"].get("status") != "observed_client_inventory"):
                raise NativeEvidenceError("invalid_observed_owned_instance")
            instance_ids.add(row["instance_id"])
            self.owned_by_template.setdefault(str(row["template_id"]), []).append(row)
        if (self.acquisition.get("kind") != "saturday_boss_acquisition_source_model_v6"
                or self.acquisition["scope"].get("current_shop_stock_verified") is not False
                or self.acquisition["scope"].get("server_equivalence_verified") is not False):
            raise NativeEvidenceError("unsupported_acquisition_source")

    def _envelope(self, payload):
        return {"configuration": {"scope": deepcopy(self.catalog.scope),
                                  "manifest": deepcopy(self.catalog.provenance)},
                "query_bindings": deepcopy(self.bindings_source), "result": payload,
                "implementation_sources_at_import": deepcopy(self.implementation_sources),
                "whole_game_verified": False, "formal_status_modified": False}

    def owned_instances(self, card_id):
        key = positive_id(card_id)
        if self.catalog.provenance["manifest_sha256"] != self.owned["configuration_manifest_sha256"]:
            return unknown("持有快照與此配置版本不一致，不能把快取來源實卡套到原包", source=self.bindings["owned"])
        instances = self.owned_by_template.get(key)
        if not instances:
            return unknown("此時點匿名持有來源未列這個模板；不推論從未持有或不可取得",
                           observed_matching_instances=[], source=self.bindings["owned"])
        # UID, live pointers, source-private metadata and raw payloads are never returned.
        fields = ("level", "stars", "evolve", "exp", "bless", "inscription", "rune", "skin",
                  "attack", "hp", "locked", "lucky")
        return {"status": "observed_client_inventory", "recorded_at": self.owned["recorded_at"],
                "source": deepcopy(self.bindings["owned"]), "current_ownership": None,
                "instances": [{"instance_id": r["instance_id"], "template_id": r["template_id"],
                               "observed_fields": {k: r["player_json"][k] for k in fields},
                               "ownership_at_snapshot": deepcopy(r["ownership"]),
                               "complete_live_loadout_legality": None} for r in instances],
                "identity_scope": "snapshot_local_only_not_cross_capture_UID"}

    def acquisition_hint(self, card_id):
        key = positive_id(card_id)
        manifest_hash = self.catalog.provenance["manifest_sha256"]
        provenance = self.acquisition["provenance"]
        versions = {provenance["packaged_manifest"]["sha256"]: "packaged",
                    provenance["runtime_candidate_manifest"]["sha256"]: "runtime_cache_candidate"}
        if manifest_hash not in versions:
            return unknown("取得來源與配置快照未綁定")
        row = self.acquisition["cards"].get(key)
        tags = []
        if row is not None:
            current = self.catalog.cards.get(key)
            embedded = row["catalog_versions"][versions[manifest_hash]]
            if (current is None or embedded["card_id"] != card_id
                    or current["attributes"]["Name"] != embedded["name"]):
                raise NativeEvidenceError("acquisition_configuration_identity_mismatch")
            for tag in row["acquisition_hint_tags"]:
                group = self.acquisition["hint_groups"][tag]
                if card_id not in group["ordered_CardIDs"]:
                    raise NativeEvidenceError("unbound_acquisition_hint_membership")
                tags.append({"tag": tag, "semantics": group["semantics"], "source": deepcopy(group["source"])})
        cached = []
        for offer in self.acquisition["typed_cached_shop_offers"]:
            for axis, reward_kind in (("cards", "Card"), ("card_souls", "CardPiece")):
                for item in offer[axis]:
                    if item["card_id"] != card_id:
                        continue
                    if item["reward_kind"] != reward_kind:
                        raise NativeEvidenceError("acquisition_reward_domain_mismatch")
                    cached.append({"offer_index": offer["offer_index"], "title": offer["title"],
                        "reward_kind": reward_kind, "raw_weight_f32": item["raw_value_f32"],
                        "raw_weight_bits": item["raw_value_f32_bits"], "probability": None,
                        "cached_base_price": offer["base_price"], "currency_code_raw": offer["currency_code_raw"],
                        "required_VIP": offer["required_VIP"], "display_rows": deepcopy(offer["display_rows"]),
                        "availability": deepcopy(offer["availability"]), "source": deepcopy(offer["source_ref"])})
        return {"status": "observed_cached_candidates_and_configuration_hints" if cached else "configuration_hint_only" if tags else "Unknown",
                "hint_groups": tags, "cached_offer_candidates": cached,
                "source": deepcopy(self.bindings["acquisition"]),
                "current_offer": unknown("取得提示不是當期現貨／抽樣全集；實頁名稱也不直接綁定 Card reward"),
                "free_obtainability": unknown("未證明零成本、當期可領取、或足額資源"),
                "acquired_stars": None, "acquisition_probability": None,
                "three_requested_pools": deepcopy(self.acquisition["requested_sources"])}

    def skill(self, skill_id):
        key = positive_id(skill_id)
        if key not in self.catalog.skills:
            return unknown("此配置快照沒有這個 SkillID", skill_id=skill_id)
        row = self.catalog.skill(key)
        source = row["source"]
        return {"skill_id": skill_id, "configuration": row,
                "configuration_source": {**deepcopy(self.catalog.sources[source["member"]]), **deepcopy(source)},
                "native_subclauses": self.layer.skill(skill_id),
                "status_effect_mapping": unknown("尚無完整且逐效果綁定的技能→異常狀態索引；Prototype 名稱不等於所有狀態語義"),
                "all_effect_branches_validated": False}

    def card(self, card_id, *, star=None):
        key = positive_id(card_id)
        if key not in self.catalog.cards:
            return unknown("此配置快照沒有這個 CardID", card_id=card_id)
        row = self.catalog.card(key)
        groups = row["skill_groups"]
        if star is not None:
            maximum = int(row["attributes"]["maxstar"])
            if type(star) is not int or not 1 <= star <= maximum:
                raise NativeEvidenceError("star_outside_configuration_domain")
            groups = {f"Skills_{star}": groups.get(f"Skills_{star}", [])}
        skills = {}
        for refs in groups.values():
            for item in refs:
                if item["skill_id"] is not None:
                    skills[item["skill_id"]] = self.skill(int(item["skill_id"]))
        source = row["source"]
        return {"card_id": card_id, "configuration_attributes": deepcopy(row["attributes"]),
                "configuration_source": {**deepcopy(self.catalog.sources[source["member"]]), **deepcopy(source)},
                "configuration_contexts": deepcopy(row["contexts"]), "skill_groups": deepcopy(groups),
                "skills": list(skills.values()), "hidden_constructor_skin_equipment_skills_complete": False,
                "owned": self.owned_instances(card_id), "acquisition": self.acquisition_hint(card_id),
                "player_usable": deepcopy(row["player_usable"]),
                "runtime_stats": unknown("須有明示 Card14、出生 route 及裝備／造型來源；不以裸配置代替實卡或敵卡")}

    def name_candidates(self, exact_name):
        if not isinstance(exact_name, str) or not exact_name:
            raise NativeEvidenceError("exact_name_required")
        def plain(value):
            return re.sub(r"\{cg\b[^{}]*\}|\{/cg\}", "", value, flags=re.IGNORECASE)
        found = [{"card_id": int(k), "raw_name": r["attributes"]["Name"]}
                 for k, r in self.catalog.cards.items() if plain(r["attributes"]["Name"]) == exact_name]
        return {"status": "configuration_name_candidates_only", "candidates": found,
                "selected_CardID": None, "identity_binding_required": "typed_CardID_source_even_if_one_name_match"}

    def enemy(self, encounter_id):
        if not isinstance(encounter_id, str) or not encounter_id.startswith("encounter:"):
            raise NativeEvidenceError("typed_encounter_identity_required")
        if encounter_id not in self.catalog.encounters:
            return unknown("此配置版本沒有這個 encounter 身分", encounter_id=encounter_id)
        row = self.catalog.encounter(encounter_id)
        return {"configuration_encounter": row,
                "final_runtime_cards": unknown("保留 raw overrides，不從玩家同名卡生成敵卡；需該 route 最終 producer/response"),
                "complete_encounter_executable": None,
                "execution_capability_assessment": "此查詢只索引來源；不取代既有 encounter/native producer 的能力檢查"}

    def query(self, kind, identifier, **kwargs):
        if kind == "rule":
            payload = self.layer.rule(identifier)
        elif kind == "card":
            payload = self.card(identifier, **kwargs)
        elif kind == "skill":
            payload = self.skill(identifier)
        elif kind == "enemy":
            payload = self.enemy(identifier)
        elif kind == "name":
            payload = self.name_candidates(identifier)
        elif kind == "ui_round":
            payload = self.layer.ui_round(identifier)
        elif kind == "status":
            payload = unknown("完整異常狀態 ID／增減益／抗性互動索引尚未建立；請指定已有明文 SkillID 的來源子域",
                              requested_status=identifier)
        else:
            raise NativeEvidenceError("unsupported_query_kind")
        return self._envelope(payload)
