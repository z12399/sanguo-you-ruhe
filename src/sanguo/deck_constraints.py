"""Source-bounded deck costs and client selection constraints.

These checks do not establish player ownership or server acceptance. Combat
field capacity and player deck capacity are separate concepts.
"""

from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

from .native_battle import NativeBattle, _guard_mutation
from .native_oracle import LIBRARY_SHA256, NativeOracleError


EVIDENCE = "evidence/native-deck-constraints-0433-20261031.json"
EVIDENCE_SHA256 = "9a785c5d9e3bd4135249e47ec6afe7635fb3ddd8ef3899894153fa1616416dbd"
COST_LOADING_EVIDENCE = "evidence/native-deck-cost-loading-0433-20261031.json"
COST_LOADING_SHA256 = "a5d7be1b055ad1e86b3bb25b17a8ae6a0db6f103cd4512a6ac36f4aa1e5201dd"
SOURCE_SHA256 = sha256(Path(__file__).read_bytes()).hexdigest()
COST_KEYS = {"card_id", "inscription_skill_id", "rune_skill_id"}
UI_SLOT_RENDER_LIMIT = 8


class DeckConstraintError(ValueError):
    pass


def _int(value, minimum=0):
    if type(value) is not int or not minimum <= value < 1 << 31:
        raise DeckConstraintError("An explicit signed32 integer is required")
    return value


def _i32(value):
    value &= 0xFFFFFFFF
    return value if value < 1 << 31 else value - (1 << 32)


def _exact(value, keys):
    if not isinstance(value, dict) or set(value) != keys:
        raise DeckConstraintError("Expected exactly: " + ", ".join(sorted(keys)))


def _row(table, identifier):
    row = table.get(str(identifier))
    if row is None or row.get("ambiguous"):
        raise DeckConstraintError("Missing or ambiguous source ID: " + str(identifier))
    return row


def _skill(catalog, identifier):
    row = _row(catalog.skills, identifier)
    return int(row["attributes"]["Prototype"]), [int(n["attributes"]["Value"]) for n in row["children"]]


def _cost_inputs(catalog, value):
    _exact(value, COST_KEYS)
    _int(value["card_id"], 1)
    card = _row(catalog.cards, value["card_id"])
    for field, table in (("inscription_skill_id", catalog.inscriptions), ("rune_skill_id", catalog.runes)):
        identifier = _int(value[field])
        if identifier:
            _row(table, identifier)
            _row(catalog.skills, identifier)
    return card


class DeckConstraints:
    def __init__(self, catalog):
        self.catalog = catalog
        raw = (catalog.repo / EVIDENCE).read_bytes()
        if sha256(raw).hexdigest() != EVIDENCE_SHA256:
            raise DeckConstraintError("Deck mechanism evidence differs from the frozen audit")
        audit = json.loads(raw.decode("utf-8"))
        if audit["library_sha256"] != LIBRARY_SHA256 or catalog.provenance["manifest_sha256"] not in {
                row["manifest_sha256"] for row in audit["snapshots"]}:
            raise DeckConstraintError("Deck rules are not bound to this library/configuration profile")
        raw_cost = (catalog.repo / COST_LOADING_EVIDENCE).read_bytes()
        if sha256(raw_cost).hexdigest() != COST_LOADING_SHA256:
            raise DeckConstraintError("Cost loading evidence differs from the frozen audit")
        cost_audit = json.loads(raw_cost.decode("utf-8"))
        profiles = [row for row in cost_audit["snapshots"]
                    if row["manifest_sha256"] == catalog.provenance["manifest_sha256"]]
        if cost_audit["library_sha256"] != LIBRARY_SHA256 or len(profiles) != 1:
            raise DeckConstraintError("Cost loading audit does not bind this library/configuration profile")
        common = catalog.document("CommonConfig")
        self.ins_xml_cost = self._fees(common, "InscriptionCost", 9)
        # Original loader consumes L1..L8 only. Slot9 stays at its ELF static
        # BSS initial0; neither constructor nor Load writes it. XML L9 is not
        # an effective setting in this frozen client.
        self.ins_cost = self.ins_xml_cost[:8] + [0]
        self.rune_cost = self._fees(common, "RuneCost", 3)
        profile = profiles[0]
        if (profile["xml_inscription_cost"] != self.ins_xml_cost
                or profile["loader_effective_inscription_cost"] != self.ins_cost
                or profile["loader_effective_rune_cost"] != self.rune_cost):
            raise DeckConstraintError("Configuration costs disagree with the loader audit")

    @staticmethod
    def _fees(root, tag, count):
        nodes = root.findall(tag)
        if len(nodes) != 1 or set(nodes[0].attrib) != {f"L{i}" for i in range(1, count + 1)}:
            raise DeckConstraintError("Unsupported common cost-vector shape")
        return [_i32(int(nodes[0].get(f"L{i}"))) for i in range(1, count + 1)]

    def card_cost(self, value):
        card = _cost_inputs(self.catalog, value)
        base = _i32(int(card["attributes"]["cost"]))
        inscription_add = rune_add = reduction = 0
        if value["inscription_skill_id"]:
            rare = int(self.catalog.inscriptions[str(value["inscription_skill_id"])]["attributes"]["rare"])
            inscription_add = self.ins_cost[rare - 1] if 1 <= rare <= 9 else 0
        if value["rune_skill_id"]:
            rare = int(self.catalog.runes[str(value["rune_skill_id"])]["attributes"]["rare"])
            rune_add = self.rune_cost[rare - 1] if 1 <= rare <= 3 else 0
            prototype, params = _skill(self.catalog, value["rune_skill_id"])
            if prototype == 507:
                if len(params) != 1:
                    raise DeckConstraintError("Unsupported Proto507 parameter vector")
                reduction = params[0]
        rune_delta = _i32(rune_add - reduction)
        total = _i32(_i32(base + inscription_add) + rune_delta)
        return {"card_id": value["card_id"], "cost": total, "base_cost": base,
                "inscription_add": inscription_add, "rune_rarity_add": rune_add,
                "rune_507_reduction": reduction, "rune_delta": rune_delta,
                "native_getter_va": "0x9d3268", "arithmetic": "ordered signed32; no clamp",
                "cost_loading_evidence": {"file": COST_LOADING_EVIDENCE, "sha256": COST_LOADING_SHA256},
                "input": deepcopy(value), "source": deepcopy(card["source"])}

    def effective_country(self, value):
        card = _cost_inputs(self.catalog, value)
        country = int(card["attributes"]["shili"])
        if value["rune_skill_id"]:
            prototype, params = _skill(self.catalog, value["rune_skill_id"])
            if prototype == 503:
                if len(params) != 1:
                    raise DeckConstraintError("Unsupported Proto503 parameter vector")
                country = params[0]
        return country

    def boss_restrictions(self, spec):
        _exact(spec, {"resource", "boss_info_id"})
        if not isinstance(spec["resource"], str) or spec["resource"] not in {"SpecialBossLevelInfo", "GuildBossLevelInfo"}:
            raise DeckConstraintError("Only source-bound BossShowInfo profiles are supported")
        identifier = _int(spec["boss_info_id"], 1)
        member = "assets/config/" + spec["resource"] + ".xml"
        rows = [(node, path) for node, path, _ in self.catalog.locations[member]
                if node.tag == "BossInfo" and node.get("id") == str(identifier)]
        if len(rows) != 1:
            raise DeckConstraintError("BossInfo ID is missing or ambiguous")
        node, path = rows[0]
        return {"forbidden_card_ids": [int(n.get("id")) for n in node.findall("AbandonCard")],
                "forbidden_countries": [int(n.get("id")) for n in node.findall("AbandonForce")],
                "source": {"member": member, "node_path": path},
                "native_consumer_va": "0xa2827c",
                "scope": "selected BossShowInfo.checkDeck clauses; SpecialForce is not a prohibition"}

    def selection_check(self, cards, candidate, *, client_limits, replacement_index=None):
        """The ordinary UI candidate budget, including its negative-total clamp.

        A whole-deck sum alone is insufficient when a Proto507 delta makes a
        card cost negative. A negative remainder cannot raise the budget above
        max_cost. This models an add/replace action with explicit caps.
        """
        current = self.assess(cards, client_limits=client_limits, deck_context="standard_player_deck_ui")
        if any(name in current["violations"] for name in ("distinct_instances", "standard_player_ui_distinct_card_ids")):
            raise DeckConstraintError("Selection helper requires a structurally distinct starting UI deck")
        if replacement_index is not None and (type(replacement_index) is not int or not 0 <= replacement_index < len(cards)):
            raise DeckConstraintError("Replacement index must select an existing deck entry")
        next_cards = deepcopy(cards)
        removed_cost = 0
        if replacement_index is not None:
            removed_cost = current["cards"][replacement_index]["cost"]
            next_cards[replacement_index] = deepcopy(candidate)
        else:
            next_cards.append(deepcopy(candidate))
        after = self.assess(next_cards, client_limits=client_limits, deck_context="standard_player_deck_ui")
        replacement_delta = _i32(current["total_cost"] - removed_cost)
        remaining = _i32(client_limits["max_cost"] - max(0, replacement_delta))
        candidate_cost = self.card_cost({key: candidate[key] for key in COST_KEYS})["cost"]
        affordable = candidate_cost <= remaining
        return {"kind": "standard_ui_candidate_constraint", "domain": "hypothesis", "player_legal": None,
                "candidate_cost": candidate_cost, "remaining_cost": remaining,
                "current_total": current["total_cost"], "replacement_cost": removed_cost,
                "native_budget_va": "0x86dc44..0x86dcec", "cost_check_passed": affordable,
                "status": "rejected" if not affordable or after["violations"] else "partial",
                "post_selection_assessment": after,
                "scope": "explicit ordinary client UI add/replace; not ownership/server acceptance"}

    def assess(self, cards, *, client_limits=None, boss=None, deck_context=None):
        if not isinstance(cards, list):
            raise DeckConstraintError("Deck must be an ordered explicit list")
        if deck_context not in (None, "standard_player_deck_ui"):
            raise DeckConstraintError("Unsupported deck constraint context")
        details, identifiers, instances = [], [], []
        for card in cards:
            _exact(card, COST_KEYS | {"instance_id"})
            if not isinstance(card["instance_id"], str) or not card["instance_id"].strip():
                raise DeckConstraintError("Each deck entry needs an explicit instance label")
            value = {key: card[key] for key in COST_KEYS}
            details.append(self.card_cost(value))
            identifiers.append(value["card_id"])
            instances.append(card["instance_id"])
        total = 0
        for row in details:
            total = _i32(total + row["cost"])
        checks = [{"constraint": "distinct_instances", "passed": len(instances) == len(set(instances))},
                  {"constraint": "standard_player_ui_distinct_card_ids", "passed": None if deck_context is None else len(identifiers) == len(set(identifiers)),
                   "scope": "EditPlayerDeckNewLayer selection; not all game modes"}]
        limits = None
        if client_limits is not None:
            if deck_context != "standard_player_deck_ui":
                raise DeckConstraintError("Client-player limits require their explicit standard deck UI context")
            _exact(client_limits, {"kind", "max_cost", "card_slots", "input_source"})
            if client_limits["kind"] != "explicit_client_player_limits":
                raise DeckConstraintError("Limits require the explicit client-player snapshot source type")
            if not isinstance(client_limits["input_source"], str) or not client_limits["input_source"].strip():
                raise DeckConstraintError("Client limits require source attribution")
            maximum, slots = _int(client_limits["max_cost"]), _int(client_limits["card_slots"])
            effective_slots = min(slots, UI_SLOT_RENDER_LIMIT)
            limits = {**deepcopy(client_limits), "effective_ui_slots": effective_slots,
                      "native_fields": {"max_cost": "ClientInfoManager+0x58", "card_slots": "ClientInfoManager+0x5c"}}
            checks += [{"constraint": "client_max_cost", "passed": total <= maximum, "maximum": maximum},
                       {"constraint": "client_ui_card_slots", "passed": len(cards) <= effective_slots, "maximum": effective_slots}]
        else:
            checks += [{"constraint": "client_max_cost", "passed": None},
                       {"constraint": "client_ui_card_slots", "passed": None}]
        mode = self.boss_restrictions(boss) if boss is not None else None
        if mode is not None:
            checks.append({"constraint": "selected_boss_nonempty", "passed": bool(cards)})
            checks.append({"constraint": "selected_boss_forbidden_cards", "passed": not any(
                identifier in mode["forbidden_card_ids"] for identifier in identifiers)})
            checks.append({"constraint": "selected_boss_forbidden_countries", "passed": not any(
                self.effective_country({key: card[key] for key in COST_KEYS}) in mode["forbidden_countries"] for card in cards)})
        rejected = [row["constraint"] for row in checks if row["passed"] is False]
        return {"kind": "deck_constraint_assessment", "domain": "hypothesis", "status": "rejected" if rejected else "partial",
                "player_legal": None, "total_cost": total, "cards": details, "checks": checks,
                "violations": rejected, "client_limits": limits, "boss_profile": mode, "deck_context": deck_context,
                "configuration_manifest_sha256": self.catalog.provenance["manifest_sha256"],
                "mechanism_evidence": {"file": EVIDENCE, "sha256": EVIDENCE_SHA256}, "source_sha256": SOURCE_SHA256,
                "unknown": ["instance/equipment ownership and player loadout legality", "live/server acceptance",
                            "unselected mode restrictions and source-selected actual client limits"],
                "limits": ["No default200 cost or6 card cap is supplied.",
                           "CardPool.Abandon/NotCopyable and Card.type/guide membership are not global player bans.",
                           "Five battle-field positions are separate from player deck slots."]}


class NativeDeckCost(NativeBattle):
    """Original cost getters with their additional configuration dependencies."""

    @_guard_mutation
    def load_cost_config(self):
        if getattr(self, "cost_readiness", None):
            raise NativeOracleError("Cost configuration is already initialized")
        for name in ("CardBaseInfo.xml", "CardSkill.xml", "Skin.xml", "Inscription.xml"):
            if name not in self.loaded:
                self.load_config(name)
        if "Rune.xml" in self.loaded:
            raise NativeOracleError("Unexpected preloaded Rune table")
        self._call(0xA35B60, self.config, self.oracle.cpp_string("config/Rune.xml"), instruction_limit=100_000_000)
        self.loaded.append("Rune.xml")
        common_symbol = "_ZZN12CommonConfig8instanceEvE9_instance"
        guard_symbol = "_ZGVZN12CommonConfig8instanceEvE9_instance"
        common = self.oracle.symbols[common_symbol]
        ninth_before_constructor = self.oracle.read32(common + 0x6C, signed=True)
        if ninth_before_constructor != 0:
            raise NativeOracleError("Expected fresh ELF static BSS cost slot9")
        self._call(0xA46258, common)
        ninth_after_constructor = self.oracle.read32(common + 0x6C, signed=True)
        if ninth_after_constructor != 0:
            raise NativeOracleError("Original CommonConfig constructor changed untouched cost slot9")
        self.oracle.uc.mem_write(self.oracle.symbols[guard_symbol], b"\x01")
        # Deliberate numeric ABI fixture, not a successful full CommonConfig
        # load. Its unrelated ReplayBlock date parser requires unsupported C
        # locale facilities. Only the two source-bound cost arrays are supplied.
        self.cost_common = common
        self.boundaries.append({"kind": "abi_bootstrap", "function_va": "0xa46258",
                                "object": common_symbol, "reason": "original constructor before source-derived numeric ABI fixture"})
        import xml.etree.ElementTree as ET
        root = ET.fromstring(self.provider.read("CommonConfig.xml", reason="cost_readback"))
        from .game_catalog import GameCatalog
        self.cost_catalog = GameCatalog(self.provider.manifest_path, repo_root=self.provider.repository)
        cost_model = DeckConstraints(self.cost_catalog)
        arrays = {}
        for tag, offset, count in (("InscriptionCost", 0x4C, 9), ("RuneCost", 0xE8, 3)):
            xml_values = DeckConstraints._fees(root, tag, count)
            consumed = xml_values[:8] if tag == "InscriptionCost" else xml_values
            expected = cost_model.ins_cost if tag == "InscriptionCost" else cost_model.rune_cost
            for index, value in enumerate(consumed):
                self.oracle.write32(common + offset + 4 * index, value)
            actual = [self.oracle.read32(common + offset + 4 * i, signed=True) for i in range(count)]
            if expected != actual:
                raise NativeOracleError("Native common cost vector differs from original loader-effective fields")
            arrays[tag] = actual
        for identifier, row in self.cost_catalog.runes.items():
            pointer = self._call(0xA3C23C, self.config, int(identifier))
            if not pointer or any(self.oracle.read32(pointer + offset, signed=True) != int(row["attributes"][key])
                                  for key, offset in (("id", 0), ("rare", 4), ("section", 8))):
                raise NativeOracleError("Native Rune numeric fields differ from source")
        self.boundaries.append({"kind": "loader_effective_numeric_ABI_fixture",
                                "source": "CommonConfig.xml", "native_object": common_symbol,
                                "writes": {"InscriptionCost": "CommonConfig+0x4c eight consumed int32; slot9 untouched BSS0",
                                           "RuneCost": "CommonConfig+0xe8 three int32"},
                                "unconsumed_XML_attributes": {"InscriptionCost": ["L9"]},
                                "cost_loading_evidence": {"file": COST_LOADING_EVIDENCE, "sha256": COST_LOADING_SHA256},
                                "full_CommonConfig_Load_executed": False,
                                "reason": "Full loader enters unsupported DateTime C locale path; no result was accepted from failed attempts"})
        self.cost_readiness = {"passed": True, "manifest_sha256": self.provider.manifest_sha256,
                               "native_loaded_tables": list(self.loaded), "native_common_va": hex(common),
                               "common_configuration_mode": "loader_effective_numeric_ABI_fixture",
                               "effective_cost_arrays": arrays,
                               "slot9_before_constructor": ninth_before_constructor,
                               "slot9_after_constructor": ninth_after_constructor,
                               "full_CommonConfig_Load_executed": False}
        return deepcopy(self.cost_readiness)

    @_guard_mutation
    def query_cost(self, value):
        if not getattr(self, "cost_readiness", {}).get("passed"):
            raise NativeOracleError("Cost queries require initialized additional tables")
        _cost_inputs(self.cost_catalog, value)
        card = self.create_card(value["card_id"], 1, 1, blessing1=value["inscription_skill_id"], blessing2=value["rune_skill_id"])
        result = self._call(0x9D3268, card) & 0xFFFFFFFF
        return {"native_cost": _i32(result), "native_country": _i32(self._call(0x9D3430, card)),
                "input": deepcopy(value), "synthetic_makeInfo_level": 1, "synthetic_makeInfo_stars": 1,
                "scope": "original getters; not a real owned-card progression instance"}
