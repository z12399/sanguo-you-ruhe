"""Compile source-backed cards into an executable, explicitly hypothetical roster.

This compiler does not modify the evidence dataset or promote game rules.  The
numeric scenario is a selected initial-state hypothesis, not a recovered server
configuration.  Every mechanical translation retains its original claim.
"""

from copy import deepcopy
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET


DEFAULT_DATA = Path("data")
DEFAULT_RESOURCES = Path("evidence/client-resources/taptap-0.43.3")
DEFAULT_MODEL = Path("models/caozhi-owned-v1.json")
DEFAULT_ABLATION = Path("models/caozhi-status-ablation-v1.json")
NATIVE_EVIDENCE = Path("evidence/native-mechanics-0433-20261031.json")
NATIVE_SOURCE_ID = "evidence:native-mechanics-google-0433-20261031"
CLAIM_FILES = (
    "boss-owned-player-20261031.json", "boss-owned-enemy-20261031.json",
    "boss-owned-summons-20261031.json", "boss-owned-inspections-e-20261031.json",
    "client-0433-20261030.json",
)
PLAYER = "claim:boss-owned-player-20261031:"
ENEMY = "claim:boss-owned-enemy-20261031:"
SUMMONS = "claim:boss-owned-summons-20261031:"
INSPECTIONS = "claim:boss-owned-inspections-e-20261031:"


class RosterModelError(ValueError):
    pass


def _sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _claims(data):
    records, inputs = {}, []
    for name in CLAIM_FILES:
        path = data / "claims" / name
        document = json.loads(path.read_text(encoding="utf-8"))
        for claim in document["records"]:
            if claim["id"] in records:
                raise RosterModelError("duplicate claim ID")
            records[claim["id"]] = claim
        raw = path.read_bytes()
        variants = [{"kind": "captured_worktree", "bytes": len(raw), "sha256": _sha(path)}]
        lf = raw.replace(b"\r\n", b"\n")
        if lf != raw:
            variants.append({"kind": "repository_lf_equivalent", "bytes": len(lf),
                             "sha256": hashlib.sha256(lf).hexdigest()})
        inputs.append({"file": path.as_posix(), "bytes": len(raw),
                       "sha256": _sha(path), "accepted_byte_variants": variants,
                       "validation_policy": "Match an exact recorded bytes/hash pair; do not normalize before validation."})
    return records, inputs


def _value(records, claim_id):
    claim = records[claim_id]
    if claim["status"] != "Reported" or claim["value"] is None:
        raise RosterModelError(f"A reported value is required: {claim_id}")
    return claim["value"]


def _text(records, claim_id):
    value = _value(records, claim_id)
    text = value.get("description_text", value.get("function_text"))
    if not isinstance(text, str) or not text:
        raise RosterModelError(f"Missing reported skill text: {claim_id}")
    return text


def _percent(text, occurrence=0):
    values = re.findall(r"(\d+(?:\.\d+)?)%", text)
    return str(Decimal(values[occurrence]) / Decimal(100))


def _expr(stat, multiply="1", add=0, **extra):
    return {"stat": stat, "multiply": multiply, "add": add, **extra}


def _sequence(*effects):
    return {"op": "sequence", "effects": list(effects)}


def _skill(records, template, suffix, trigger, effect, *, condition=None):
    claim_id = suffix if suffix.startswith("claim:") else PLAYER + suffix
    source = _value(records, claim_id)
    row = {
        "id": f"{template}.{claim_id.rsplit(':', 1)[-1]}.{trigger}",
        "name": source.get("skill_label", source.get("displayed_name", "淨化")),
        "trigger": trigger,
        "effect": effect,
        "source_claim_id": claim_id,
        "source_description": _text(records, claim_id),
        "translation_status": "Inferred",
    }
    if condition:
        row["condition"] = condition
    return row


def _owned(records, name):
    claim_id = PLAYER + name + "-panel"
    panel = _value(records, claim_id)
    return {
        "name": panel["name_text"], "faction": panel["faction_label"],
        "attack": panel["sword_icon_value"], "hp": panel["heart_icon_value"],
        "wait": panel["hourglass_icon_value"], "skills": [],
        "source_claim_ids": [claim_id],
        "initialization_status": "owned_panel_as_initial_state_hypothesis",
        "unmodified_base_values_confirmed": False,
        "observed_panel": deepcopy(panel),
    }


def _enemy(records, name):
    claim_id = ENEMY + name + "-panel"
    panel = _value(records, claim_id)
    icons = panel["displayed_values_by_icon"]
    return {
        "name": panel["displayed_name"], "faction": panel["displayed_faction"],
        "attack": int(icons["sword"]), "hp": int(icons["heart"]),
        "wait": int(icons["hourglass"]), "skills": [],
        "source_claim_ids": [claim_id],
        "initialization_status": "enemy_preview_as_initial_state_hypothesis",
        "unmodified_base_values_confirmed": False,
        "observed_panel": deepcopy(panel),
    }


def _viewed(records, claim_id):
    panel = _value(records, claim_id)
    icons = panel["values_by_icon"]
    return {
        "name": panel["name_text"], "faction": panel["faction_display"],
        "attack": icons["sword"]["value"], "hp": icons["heart"]["value"],
        "wait": icons["hourglass"]["value"], "skills": [],
        "source_claim_ids": [claim_id],
        "initialization_status": "observed_current_proxy_NOT_known_birth",
        "unmodified_base_values_confirmed": False,
        "birth_values": None, "observed_panel": deepcopy(panel),
        "assumption_ids": ["summon_observed_current_proxy"],
    }


def _assumption(identifier, description, value, *source_claim_ids):
    return {"id": identifier, "status": "Inferred", "description": description,
            "value": value, "source_claim_ids": list(source_claim_ids)}


def _packaged_zhuge(resources):
    """Use the explicit packaged 举荐 param2=10 relation, not a name join."""
    from .client_catalog import ClientCatalog, display_text
    catalog = ClientCatalog(resources)
    if catalog.snapshot_blocks_queries():
        raise RosterModelError("The frozen resource manifest failed verification")
    card_root = catalog.documents["cards"]
    skill_root = catalog.documents["skills"]
    cards = {n.get("ID"): n for n in card_root if n.tag == "Card"}
    skills = {n.get("ID"): n for n in skill_root if n.tag == "Skill"}
    summon = skills["2784"]
    if summon.find("param2").get("Value") != "10":
        raise RosterModelError("Packaged summon template relation changed")
    card = cards["10"]
    evidence = {
        "kind": "packaged_not_live", "resource_root": resources.as_posix(),
        "card_id": "10", "summon_skill_id": "2784", "skill_group": "Skills_5",
        "card_attributes": dict(card.attrib),
        "summon_parameters": {x.tag: dict(x.attrib) for x in summon},
        "resource_files": [
            {"file": (resources / catalog.sources[k]["path"]).as_posix(),
             "bytes": catalog.sources[k]["bytes"], "sha256": catalog.sources[k]["sha256"]}
            for k in ("cards", "skills")],
    }
    skill_rows = []
    for child in card.find("Skills_5"):
        source = skills[child.get("ID")]
        skill_rows.append({"id": source.get("ID"), "attributes": dict(source.attrib),
                           "description_text": display_text(source.get("Description", "")),
                           "params": {x.tag: x.get("Value") for x in source}})
    hidden = {}
    for key, card_id, group, skill_id in (
        ("haoqi_tongyuan", "62", "Skills_5", "3221"),
        ("ignore_tongyuan", "62", "Skills_5", "2826"),
        ("haoqi_zuoci", "64", "Skills_3", "3221"),
        ("magic_immune_zuoci", "64", "Skills_3", "6034"),
        ("tiangang_dianwei", "58", "Skills_5", "2779"),
        ("magic_body_caozhi", "592", "Skills_5", "1003"),
    ):
        selected = cards[card_id].find(group)
        if selected is None or skill_id not in {x.get("ID") for x in selected}:
            raise RosterModelError(f"Packaged hidden skill relation changed: {key}")
        s = skills[skill_id]
        hidden[key] = {
            "scope": "packaged_not_live", "card_id": card_id, "skill_group": group,
            "skill_id": skill_id, "attributes": dict(s.attrib),
            "params": {x.tag: x.get("Value") for x in s},
            "card_file": evidence["resource_files"][0]["file"],
            "skill_file": evidence["resource_files"][1]["file"],
            "native_evidence_file": "evidence/native-mechanics-0433-20261031.json",
            "native_source_id": "evidence:native-mechanics-google-0433-20261031",
            "live_ui_card_id_mapping_verified": False,
        }
    hidden["haoqi_definition"] = {
        "scope": "packaged_not_live", "skill_id": "176",
        "attributes": dict(skills["176"].attrib),
        "skill_file": evidence["resource_files"][1]["file"],
    }
    return evidence, skill_rows, hidden


def _native_candidate_bindings(cards, resources):
    """Bind declared skill components, never infer mechanics from name alone.

    UI skill umbrellas sometimes span multiple native objects.  Preserve every
    component and report mixed priorities instead of inventing one native order.
    Footer skills are explicit cross-scope candidates, not official instance IDs.
    """
    from .client_catalog import ClientCatalog
    catalog = ClientCatalog(resources)
    if catalog.snapshot_blocks_queries():
        raise RosterModelError("The frozen resource manifest failed verification")
    xml_cards = {n.get("ID"): n for n in catalog.documents["cards"]}
    xml_skills = {n.get("ID"): n for n in catalog.documents["skills"]}
    native_bytes = NATIVE_EVIDENCE.read_bytes()
    native = json.loads(native_bytes.decode("utf-8"))
    priorities = {r["prototype"]: r for r in native["constructor_priorities"]}
    card_groups = {
        "tongyuan": ("62", "Skills_5"), "lvbu": ("25", "Skills_1"),
        "pangde": ("157", "Skills_1"), "xushu": ("61", "Skills_5"),
        "zuoci": ("64", "Skills_3"), "wenyang": ("38", "Skills_5"),
        "mo_caozhi": ("592", "Skills_5"), "caocao": ("1", "Skills_5"),
        "caozhen": ("136", "Skills_4"), "hubaoqi": ("216", "Skills_3"),
        "dianwei": ("58", "Skills_5"), "qingzhoubing": ("220", "Skills_3"),
        "zhanghe": ("4", "Skills_5"), "xiahouba": ("107", "Skills_4"),
        "zhuge_liang": ("10", "Skills_5"),
    }
    # Keys are exact claim suffix / trigger pairs.  Values are independently
    # inspected XML objects, including hidden companions within the same group.
    bindings = {
        "tongyuan": {("tongyuan-bainiao-text", "on_hit"): ("2836", "2815"),
            ("tongyuan-bainiao-text", "entry"): ("3221",),
            ("tongyuan-chaofeng-text", "modifier"): ("2825", "2826"),
            ("tongyuan-qiangsheng-text", "modifier"): ("2831", "2893"),
            ("tongyuan-tanlang-text", "entry"): ("2246",)},
        "lvbu": {("lvbu-wushuang-text", "modifier"): ("327",),
            ("lvbu-wushuang-text", "enemy_death"): ("1721",),
            ("lvbu-pojun-text", "active"): ("332",),
            ("lvbu-xiuluo-text", "after_attack"): ("337",),
            ("lvbu-xiuluo-text", "round_start"): ("3256",),
            ("lvbu-huanhua-text", "entry"): ("2241",)},
        "pangde": {("pangde-gushou-text", "aura"): ("3296",),
            ("pangde-mengjin-text", "after_attack"): ("3446",),
            ("pangde-juesi-text", "modifier"): ("3451",),
            ("pangde-huanhua-text", "entry"): ("2241",)},
        "xushu": {("xushu-jujian-text", "entry"): ("2784",),
            ("xushu-dongcha-text", "entry"): ("2800", "2805"),
            ("xushu-bamen-text", "entry"): ("2789",),
            ("xushu-bamen-text", "death"): ("2794",),
            ("xushu-shensu-text", "entry"): ("2201",)},
        "zuoci": {("zuoci-huashen-text", "entry"): ("2868",),
            ("zuoci-huashen-text", "death"): ("2869",),
            ("zuoci-xianzhi-text", "active"): ("2872",),
            ("zuoci-xianzhi-text", "entry"): ("3221",),
            ("zuoci-xianzhi-text", "modifier"): ("6034",),
            ("zuoci-xinsheng-text", "modifier"): ("2877",),
            ("zuoci-xinsheng-text", "death"): ("2882",),
            ("zuoci-huanhua-text", "entry"): ("2241",)},
        "wenyang": {("wenyang-xixue-text", "modifier"): ("50",),
            ("wenyang-hengsao-text", "modifier"): ("186",),
            ("wenyang-yecha-text", "entry"): ("1246",),
            ("wenyang-qisha-text", "entry"): ("2245",)},
        "mo_caozhi": {("mo-caozhi-jumo-text", "modifier"): ("7030",),
            ("mo-caozhi-lijian-text", "active"): ("7031",),
            ("mo-caozhi-lianshan-text", "active"): ("7032",),
            ("mo-caozhi-qibu-text", "modifier"): ("7033",),
            ("mo-caozhi-zhaocong-text", "active"): ("8020",),
            ("mo-caozhi-kuangcheng-text", "modifier"): ("1002",)},
        "caocao": {("caocao-zhugong5-text", "aura"): ("5", "1665"),
            ("caocao-yitian5-text", "active"): ("10",),
            ("caocao-jianxiong5-text", "enemy_death"): ("15",)},
        "caozhen": {("caozhen-hushou4-text", "entry"): ("1280",),
            ("caozhen-sidi4-text", "active"): ("1284",),
            ("caozhen-gedang4-text", "modifier"): ("517",)},
        "hubaoqi": {("hubaoqi-tieqi3-text", "active"): ("907",),
            ("hubaoqi-junwei3-text", "aura"): ("910",),
            ("hubaoqi-shaqi3-text", "active"): ("695",)},
        "dianwei": {("dianwei-qiangxi5-text", "modifier"): ("2758", "2763"),
            ("dianwei-huwei5-text", "active"): ("2768",),
            ("dianwei-elai5-text", "enemy_death"): ("2773", "2778"),
            ("dianwei-elai5-text", "entry"): ("2779",)},
        "qingzhoubing": {("qingzhoubing-kongxi3-text", "active"): ("952",),
            ("qingzhoubing-jiasi3-text", "modifier"): ("878",),
            ("qingzhoubing-zibao3-text", "death"): ("955",)},
        "zhanghe": {("zhanghe-xixue5-text", "modifier"): ("50",),
            ("zhanghe-shanbi5-text", "modifier"): ("55",),
            ("zhanghe-jueji5-text", "modifier"): ("60", "976")},
        "xiahouba": {("xiahouba-zhanma4-text", "modifier"): ("3377",),
            ("xiahouba-renjia5-text", "modifier"): ("65",),
            ("xiahouba-touben-text", "modifier"): ("3379", "3380")},
    }
    footer_ids = {"2241", "2245", "2246", "2201"}
    coverage = {"bound_rows": 0, "exact_common_priority_rows": 0,
                "composite_mixed_priority_rows": [], "footer_candidate_rows": [],
                "unbound_rows": []}
    for template, card in cards.items():
        card_id, group = card_groups[template]
        group_ids = {n.get("ID") for n in xml_cards[card_id].find(group)}
        card["packaged_template_candidate"] = {"card_id": card_id, "skill_group": group,
            "scope": "packaged_not_live", "official_ui_id_confirmed": False}
        for skill in card["skills"]:
            key = (skill["source_claim_id"].rsplit(":", 1)[-1], skill["trigger"])
            ids = bindings.get(template, {}).get(key)
            if ids is None and "skill_id" in skill.get("definition_source", {}):
                ids = (str(skill["definition_source"]["skill_id"]),)
            if ids is None:
                skill["priority"] = 0
                coverage["unbound_rows"].append(skill["id"])
                continue
            components = []
            for identifier in ids:
                if identifier not in group_ids and identifier not in footer_ids:
                    raise RosterModelError(f"Unexpected packaged skill relation: {template}/{identifier}")
                source = xml_skills[identifier]
                prototype = int(source.get("Prototype"))
                priority = priorities[prototype]
                component = {"skill_id": identifier, "prototype": prototype,
                    "attributes": dict(source.attrib),
                    "params": {n.tag: n.get("Value") for n in source},
                    "relation": "card_skill_group" if identifier in group_ids else "footer_effect_candidate",
                    "native_priority": priority["priority_at_0xc"],
                    "native_constructor": {k: priority[k] for k in ("constructor", "va", "sha256", "store_evidence")}}
                # Wrapper triggers instantiate a child skill.  Preserve those
                # explicit XML references without pretending the child is a UI row.
                if prototype in {346, 347}:
                    child_id = component["params"].get("param2")
                    if child_id in xml_skills:
                        child = xml_skills[child_id]
                        component["child_skill"] = {"skill_id": child_id,
                            "attributes": dict(child.attrib),
                            "params": {n.tag: n.get("Value") for n in child}}
                components.append(component)
            unique_priorities = {c["native_priority"] for c in components}
            skill["priority"] = next(iter(unique_priorities)) if len(unique_priorities) == 1 else 0
            definition = skill.setdefault("definition_source", {})
            definition.update({"scope": "packaged_not_live", "candidate_card_id": card_id,
                "candidate_skill_group": group,
                "card_file": (resources / catalog.sources["cards"]["path"]).as_posix(),
                "skill_file": (resources / catalog.sources["skills"]["path"]).as_posix(),
                "prototype": components[0]["prototype"] if len(components) == 1 else [c["prototype"] for c in components],
                "component_skills": components, "native_evidence_file": NATIVE_EVIDENCE.as_posix(),
                "native_source_id": NATIVE_SOURCE_ID,
                "binding_status": "candidate_UI_to_packaged_components",
                "priority_status": "native_common_priority" if len(unique_priorities) == 1 else "mixed_priorities_umbrella_fallback_zero"})
            coverage["bound_rows"] += 1
            if len(unique_priorities) == 1:
                coverage["exact_common_priority_rows"] += 1
            else:
                coverage["composite_mixed_priority_rows"].append(skill["id"])
            if any(c["relation"] == "footer_effect_candidate" for c in components):
                coverage["footer_candidate_rows"].append(skill["id"])

    # Initialization follows actual makeInfo arguments, not p4's legacy-looking
    # numeric field and not a damaged/aura-inflated live panel.
    observations = {o["id"]: o for o in native["observations"]}
    construction = observations["native:summon_card_construction"]
    pool = observations["native:conjure_pool11"]
    pool_ids = [n.get("id") for n in ET.fromstring(pool["normalized_xml_excerpt"])]
    if pool_ids != ["4", "58", "107", "220"]:
        raise RosterModelError("Packaged pool11 membership changed")
    specifications = [("hubaoqi", "caozhen", "1280", "param3"),
        ("dianwei", "mo_caozhi", "8020", "param5"),
        ("zhanghe", "mo_caozhi", "8020", "param5"),
        ("xiahouba", "mo_caozhi", "8020", "param5"),
        ("qingzhoubing", "mo_caozhi", "8020", "param5"),
        ("zhuge_liang", "xushu", "2784", "param3")]
    birth_sources = []
    for template, owner, summon_id, star_param in specifications:
        card = cards[template]
        card_id = card_groups[template][0]
        config = xml_cards[card_id]
        summon = xml_skills[summon_id]
        params = {n.tag: n.get("Value") for n in summon}
        owner_panel = cards[owner]["observed_panel"]
        level = int(owner_panel.get("displayed_level", owner_panel.get("level_display")))
        requested_star = int(params[star_param])
        effective_star = min(requested_star, int(config.get("maxstar")))
        # Values are integral in these configs; int(Decimal) preserves the
        # documented trunc-before-multiply algorithm without float artifacts.
        attack = int(Decimal(config.get("AT"))) + (level - 1) * int(Decimal(config.get("APL")))
        hp = int(Decimal(config.get("HP"))) + (level - 1) * int(Decimal(config.get("HPL")))
        source = {"scope": "packaged_not_live", "status": "Inferred",
            "card_id": card_id, "source_template": owner, "source_level": level,
            "requested_star": requested_star, "effective_star": effective_star,
            "skill_group": f"Skills_{effective_star}", "summon_skill_id": summon_id,
            "summon_parameters": params, "config_attributes": dict(config.attrib),
            "formula": "trunc(AT|HP)+(source.level-1)*trunc(APL|HPL)",
            "native_evidence_file": NATIVE_EVIDENCE.as_posix(), "native_source_id": NATIVE_SOURCE_ID,
            "native_observation": construction["id"], "native_functions": construction["functions"],
            "source_claim_ids": cards[owner]["source_claim_ids"],
            "no_aura_included": True, "live_configuration_equivalence_confirmed": False}
        if summon_id == "8020":
            if card_id not in pool_ids:
                raise RosterModelError("Summoned template is not in explicit pool11")
            source["pool"] = {"id": 11, "candidate_ids": pool_ids,
                "native_observation": pool["id"], "asset_sha256": pool["asset_sha256"]}
        else:
            if params["param2"] != card_id:
                raise RosterModelError("Direct summon CardID changed")
        card.update(attack=attack, hp=hp, wait=int(config.get("Pre")),
            initialization_status="native_packaged_birth_candidate",
            birth_values={"attack": attack, "hp": hp, "wait": int(config.get("Pre")), "status": "Inferred"},
            birth_definition_source=source, assumption_ids=["native_summon_initialization_candidate"])
        birth_sources.append(source)
    return coverage, {"file": NATIVE_EVIDENCE.as_posix(), "bytes": len(native_bytes),
        "sha256": hashlib.sha256(native_bytes).hexdigest(), "source_id": NATIVE_SOURCE_ID,
        "birth_candidates": birth_sources, "pool11": deepcopy(pool)}


def build_caozhi_scenario(data_dir=DEFAULT_DATA, resources=DEFAULT_RESOURCES):
    """Return a complete v1 hypothesis input with explicit unresolved semantics.

    Rebuilding fails on missing/unreported source values, on a changed packaged
    manifest, or on the known historical 八門 transcription error.  It never
    writes to the formal claims/rules dataset.
    """
    data, resources = Path(data_dir), Path(resources)
    records, inputs = _claims(data)
    bamen_text = _text(records, PLAYER + "xushu-bamen-text")
    if "100%" not in bamen_text:
        raise RosterModelError("八門5 must use the visually corrected 100% source claim")
    cards = {key: _owned(records, key) for key in
             ("tongyuan", "lvbu", "pangde", "xushu", "zuoci", "wenyang")}
    cards.update({key: _enemy(records, source) for key, source in
                  (("mo_caozhi", "mo-caozhi"), ("caocao", "caocao"), ("caozhen", "caozhen"))})
    for key, claim in (
        ("hubaoqi", SUMMONS + "hubaoqi-current-panel"),
        ("dianwei", SUMMONS + "dianwei-current-panel"),
        ("qingzhoubing", SUMMONS + "qingzhoubing-current-panel"),
        ("zhanghe", INSPECTIONS + "enemy-zhanghe-current-panel"),
        ("xiahouba", INSPECTIONS + "friendly-xiahouba-current-panel"),
    ):
        cards[key] = _viewed(records, claim)

    def add(card, claim, trigger, effect, **kwargs):
        cards[card]["skills"].append(_skill(records, card, claim, trigger, effect, **kwargs))

    # Player cards: numeric coefficients are their reported, fixed cultivation.
    add("tongyuan", "tongyuan-bainiao-text", "on_hit", _sequence(
        {"op": "heal", "target": "self", "amount": _expr("source.max_hp", "0.10")},
        {"op": "stat_gain", "target": "self", "steal_attack_from": "random_enemy", "ratio": "0.18"}),
        condition={"damage_kind": "physical"})
    add("tongyuan", "tongyuan-bainiao-text", "entry", {
        "op": "status", "target": "self", "kind": "haoqi", "duration": None, "negative": False})
    add("tongyuan", "tongyuan-chaofeng-text", "modifier", {
        "op": "modifier", "attack_on_hit_bonus": 200,
        "ignore_physical_reduction": True, "ignore_physical_cap": True, "ignore_evade": True})
    add("tongyuan", "tongyuan-qiangsheng-text", "modifier", {
        "op": "modifier", "extra_attack_chance": "1", "extra_attacks": 1,
        "crit_chance": "0.4", "crit_multiplier": "2"})
    add("tongyuan", "tongyuan-tanlang-text", "entry", {
        "op": "devour", "target": "random_ally", "ratio": "1.25",
        "gain_cap_mode": "per_gain", "cap_parameter": 5})

    add("lvbu", "lvbu-wushuang-text", "modifier", {
        "op": "modifier", "attack_chance_multiplier": {"chance": "0.5", "multiply": "1.8"}})
    add("lvbu", "lvbu-wushuang-text", "enemy_death", {
        "op": "stat_gain", "target": "self", "attack": 200})
    add("lvbu", "lvbu-pojun-text", "active", {
        "op": "damage", "target": "all_enemies", "kind": "true",
        "amount": _expr("target.max_hp", "0.2"), "percent_coefficient": "0.2", "cooldown": 1})
    add("lvbu", "lvbu-xiuluo-text", "after_attack", {
        "op": "heal", "target": "self", "amount": _expr("source.attack", "0.8")})
    add("lvbu", "lvbu-xiuluo-text", "round_start", {
        "op": "stat_gain", "target": "self", "hp_per_ally_star": 300,
        "ally_template": "lvqiling"}, condition={"ally_template": "lvqiling"})

    for template in ("lvbu", "pangde", "zuoci"):
        add(template, f"{template}-huanhua-text", "entry", {
            "op": "copy_stats", "target": "highest_hp_ally", "self_cap_multiplier": "5"})
    add("pangde", "pangde-gushou-text", "aura", {
        "op": "aura", "hp": 1000, "attack": 0, "exclude_self": False})
    add("pangde", "pangde-mengjin-text", "after_attack", {
        "op": "heal", "target": "self", "amount": _expr("source.attack", "0.6"), "even_on_miss": True})
    add("pangde", "pangde-juesi-text", "modifier", {
        "op": "modifier", "attack_per_missing_hp_percent": 10})

    add("xushu", "xushu-jujian-text", "entry", {
        "op": "summon", "cards": ["zhuge_liang"], "count": 1})
    add("xushu", "xushu-dongcha-text", "entry", {
        "op": "copy_skill", "targets": ["random_enemy", "random_ally"],
        "chance": "0.8", "count": 1, "copy_only_trigger": "active",
        "exclude_categories": ["將緣", "降臨"]})
    for trigger in ("entry", "death"):
        add("xushu", "xushu-bamen-text", trigger, {
            "op": "revive", "target": "random_ally_grave", "count": 1,
            "chance": _percent(bamen_text)})
    add("xushu", "xushu-shensu-text", "entry", {
        "op": "hasten", "target": "slowest_ally_hand", "amount": 3})

    for trigger in ("entry", "death"):
        add("zuoci", "zuoci-huashen-text", trigger, {
            "op": "copy_card", "target": "random_enemy", "attack": 1, "hp": 1,
            "count": 1, "copy_skills": True})
    add("zuoci", "zuoci-xianzhi-text", "active", {
        "op": "damage", "target": "lowest_hp_enemy", "kind": "true",
        "amount": _expr("source.attack", "1.3")})
    add("zuoci", "zuoci-xianzhi-text", "entry", {
        "op": "status", "target": "self", "kind": "haoqi", "duration": None, "negative": False})
    add("zuoci", "zuoci-xianzhi-text", "modifier", {
        "op": "modifier", "magic_immune": True})
    add("zuoci", "zuoci-xinsheng-text", "modifier", {
        "op": "modifier", "physical_cap": 300})
    add("zuoci", "zuoci-xinsheng-text", "death", {
        "op": "return_to_hand", "target": "self", "chance": "0.85"})

    add("wenyang", "wenyang-xixue-text", "modifier", {
        "op": "lifesteal", "ratio": "0.85", "basis": "damage_dealt"})
    add("wenyang", "wenyang-hengsao-text", "modifier", {
        "op": "splash", "target": "adjacent_to_attack_target", "chance": "0.45", "ratio": "1"})
    add("wenyang", "wenyang-yecha-text", "entry", {
        "op": "devour", "target": "random_enemy", "ratio": "0.8",
        "gain_cap_mode": "per_gain", "cap_parameter": 99})
    add("wenyang", "wenyang-qisha-text", "entry", {
        "op": "execute", "target": "random_enemy_below_self_hp", "count": 1})

    # Current enemy preview and skills.  Boss-card HP and top HUD remain separate.
    add("mo_caozhi", ENEMY + "mo-caozhi-jumo-text", "modifier", {
        "op": "modifier", "magic_vulnerability_multiplier": "3"})
    add("mo_caozhi", ENEMY + "mo-caozhi-lijian-text", "active", {
        "op": "confuse", "target": "random_enemy", "chance": "0.6"})
    add("mo_caozhi", ENEMY + "mo-caozhi-lianshan-text", "active", {
        "op": "chain_damage", "target": "random_enemy", "kind": "true",
        "amount": 500, "chain_mode": "linear_increment", "chain_increment": "3",
        "chain_targets": "longer_contiguous_side", "unique_targets": True})
    add("mo_caozhi", ENEMY + "mo-caozhi-qibu-text", "modifier", {
        "op": "modifier", "physical_cap": 1000})
    add("mo_caozhi", ENEMY + "mo-caozhi-zhaocong-text", "active", {
        "op": "summon", "cards": ["dianwei", "zhanghe", "xiahouba", "qingzhoubing"],
        "count": 1, "choice": "uniform", "copyable": False})
    add("mo_caozhi", ENEMY + "mo-caozhi-kuangcheng-text", "modifier", {
        "op": "wall_redirect", "target": "self"})

    add("caocao", ENEMY + "caocao-zhugong5-text", "aura", {
        "op": "aura", "attack": 250, "hp": 1400, "faction": "魏", "exclude_self": False})
    add("caocao", ENEMY + "caocao-yitian5-text", "active", {
        "op": "damage", "target": "all_enemies", "kind": "true",
        "amount": _expr("source.attack", "0.4", add=800)},
        condition={"min_allies_faction": {"faction": "魏", "count": 2}})
    add("caocao", ENEMY + "caocao-jianxiong5-text", "enemy_death", {
        "op": "stat_gain", "target": "self", "hp": _expr("source.base_hp", "0.4")})

    add("caozhen", ENEMY + "caozhen-hushou4-text", "entry", {
        "op": "summon", "cards": ["hubaoqi"], "count": 2,
        "death_destination": "dissipated"})
    add("caozhen", ENEMY + "caozhen-sidi4-text", "active", {
        "op": "heal", "target": "self", "amount": 2400},
        condition={"ally_template": "hubaoqi"})
    add("caozhen", ENEMY + "caozhen-gedang4-text", "modifier", {
        "op": "modifier", "physical_reduction": 490})

    add("hubaoqi", SUMMONS + "hubaoqi-tieqi3-text", "active", _sequence(
        {"op": "damage", "target": "three_random_enemies", "kind": "magic", "amount": 200},
        {"op": "status", "target": "last_targets", "kind": "stun", "chance": "0.15", "duration": 1}))
    add("hubaoqi", SUMMONS + "hubaoqi-junwei3-text", "aura", {
        "op": "aura", "attack": 0, "hp": 500, "exclude_self": False})
    add("hubaoqi", SUMMONS + "hubaoqi-shaqi3-text", "active", {
        "op": "stat_gain", "target": "self", "attack": 100})

    add("dianwei", SUMMONS + "dianwei-qiangxi5-text", "modifier", {
        "op": "modifier", "attack_multiplier_per_faction_ally": {
            "faction": "魏", "increment": "0.5", "max_allies": 2}})
    add("dianwei", SUMMONS + "dianwei-huwei5-text", "active", {
        "op": "heal", "target": "self", "amount": 4500},
        condition={"ally_template": "caocao"})
    add("dianwei", SUMMONS + "dianwei-elai5-text", "enemy_death", {
        "op": "stat_gain", "target": "self", "attack": 300, "hp": 1000})
    add("dianwei", SUMMONS + "dianwei-elai5-text", "entry", {
        "op": "status", "target": "self", "kind": "tiangang", "duration": None, "negative": False})

    add("qingzhoubing", SUMMONS + "qingzhoubing-kongxi3-text", "active", {
        "op": "sacrifice_damage", "target": "random_enemy", "hp_fraction": "0.99",
        "damage_multiplier": "1.2", "kind": "magic", "cap": 6000})
    add("qingzhoubing", SUMMONS + "qingzhoubing-jiasi3-text", "modifier", {
        "op": "prevent_death", "heal": 1500, "immune_until_round_end": True,
        "uses_per_entry": 1})
    add("qingzhoubing", SUMMONS + "qingzhoubing-zibao3-text", "death", {
        "op": "damage", "target": "lowest_hp_enemy", "kind": "magic", "amount": 1400})

    add("zhanghe", INSPECTIONS + "zhanghe-xixue5-text", "modifier", {
        "op": "lifesteal", "ratio": "0.85", "basis": "damage_dealt"})
    add("zhanghe", INSPECTIONS + "zhanghe-shanbi5-text", "modifier", {
        "op": "modifier", "evade_chance": "0.5"})
    add("zhanghe", INSPECTIONS + "zhanghe-jueji5-text", "modifier", {
        "op": "modifier", "extra_attack_chance": "1", "extra_attacks": 1,
        "on_hit_status": "soul_lock"})

    add("xiahouba", INSPECTIONS + "xiahouba-zhanma4-text", "modifier", {
        "op": "modifier", "ignore_physical_reduction": True, "ignore_physical_cap": True, "ignore_evade": True,
        "attack_multiplier_vs_defenses": "1.6"})
    add("xiahouba", INSPECTIONS + "xiahouba-renjia5-text", "modifier", {
        "op": "reflect", "ratio": "0.85", "kind": "true", "basis": "damage_received"})
    add("xiahouba", INSPECTIONS + "xiahouba-touben-text", "modifier", {
        "op": "modifier", "status_immunities": ["seal", "attack_down", "return", "slow"]})

    packaged, zhuge_skills, hidden = _packaged_zhuge(resources)
    for key, card, claim, trigger in (
        ("haoqi_tongyuan", "tongyuan", PLAYER + "tongyuan-bainiao-text", "entry"),
        ("ignore_tongyuan", "tongyuan", PLAYER + "tongyuan-chaofeng-text", "modifier"),
        ("haoqi_zuoci", "zuoci", PLAYER + "zuoci-xianzhi-text", "entry"),
        ("magic_immune_zuoci", "zuoci", PLAYER + "zuoci-xianzhi-text", "modifier"),
        ("tiangang_dianwei", "dianwei", SUMMONS + "dianwei-elai5-text", "entry"),
    ):
        row = next(s for s in cards[card]["skills"] if s["source_claim_id"] == claim and s["trigger"] == trigger)
        row["definition_source"] = hidden[key]
    cards["mo_caozhi"]["skills"].append({
        "id": "mo_caozhi.packaged.1003.magic_body", "name": "魔軀（包內隱藏）",
        "trigger": "modifier", "effect": {"op": "modifier", "percent_damage_cap_base": 7000,
            "status_immunities": ["stun", "execute", "return", "devour", "silence"]},
        "source_claim_id": "claim:client-0433-resource-inventory",
        "definition_source": hidden["magic_body_caozhi"], "translation_status": "Inferred",
        "assumption_ids": ["packaged_hidden_current_equivalence"],
    })
    # Provisional values below are replaced by the native makeInfo compiler
    # using the observed summoner level and clamped star-selected skill list.
    p = packaged["card_attributes"]
    cards["zhuge_liang"] = {
        "name": "諸葛亮（舉薦包內候選）", "faction": "蜀",
        "attack": int(p["AT"]) + 69 * int(p["APL"]),
        "hp": int(p["HP"]) + 69 * int(p["HPL"]), "wait": int(p["Pre"]),
        "skills": [], "source_claim_ids": [PLAYER + "xushu-jujian-text"],
        "initialization_status": "packaged_card10_level70_growth_hypothesis",
        "unmodified_base_values_confirmed": False,
        "packaged_evidence": packaged, "packaged_skill_rows": zhuge_skills,
        "assumption_ids": ["summoned_zhuge_card10_level70_candidate"],
    }
    zhuge_definitions = {
        "135": {"op": "damage", "target": "four_random_enemies", "kind": "magic",
                "amount": _expr("source.attack", "0.18", add=750)},
        "140": {"op": "damage", "target": "random_enemy", "kind": "true",
                "amount": _expr("source.attack", "1.1", add=900)},
        "145": {"op": "heal", "target": "self", "amount": _expr("source.max_hp"), "chance": "0.5"},
    }
    for row in zhuge_skills:
        if row["id"] not in zhuge_definitions:
            continue
        cards["zhuge_liang"]["skills"].append({
            "id": f"zhuge_liang.packaged.{row['id']}", "name": row["attributes"]["Name"],
            "trigger": "active", "effect": zhuge_definitions[row["id"]],
            "source_claim_id": "claim:client-0433-resource-inventory",
            "definition_source": {"file": packaged["resource_files"][1]["file"],
                                  "skill_id": row["id"], "scope": "packaged_not_live"},
            "source_description": row["description_text"], "translation_status": "Inferred",
        })
    cards["zhuge_liang"]["skills"].append({
        "id": "zhuge_liang.packaged.1660.prevent_death", "name": "七星隱藏假死（Prototype338）",
        "trigger": "modifier", "effect": {"op": "prevent_death", "heal": 200,
                                             "immune_until_round_end": True, "uses_per_entry": 1},
        "source_claim_id": "claim:client-0433-resource-inventory",
        "definition_source": {"file": packaged["resource_files"][1]["file"], "skill_id": "1660",
            "native_class": "PassiveSkillFakeDie", "native_library": "libMyGame.so",
            "native_library_sha256": "31ee9c660dfabc1e324d89e23dcdbf4e2c4cb44eb49e5c0cd6c2079c2c0a1e4a",
            "create_skill_address": "0xa3a214", "constructor_address": "0xa03980",
            "execute_address": "0xa03a90", "on_trigger_address": "0xa03d14",
            "observed_algorithm": "positive param1 sets recovery target HP, otherwise maxHP; receiveHeal(targetHP-currentHP)",
            "raw_skill": next(row for row in zhuge_skills if row["id"] == "1660")},
        "translation_status": "Inferred",
        "assumption_ids": ["fake_death_round_immunity_and_entry_counter"],
    })
    observed_summon_overrides = {
        key: {**{stat: cards[key][stat] for stat in ("attack", "hp", "wait")},
              "initialization_status": "counterfactual_observed_current_as_birth",
              "assumption_ids": ["variant:observed_current_as_birth_ablation"]}
        for key in ("hubaoqi", "dianwei", "qingzhoubing", "zhanghe", "xiahouba")}
    native_coverage, native_provenance = _native_candidate_bindings(cards, resources)
    cards["mo_caozhi"]["role"] = "boss"
    # Native immunity skills exist before entry queues are drained.  Their
    # source rows remain inspectable but are initialization records rather
    # than repeatedly executed entry actions.
    for template, status in (("tongyuan", "haoqi"), ("zuoci", "haoqi"),
                             ("dianwei", "tiangang")):
        cards[template]["initial_statuses"] = [status]
        for skill in cards[template]["skills"]:
            effect = skill["effect"]
            if effect.get("op") == "status" and effect.get("kind") == status:
                skill["trigger"] = "constructor"
                skill["id"] = skill["id"].removesuffix(".entry") + ".constructor"
                skill["initialization_only"] = True

    assumptions = [
        _assumption("turn_structure", "先以整回合雙方行動；先手、抽牌與等待邊界須由native/實戰替換。", "full_round"),
        _assumption("board_and_hand_capacity", "native顯示場上/準備區上限5、每turn先tick舊hand再抽1新卡；對UI回合label等價仍待驗。", {"board": 5, "hand": 5, "draw": 1}),
        _assumption("left_to_right_initial_order", "採用033六張目前格序作本次候選部署，並非完整實戰初始狀態已驗證。", list(cards)[:6], PLAYER + "formation-page-033"),
        _assumption("native_summon_initialization_candidate", "native Proto94/98實際以召喚者level建立卡，星級clamp選Skills_N；AT/HP=trunc(config)+(level-1)*trunc(growth)，不含光環。虎豹13487、典韋11350、張郃9300、夏侯霸10570、青州5400、諸葛5880採包內候選，現行熱更新等價仍待驗。", {k: deepcopy(cards[k]["birth_values"]) for k in ("hubaoqi", "dianwei", "zhanghe", "xiahouba", "qingzhoubing", "zhuge_liang")}, ENEMY + "caozhen-panel", ENEMY + "mo-caozhi-panel", PLAYER + "xushu-panel", "claim:client-0433-resource-inventory"),
        _assumption("xiahouba_cross_scope_skill_candidate", "夏侯霸技能文字來自友方檢視，敵方召從候選由pool11 Card107直接支持；不再將友方受傷HP8738作敵方出生值。現行完整敵方面板仍缺。", "native_pool11_card107_with_friendly_skill_text", INSPECTIONS + "friendly-xiahouba-current-panel"),
        _assumption("native_skill_priority_candidates", "包內Skills_N直接索引與native ctor偏移0xc支持priority升序；UI複合技能保留所有components。同priority排序未還原，混合priority複合row暫0且coverage列出；footer技能ID屬效果對應候選而非正式UI ID。", native_coverage, "claim:client-0433-resource-inventory"),
        _assumption("zhuge_packaged_skill_equivalence", "將包內Card10 Skills_5三個明文技能作召喚卡候選；現行完整面板未取得，跨scope等價未驗。", [135, 140, 145], PLAYER + "xushu-jujian-text"),
        _assumption("fake_death_round_immunity_and_entry_counter", "native確定338是FakeDie且param1=200設定恢復目標HP；每次上場一次與回合內不死仍以七星/假死文字及counter作candidate，待事件優先序驗證。", {"target_hp": 200, "uses_per_entry": 1, "round_immunity": True}, "claim:client-0433-resource-inventory"),
        _assumption("pojun_native_percent_damage", "native Proto60 Skill332走receiveDamagePercent(20)，基數target.maxHP；若有Proto340正param則替換該基數，本分支用此包內算法候選。", {"basis": "target.max_hp", "coefficient": "0.2", "percent_defence_basis_override": True}, PLAYER + "lvbu-pojun-text"),
        _assumption("chain_native_linear_increment", "native連閃以首傷為基數逐跳加300%，500/2000/3500/...；首敵隨機、向較長連續一側延伸，同長取右。採包內算法候選，非等同熱更新已驗。", {"mode": "linear_increment", "increment": "3", "targets": "longer_contiguous_side"}, ENEMY + "mo-caozhi-lianshan-text"),
        _assumption("critical_multiplier", "槍聖只顯示40%暴擊機率，未明暴擊倍率；先採2倍分支。", "2", PLAYER + "tongyuan-qiangsheng-text"),
        _assumption("attack_bonus_duration", "朝鳳+200與決死加攻先只用於該次攻擊；偷取與enemy_death增益持續。", "per_attack", PLAYER + "tongyuan-chaofeng-text", PLAYER + "pangde-juesi-text"),
        _assumption("healing_fraction_basis", "百鳥的10%生命暫以生命上限為基數。", "source.max_hp", PLAYER + "tongyuan-bainiao-text"),
        _assumption("reflection_basis", "刃甲85%暫取實際受到的物理傷害；原始傷害/減傷前基數仍須驗證。", "damage_received", INSPECTIONS + "xiahouba-renjia5-text"),
        _assumption("xushu_copy_skill_timing", "洞察文字未明觸發時點，先設入場各複製一次敵我主動技；主動複製仍排除將緣/降臨。", "entry", PLAYER + "xushu-dongcha-text"),
        _assumption("zuoci_physical_damage_interpretation", "新生『只承受300』先採上限300分支，固定300與弱傷害行為仍待驗。", "cap", PLAYER + "zuoci-xinsheng-text"),
        _assumption("packaged_hidden_current_equivalence", "將直接Card/Skills分組索引支持的隱藏豪氣、法免、魔軀、天罡作當前卡候選；不宣稱UI正式ID或熱更新等價已驗。", {"tongyuan": "Card62 Skills_5", "zuoci": "Card64 Skills_3", "dianwei": "Card58 Skills_5", "mo_caozhi": "Card592 Skills_5"}, "claim:client-0433-resource-inventory"),
        _assumption("packaged-status-haoqi", "豪氣以包內240明文抗性及native anti-magic門檻建模，初始建構即有抗性，在任何入場事件前掛入；作當前卡候選。", "constructor_status_immunities", "claim:client-0433-resource-inventory"),
        _assumption("packaged-status-tiangang", "典韋不是泛天罡值：直接Card58 hidden2779 Proto340 param1=1，percent_damage_basis_override=1；初始建構即有，在任何入場事件前掛入。", {"percent_damage_cap_base": 1, "initialization": "constructor"}, "claim:client-0433-resource-inventory"),
        _assumption("dianwei_faction_bonus", "兩個魏隊友暫採加算兩次50%，非連乘1.5平方。", "additive", SUMMONS + "dianwei-qiangxi5-text"),
        _assumption("devour_native_per_gain_cap", "native吞噬單次獲得值=min(raw,(param4-1)*base)，可多次累加；貪狼param4=5，夜叉=99。這不是所有吞噬總值一律5倍。", {"mode": "per_gain", "tongyuan_param4": 5, "wenyang_param4": 99}, PLAYER + "tongyuan-tanlang-text", PLAYER + "wenyang-yecha-text"),
        _assumption("summon_uniform_choice", "native pool11直接列Card4/58/107/220，使用1..100隨機值mod4；本分支採均勻四選一，PRNG/seed與伺服器等價未驗。", "uniform", ENEMY + "mo-caozhi-zhaocong-text"),
        _assumption("rounding_and_passive_order", "分支採逐次floor，等待/光環/同幀事件與新卡行動按rules明示；尚未校準。", "floor"),
        _assumption("aura_health_adjustment", "生命上限光環先令當前HP同步增加、移除時clamp；需實驗替換。", "delta_then_clamp"),
        _assumption("copy_inherits_skills", "化身先複製整張卡技能，攻擊生命設1並保留新identity；技能繼承未經實測。", True, PLAYER + "zuoci-huashen-text"),
        _assumption("revive_initialization", "native確認復活先回準備區、滿則牌庫前；本模型仍假設重建模板生命/攻擊與wait，狀態/身份繼承由origin保存並待校準。", "hand_or_deck_template_reset", PLAYER + "xushu-bamen-text", PLAYER + "zuoci-xinsheng-text"),
        _assumption("strategy_cadence", "雷暴/淨化暫採每3回合可釋放一次、首次第3回合；兵法速度/智能時機未解。", {"cooldown": 3, "first_round": 3}, ENEMY + "leibao-panel-text", PLAYER + "jinghua-panel-054"),
    ]
    # Unknown semantics remain explicit.  A runner must reject, or require an
    # explicit experimental resolution and record that resolution in its output.
    unsupported = [
        {"id": "status.haoqi", "description": "豪氣使用包內/native候選語義；熱更新等價尚未實戰確認。", "cards": ["tongyuan", "zuoci"],
         "source_claim_ids": [PLAYER + "tongyuan-bainiao-text", PLAYER + "zuoci-xianzhi-text"]},
        {"id": "status.tiangang", "description": "天罡使用Card58/2779/native候選語義；熱更新等價尚未實戰確認。", "cards": ["dianwei"],
         "source_claim_ids": [SUMMONS + "dianwei-elai5-text"]},
    ]
    scenario = {
        "schema_version": "1.0", "id": "scenario:caozhi-owned-v1",
        "domain": "hypothesis", "scope": {"platform": "android", "package": "org.longs.cardgame.google",
            "release": "0.43.3.18", "server": "28區排眾議", "mode": "boss_formal_challenge"},
        "description": "可執行機制分支；持有卡及當輪敵方以Reported面板初始化，未確認部分列明假設。",
        "assumptions": assumptions,
        "rules": {"round_limit": 40, "board_size": 5, "hand_limit": 5, "draw_per_round": 1,
            "first_side": "player", "turn_structure": "full_round", "countdown_tick": "before_entry",
            "entry_delay_offset": 0, "new_unit_acts": True, "rounding": "floor",
            "probability_over_one": "clamp", "action_order": "left_to_right",
            "skill_tie_order": "declared"},
        "cards": cards,
        "sides": {
            "player": {"wall_hp": 45000, "deck": ["tongyuan", "lvbu", "pangde", "xushu", "zuoci", "wenyang"],
                "strategy": {"id": "jinghua", "name": "淨化Lv60", "cooldown": 3, "first_round": 3,
                    "effect": {"op": "cleanse", "target": "all_allies", "exclude_kinds": ["damage_amplification"]},
                    "source_claim_id": PLAYER + "jinghua-panel-054"}},
            "enemy": {"wall_hp": 9999999, "deck": ["mo_caozhi", "caocao", "caozhen"],
                "strategy": {"id": "leibao", "name": "雷暴Lv45", "cooldown": 3, "first_round": 3,
                    "effect": {"op": "damage", "target": "all_enemies", "kind": "magic", "amount": 832},
                    "source_claim_id": ENEMY + "leibao-panel-text"}},
        },
        "unresolved_semantics": unsupported,
        "semantic_resolutions": {
            "status.haoqi": {"mode": "implemented", "assumption_id": "packaged-status-haoqi",
                "effect": {"op": "modifier", "status_immunities": ["dot", "execute", "return", "attack_down", "slow", "devour", "silence", "stun", "seal", "disarm"]},
                "definition_source": {"hidden_skill": hidden["haoqi_tongyuan"], "description_skill": hidden["haoqi_definition"]}},
            "status.tiangang": {"mode": "implemented", "assumption_id": "packaged-status-tiangang",
                "effect": {"op": "modifier", "percent_damage_cap_base": 1,
                           "status_immunities": ["stun", "execute", "return", "devour", "silence"]},
                "definition_source": hidden["tiangang_dianwei"]},
        },
        "hypothesis_variants": {
            "observed_current_as_birth_ablation": {"description": "刻意把五隻召從檢視當下數值當出生輸入，量化舊proxy污染；虎豹/典韋有光環，青州64及夏侯8738有傷害影響，此分支不代表可用出生假說。", "card_overrides": observed_summon_overrides},
            "skill_tie_reverse": {"description": "native只證priority升序，同priority的穩定排序未還原；反轉相同priority宣告順序作敏感度分支。", "rule_overrides": {"skill_tie_order": "reverse"}},
        },
        "coverage": {"card_templates": len(cards), "ui_supported_card_templates": len(cards) - 1,
            "translated_skill_rows": sum(len(c["skills"]) for c in cards.values()),
            "unique_ui_skill_claims": len({s["source_claim_id"] for c in cards.values() for s in c["skills"] if s["source_claim_id"].startswith("claim:boss-owned-")}),
            "unresolved_semantics_count": 0, "cross_scope_semantic_candidates": len(unsupported), "verified_game_mechanics": 0,
            "native_identified_hidden_skill_rows": 7,
            "native_priority_bindings": native_coverage,
            "native_birth_candidate_templates": 6,
            "complete_calibrated_game_model": False},
        "provenance": {"input_claim_files": inputs, "native_candidate_evidence": native_provenance,
            "source_correction": {"claim_id": PLAYER + "xushu-bamen-text", "compiled_probability": "1",
                                  "note": "原轉錄10%漏0，依044原圖更正為100%；不是包內覆蓋現行UI。"},
            "formal_data_modified_by_compiler": False},
    }
    tong, pang = cards["tongyuan"], cards["pangde"]
    predicted_attack = (tong["attack"] * 4 + pang["attack"] * 5) // 4
    predicted_hp = ((tong["hp"] + 1000) * 4 + (pang["hp"] + 1000) * 5) // 4 - 1000
    scenario["calibration_examples"] = [{
        "id": "calibration:tongyuan-pangde-entry-aura-devour",
        "status": "Inferred", "scope": deepcopy(scenario["scope"]),
        "source_claim_ids": [PLAYER + "tongyuan-panel", PLAYER + "pangde-panel",
                             PLAYER + "pangde-gushou-text", PLAYER + "tongyuan-tanlang-text"],
        "observed_media": {"file": "outputs/boss-owned-20261031/104-trial-e-manual-state.png",
            "bytes": 2228006, "sha256": "69e21cc39b745632dc89ddb4a58a801db2a92ff0aeca80817a97337ef6f63aee",
            "captured_at": "2026-10-31T14:05:57+08:00", "availability": "local_only",
            "context": "試打E獨立截圖，第5回合；不是正式D或073/087片內補幀"},
        "observed_values": {"tongyuan": {"attack": 5270, "hp": 22256},
                            "lvbu": {"attack": 5270, "hp": 22256},
                            "zhuge_liang": {"attack": 580, "hp": 5880}},
        "candidate_mechanism": "all ready cards placed, Pang De aura active, then Tong Yuan devours Pang De, then aura removal",
        "native_support": {"evidence_file": "evidence/native-mechanics-0433-20261031.json",
            "functions": ["BattleSide::summonCard", "BattleCard::onGotoField"]},
        "arithmetic": {"attack": "floor(1189+3265*1.25)",
                       "hp": "floor((7775+1000)+(10585+1000)*1.25)-1000"},
        "prediction_from_current_panel_inputs": {"attack": predicted_attack, "hp": predicted_hp},
        "prediction_matches_observed": predicted_attack == 5270 and predicted_hp == 22256,
        "limits": "一個入場/光環/吞噬算例的數值一致，不驗證整場、所有排序或全局取整。呂布/諸葛亮另作後續獨立對照。",
    }]
    return scenario


def write_caozhi_scenario(path=DEFAULT_MODEL, *, data_dir=DEFAULT_DATA, resources=DEFAULT_RESOURCES,
                         ablation_path=None):
    scenario = build_caozhi_scenario(data_dir, resources)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((json.dumps(scenario, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    ablation_path = Path(ablation_path) if ablation_path is not None else (
        DEFAULT_ABLATION if path == DEFAULT_MODEL else path.with_name(path.stem + "-status-ablation.json"))
    ablation_path.parent.mkdir(parents=True, exist_ok=True)
    ablation_path.write_bytes((json.dumps(make_status_ablation(scenario), ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    return scenario


def apply_variant(scenario, name):
    """Select a declared hypothesis; reject misspelled or dangling targets."""
    result = deepcopy(scenario)
    try:
        variant = result["hypothesis_variants"][name]
    except KeyError as exc:
        raise RosterModelError(f"Unknown hypothesis variant: {name}") from exc
    for card, updates in variant.get("card_overrides", {}).items():
        if card not in result["cards"]:
            raise RosterModelError(f"Unknown variant card: {card}")
        result["cards"][card].update(deepcopy(updates))
    result["rules"].update(deepcopy(variant.get("rule_overrides", {})))
    index = {s["id"]: s for c in result["cards"].values() for s in c["skills"]}
    for skill_id, updates in variant.get("effect_overrides", {}).items():
        if skill_id not in index:
            raise RosterModelError(f"Unknown variant skill: {skill_id}")
        for key, value in updates.items():
            if value is None:
                index[skill_id]["effect"].pop(key, None)
            else:
                index[skill_id]["effect"][key] = deepcopy(value)
    result.setdefault("selected_variants", []).append(name)
    result["assumptions"].append(_assumption("variant:" + name, variant["description"], deepcopy(variant)))
    return result


def make_status_ablation(scenario):
    """An explicit counterfactual without 豪氣/天罡, for sensitivity only."""
    result = deepcopy(scenario)
    result["id"] = "scenario:caozhi-status-ablation-v1"
    assumption_id = "inactive_ablation_haoqi_tiangang"
    result["description"] = "刻意關閉豪氣/典韋天罡的消融分支；不是實際遊戲規則或推薦依據。"
    result["assumptions"].append(_assumption(
        assumption_id, "刻意停用豪氣/天罡全部效果，以比較這些機制對組合評分的影響；魔王自身魔軀仍保留。",
        {"haoqi": "inactive", "tiangang": "inactive"}))
    result["semantic_resolutions"] = {
        key: {"mode": "inactive_ablation", "assumption_id": assumption_id,
              "disabled_source_resolution": deepcopy(value)}
        for key, value in result["semantic_resolutions"].items()
    }
    result.setdefault("warnings", []).append("豪氣/天罡刻意關閉；此分支只用於消融比較，不能當作真實牌組推薦。")
    def visit(effect):
        if effect.get("op") == "status" and effect.get("kind") in {"haoqi", "tiangang"}:
            return {"op": "noop", "assumption_id": assumption_id,
                    "disabled_semantic": "status." + effect["kind"]}
        row = deepcopy(effect)
        if "effects" in row:
            row["effects"] = [visit(child) for child in row["effects"]]
        return row
    for card in result["cards"].values():
        if "initial_statuses" in card:
            card["initial_statuses"] = [s for s in card["initial_statuses"] if s not in {"haoqi", "tiangang"}]
        for skill in card["skills"]:
            skill["effect"] = visit(skill["effect"])
    result["coverage"]["inactive_ablation_semantics"] = ["status.haoqi", "status.tiangang"]
    return result
