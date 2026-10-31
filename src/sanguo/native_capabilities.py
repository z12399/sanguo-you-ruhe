"""Offline construction and reference audit, never an effect-coverage claim.

Only the original frozen ELF creates Card/BattleCard/PrototypeSkill objects.
This module reads their getters and vectors; it never substitutes an effect.
All card levels and equipment placements below are artificial probes, not
player legality or server facts.  No account or device interface is present.
"""

from copy import deepcopy
from hashlib import sha256
from pathlib import Path

from .game_catalog import GameCatalog, RUNTIME_MANIFEST
from .native_battle import NativeBattle, _guard_mutation
from .native_oracle import LIBRARY_SHA256, NativeOracleError


FACTORY = 0xA3A214
CARD_SKILLS = 0x9D3814
DYNAMIC_CAST = 0xECBE60
PROTOTYPE_TYPEINFO = 0x11DABD8
ACTIVE_TYPEINFO = 0x11DA060
# These three original exec methods load parameter vector[1], call createSkill,
# and require dynamic_cast<ActiveSkill*> before executing it.  This is only the
# static reference plus type gate, not a claim that its event/chance fires.
WRAPPER_PARAM2 = {346: (0xA055B4, 368), 347: (0xA05DA4, 508),
                  348: (0xA0608C, 508)}
MECHANICS = "evidence/native-mechanics-complete-0433-20261031.json"
SOURCE_SHA256 = sha256(Path(__file__).read_bytes()).hexdigest()
LEGACY_W0_SOURCE_SHA256 = "6b579bbda1b65ea978334c7dbec03f34abbeb5e098e126a47238274c1e00489d"
SIGNED_GETTER_FIELDS = ("country", "speed", "arbitrarily")


def _signed_getter_w0(value):
    """These int getters write W0; retain its bits and decode native signed32."""
    if type(value) is not int or not 0 <= value < 1 << 32:
        raise NativeOracleError("Expected an original int getter's unsigned W0 bits")
    return value if value < 1 << 31 else value - (1 << 32)


def decode_legacy_getter_w0(report):
    """Derive signed fields from the retained v1 run; never execute native code.

    The original source hashes, failure and counts stay under ``report``. The
    outer provenance distinguishes this postprocessor from native execution.
    Only the exact v1 getter schema/source is accepted, preventing double
    decoding or a silently broadened transformation.
    """
    if (not isinstance(report, dict)
            or report.get("kind") != "native_construction_and_reference_capabilities"
            or report.get("sources_changed_during_run") is not False
            or not any(isinstance(row, dict)
                       and row.get("path") == "src/sanguo/native_capabilities.py"
                       and row.get("sha256") == LEGACY_W0_SOURCE_SHA256
                       for row in report.get("sources_at_execution_start", []))):
        raise NativeOracleError("Signed derivation requires the exact retained v1 native source")
    derived = deepcopy(report)
    counts = {field: {"profiles": 0, "changed": 0, "unchanged": 0}
              for field in SIGNED_GETTER_FIELDS}

    def walk(value):
        if isinstance(value, dict):
            if "native_getters" in value:
                getters = value["native_getters"]
                expected = set(SIGNED_GETTER_FIELDS) | {
                    "female", "matches_factions_0_to_3", "matches_genders_0_to_1"}
                if not isinstance(getters, dict) or set(getters) != expected:
                    raise NativeOracleError("Legacy native getter schema differs from the audited v1")
                for field in SIGNED_GETTER_FIELDS:
                    original = getters[field]
                    decoded = _signed_getter_w0(original)
                    getters[field] = decoded
                    counts[field]["profiles"] += 1
                    counts[field]["changed" if decoded != original else "unchanged"] += 1
            for child in value.values():
                walk(child)
        elif isinstance(value, list):
            for child in value:
                walk(child)

    walk(derived)
    if not counts["arbitrarily"]["profiles"]:
        raise NativeOracleError("Legacy report contains no native getter profiles")
    return {"schema_version": "1.0", "kind": "derived_signed_native_capabilities",
            "native_execution_repeated": False,
            "native_execution_source_sha256": LEGACY_W0_SOURCE_SHA256,
            "postprocessor_source_sha256": SOURCE_SHA256,
            "transformation": "unsigned W0 bits to signed32 for only country/speed/arbitrarily",
            "field_counts": counts, "report": derived}


def file_record(path, *, root):
    path, root = Path(path).resolve(), Path(root).resolve()
    raw = path.read_bytes()
    return {"path": path.relative_to(root).as_posix(), "bytes": len(raw),
            "sha256": sha256(raw).hexdigest()}


def reference_inventory(catalog):
    """Preserve literal references.  Whitespace/empty text is not repaired here."""
    edges = []
    for identifier in sorted(catalog.cards, key=int):
        card = catalog.card(identifier)
        for group, refs in card["skill_groups"].items():
            for index, row in enumerate(refs):
                edges.append({"kind": "card_star_skill", "owner": identifier,
                    "group": group, "index": index, "target": row["skill_id"],
                    "resolved_literal": row["status"] == "resolved", "source": row["source"]})
    for identifier, skin in catalog.skins.items():
        for index, child in enumerate(skin["children"]):
            if child["tag"] == "Skill":
                target = child["attributes"].get("ID")
                edges.append({"kind": "skin_skill", "owner": identifier, "index": index,
                    "target": target, "resolved_literal": target in catalog.skills,
                    "source": skin["source"]})
    for kind, rows in (("inscription_skill", catalog.inscriptions), ("rune_skill", catalog.runes)):
        for identifier, row in rows.items():
            if identifier == "0":
                continue  # Explicit unequipped sentinel, not a missing effect.
            edges.append({"kind": kind, "owner": identifier, "target": identifier,
                "resolved_literal": identifier in catalog.skills, "source": row["source"]})
    wrappers, summons = [], []
    for identifier in sorted(catalog.skills, key=int):
        row = catalog.skill(identifier)
        prototype = int(row["prototype"])
        if prototype in WRAPPER_PARAM2:
            raw = row["params"].get("param2")
            target = str(int(raw)) if raw is not None else None
            wrappers.append({"skill_id": identifier, "prototype": prototype,
                "target_skill_id": target, "target_defined": target in catalog.skills,
                "parameter": "param2", "source": row["source"],
                "producer_exec_va": hex(WRAPPER_PARAM2[prototype][0])})
        if prototype == 94:
            target = str(int(row["params"]["param2"]))
            summons.append({"skill_id": identifier, "prototype": prototype,
                "kind": "fixed_card", "target_card_id": target,
                "target_defined": target in catalog.cards, "source": row["source"],
                "definition_source": "evidence/native-mechanics-0433-20261031.json#native:summon_card_construction"})
        if prototype == 98:
            group = int(row["params"]["param2"])
            if group > 9:
                nodes = [n for n in catalog.document("CardPool")
                         if n.tag == "Conjure" and n.get("type") == str(group)]
                ids = [n.get("id") for pool in nodes for n in pool if n.tag == "Card"]
                summons.append({"skill_id": identifier, "prototype": prototype,
                    "kind": "explicit_conjure_pool", "pool": group, "target_card_ids": ids,
                    "target_defined": bool(ids) and all(i in catalog.cards for i in ids),
                    "source": row["source"],
                    "definition_source": "evidence/native-mechanics-0433-20261031.json#native:conjure_pool11"})
            else:
                summons.append({"skill_id": identifier, "prototype": prototype,
                    "kind": "runtime_filtered_card_candidates", "pool_or_filter": group,
                    "target_defined": None, "source": row["source"],
                    "status": "candidate_filter_not_enumerated_in_this_audit"})
    memberships = []
    for identifier, rows in catalog.pool_memberships.items():
        for row in rows:
            memberships.append({"card_id": identifier, "defined": identifier in catalog.cards,
                "resource": row["resource"], "pool_tag": row["pool_tag"],
                "source": row["source"]})
    return {"literal_skill_edges": edges, "wrapper_param2_edges": wrappers,
        "pool_card_edges": memberships, "summon_edges": summons,
        "unresolved_literal_skill_edges": [r for r in edges if not r["resolved_literal"]],
        "undefined_pool_cards": [r for r in memberships if not r["defined"]],
        "undefined_wrapper_skills": [r for r in wrappers if not r["target_defined"]],
        "undefined_fixed_summon_targets": [r for r in summons if r["target_defined"] is False],
        "limits": ["Only XML structural IDs and the listed original wrapper parameter producers are typed.",
            "Other skill parameters are not guessed to be Card/Skill IDs.",
            "Copy/target-dependent wrappers remain runtime-dependent; this finite reference graph is not all possible battle branches."]}


class NativeCapabilities(NativeBattle):
    """Additional read-only getters around original constructors, no core patch."""

    @_guard_mutation
    def input_skill_list(self, card):
        if card not in self.cards:
            raise NativeOracleError("Skill getter requires an owned native Card")
        result = self.oracle.allocate(24)
        self.oracle.uc.reg_write(self.oracle.regs.UC_ARM64_REG_X8, result)
        self._call(CARD_SKILLS, card)
        count = self.oracle.read64(result + 16)
        if count > 64:
            raise NativeOracleError("Card skill-list read budget exceeded")
        node, previous = self.oracle.read64(result + 8), result
        values, allocations = [], []
        for _ in range(count):
            if not node or node == result or node in allocations or node % 8:
                raise NativeOracleError("Invalid/cyclic Card skill list")
            if self.oracle.read64(node) != previous:
                raise NativeOracleError("Broken Card skill-list backlink")
            values.append(self.oracle.read32(node + 16, signed=True))
            allocations.append(node)
            previous, node = node, self.oracle.read64(node + 8)
        if node != result or self.oracle.read64(result) != previous:
            raise NativeOracleError("Card skill-list length/end mismatch")
        # The original function returns an owned std::list<int>.  Its nodes have
        # no nontrivial value destructor; free only these just-returned nodes.
        for node in allocations:
            self._call(0x685C50, node)
        return values

    @_guard_mutation
    def factory_snapshot(self, identifier, owner):
        if type(identifier) is not int or not 1 <= identifier < 1 << 31:
            raise NativeOracleError("Skill factory ID must be a positive signed32 int")
        config = self.get_config("CardSkill.xml", identifier)
        if not config:
            raise NativeOracleError("Factory skill ID is not defined")
        pointer = self._call(FACTORY, self.config, identifier, owner)
        if not pointer:
            return {"skill_id": identifier, "status": "native_factory_null"}
        if self.oracle.read64(pointer + 0x30) != config:
            raise NativeOracleError("Factory attached a different SkillConfig")
        params = self._int_vector(pointer + 0x40)
        if params != self.skill_config_snapshot(identifier)["params"]:
            raise NativeOracleError("Factory parameter vector differs from SkillConfig")
        active = self._call(DYNAMIC_CAST, pointer,
            self.oracle.BASE + PROTOTYPE_TYPEINFO, self.oracle.BASE + ACTIVE_TYPEINFO, 0)
        return {"skill_id": identifier, "status": "native_factory_nonnull",
            "prototype": self.oracle.read32(pointer + 8, signed=True),
            "priority": self.oracle.read32(pointer + 12, signed=True),
            "params_readback_equal": True,
            "active_type": bool(active)}

    @_guard_mutation
    def random_summon_candidates(self, group, rarity_filter, sex_filter):
        """Run the original Proto98 candidate getter with a read-only PC hook.

        Its three integer arguments come directly from exec's p2/p3/p4.  The
        hook observes the completed vector, without replacing the filter/RNG.
        A real initialized BattleLogic supplies the explicit byte tape.
        """
        if self.logic is None or not self.started:
            raise NativeOracleError("Candidate getter requires initialized native logic")
        if any(type(v) is not int or not -(1 << 31) <= v < 1 << 31
               for v in (group, rarity_filter, sex_filter)):
            raise NativeOracleError("Candidate getter needs three explicit signed32 parameters")
        snapshots = []

        def observe(machine, pc, size, context):
            stack = machine.reg_read(self.oracle.regs.UC_ARM64_REG_SP)
            begin = self.oracle.read64(stack + 0x20)
            end = self.oracle.read64(stack + 0x28)
            if end < begin or (end-begin) % 0xF0 or (end-begin)//0xF0 > 477:
                raise NativeOracleError("Native candidate vector layout/budget mismatch")
            snapshots.append([self.oracle.read32(p + 0x30, signed=True)
                              for p in range(begin, end, 0xF0)])

        hook = self.oracle.uc.hook_add(self.oracle.uc_api.UC_HOOK_CODE, observe,
            begin=self.oracle.BASE + 0xA39C9C, end=self.oracle.BASE + 0xA39C9C)
        try:
            chosen = self._call(0xA39A48, self.config, self.logic, group, rarity_filter, sex_filter)
            chosen &= 0xFFFFFFFF
            chosen = chosen if chosen < 1 << 31 else chosen - (1 << 32)
        finally:
            self.oracle.uc.hook_del(hook)
        if len(snapshots) != 1:
            raise NativeOracleError("Native candidate observation point not reached exactly once")
        candidates = snapshots[0]
        if (candidates and chosen not in candidates) or (not candidates and chosen > 0):
            raise NativeOracleError("Native choice is outside its observed candidate vector")
        return {"params_p2_p3_p4": [group, rarity_filter, sex_filter],
            "candidate_card_ids": candidates, "chosen_card_id": chosen,
            "scope": "native getter/type closure; no summon/event/chance execution"}


def _card_probe(battle, catalog, identifier, stars, *, inscription=0, rune=0, skin=0, extra=()):
    card = battle.create_card(identifier, 70, stars, blessing1=inscription, blessing2=rune, skin=skin)
    inputs = battle.input_skill_list(card)
    if extra:
        opponent = battle.create_card(220, 70, 3)
        battle.initialize_battle([card], [opponent], tape=bytes([1]), max_turns=2,
            wall_hp=(100000, 100000), extra_skills=(tuple(extra), ()), strategies=(None, None))
        down = battle.oracle.read64(battle.logic)
        instance = battle._pointer_deque(down + 8)[0]
    else:
        instance = battle.create_battle_card(card)
    snap = battle.card_snapshot(instance)
    expected_input = list(inputs) + list(extra)
    actual = snap.pop("skills")
    if any(row is None for row in actual):
        raise NativeOracleError("BattleCard retained a null skill pointer")
    actual_ids = [row["skill_id"] for row in actual]
    if any(value < 1 or str(value) not in catalog.skills for value in expected_input):
        raise NativeOracleError("Native getter references an undefined/nonpositive skill ID")
    configured = expected_input
    # Null factory IDs are retained as omissions, never converted to no-op.
    null_ids = [value for value in configured if catalog.skills[str(value)]["attributes"]["Prototype"] == "499"]
    expected = sorted((value for value in configured if value not in null_ids),
        key=lambda value: catalog.skill(value)["priority"])
    if actual_ids != expected:
        raise NativeOracleError("Native initialized skill order differs from getter/factory mapping")
    return {"card_id": identifier, "stars": stars, "input_skill_ids": inputs,
        "extra_skill_ids": list(extra), "initialized_skill_ids": actual_ids,
        "factory_null_omissions": null_ids,
        "native_getters": {"country": _signed_getter_w0(battle._call(0x9D3430, card)),
            "speed": _signed_getter_w0(battle._call(0x9D36C0, card)), "female": bool(battle._call(0x9D3574, card)),
            "matches_factions_0_to_3": [bool(battle._call(0x9DB414, instance, i)) for i in range(4)],
            "matches_genders_0_to_1": [bool(battle._call(0x9DB470, instance, i)) for i in range(2)],
            "arbitrarily": _signed_getter_w0(battle._call(0x9DB4DC, instance))},
        "stats": {key: snap[key] for key in ("attack", "hp", "max_hp")}}


def audit_native_capabilities(library, repository, *, manifest=RUNTIME_MANIFEST, progress=None):
    """Construct all template/star profiles, equipment inputs, and selected skills.

    No battle is stepped. Each candidate starts from the same verified config
    checkpoint so a constructor side effect cannot contaminate the next probe.
    Failures are retained in the report and prevent ``construction_complete``.
    """
    root = Path(repository).resolve()
    catalog = GameCatalog(manifest, repo_root=root)
    source_paths = (str(manifest), MECHANICS, "src/sanguo/native_battle.py",
        "src/sanguo/native_oracle.py", "src/sanguo/game_catalog.py", "src/sanguo/native_capabilities.py")
    source_start = [file_record(root / p, root=root) for p in source_paths]
    battle = NativeCapabilities(library, root, manifest=manifest, observe=False)
    battle.load_combat_config()
    baseline = battle.checkpoint()
    failures, cards, factory, equipment, summon_candidates = [], [], [], [], []

    def run_case(kind, identity, callback):
        battle.restore(baseline)
        try:
            return callback()
        except Exception as exc:
            failures.append({"kind": kind, "identity": identity,
                "exception": type(exc).__name__, "reason": str(exc),
                "native_failure": battle.failure})
            return None

    for index, identifier in enumerate(sorted(catalog.cards, key=int), 1):
        row = {"card_id": int(identifier), "guide_listed": identifier in catalog.guide_ids,
            "encounter_referenced": bool(catalog.card_encounters[identifier]),
            "pool_referenced": bool(catalog.pool_memberships.get(identifier)), "stars": []}
        for stars in range(1, int(catalog.cards[identifier]["attributes"]["maxstar"]) + 1):
            outcome = run_case("card_star", [int(identifier), stars],
                lambda: _card_probe(battle, catalog, int(identifier), stars))
            if outcome is not None:
                row["stars"].append(outcome)
        cards.append(row)
        if progress and index % 100 == 0:
            progress({"stage": "card_templates", "checked": index, "failures": len(failures)})

    for index, identifier in enumerate(sorted(catalog.skills, key=int), 1):
        def make_skill():
            card = battle.create_card(10, 70, 5)
            owner = battle.create_battle_card(card)
            value = battle.factory_snapshot(int(identifier), owner)
            expected = int(catalog.skills[identifier]["attributes"]["Prototype"])
            value["prototype"] = value.get("prototype", expected)
            if value["prototype"] != expected:
                raise NativeOracleError("Factory prototype mismatch")
            if (value["status"] == "native_factory_null") != (expected == 499):
                raise NativeOracleError("Factory null routing differs from frozen 507-route inventory")
            return value
        outcome = run_case("skill_factory", int(identifier), make_skill)
        if outcome is not None:
            factory.append(outcome)
        if progress and index % 1000 == 0:
            progress({"stage": "selected_skill_factories", "checked": index, "failures": len(failures)})

    for kind, rows in (("inscription", catalog.inscriptions), ("rune", catalog.runes), ("skin", catalog.skins)):
        for identifier in sorted(rows, key=int):
            if kind == "inscription" and identifier == "0":
                continue
            owner_id = int(rows[identifier]["attributes"]["cardid"]) if kind == "skin" else 10
            kwargs = {kind: int(identifier)}
            outcome = run_case(kind, int(identifier),
                lambda: _card_probe(battle, catalog, owner_id, 5, **kwargs))
            equipment.append({"kind": kind, "id": int(identifier), "result": outcome})

    # Layered replacement/append is a synthetic constructor input.  The frozen
    # extra adapter is separately probed and may fail; never repair its iterator
    # by a host write or label the failed operation a successful no-op.
    layered_equipment = run_case("layered_equipment", 1, lambda: _card_probe(battle, catalog, 10, 5,
        skin=1, inscription=2000, rune=6708))
    layered = run_case("layered_synthetic", 1, lambda: _card_probe(battle, catalog, 10, 5,
        skin=1, inscription=2000, rune=6708, extra=(332, 6709)))
    closure = reference_inventory(catalog)
    groups = {}
    for identifier in sorted(catalog.skills, key=int):
        skill = catalog.skill(identifier)
        if int(skill["prototype"]) == 98:
            key = tuple(int(skill["params"][f"param{i}"]) for i in (2, 3, 4))
            groups.setdefault(key, []).append(int(identifier))
    for parameters, ids in groups.items():
        def observe_candidates():
            down, up = battle.create_card(10, 70, 5), battle.create_card(220, 70, 3)
            battle.initialize_battle([down], [up], tape=bytes([1]), max_turns=2,
                wall_hp=(100000, 100000), strategies=(None, None))
            value = battle.random_summon_candidates(*parameters)
            if any(str(i) not in catalog.cards for i in value["candidate_card_ids"]):
                raise NativeOracleError("Native summon candidate is outside loaded card table")
            value["skill_ids"] = ids
            return value
        outcome = run_case("summon_candidates", list(parameters), observe_candidates)
        if outcome is not None:
            summon_candidates.append(outcome)
    by_skill = {str(r["skill_id"]): r for r in factory}
    for edge in closure["wrapper_param2_edges"]:
        target = by_skill.get(edge["target_skill_id"])
        edge["native_target_status"] = target["status"] if target else "not_constructed"
        edge["native_active_type_gate"] = target.get("active_type") if target else None
    profiles = {(str(card["card_id"]), f'Skills_{p["stars"]}'): p
                for card in cards for p in card["stars"]}
    closure["literal_anomaly_native_profiles"] = []
    for edge in closure["unresolved_literal_skill_edges"]:
        if edge["kind"] == "card_star_skill":
            p = profiles.get((edge["owner"], edge["group"]))
            closure["literal_anomaly_native_profiles"].append({"card_id": edge["owner"],
                "group": edge["group"], "raw_literal": edge["target"],
                "native_getter_skill_ids": p["input_skill_ids"] if p else None,
                "scope": "observed native loader/getter result; source XML remains unchanged"})
    constructed_ids = {r["skill_id"] for r in factory if r["status"] == "native_factory_nonnull"}
    attached_ids = {i for card in cards for p in card["stars"] for i in p["initialized_skill_ids"]}
    attached_ids.update(i for row in equipment if row["result"] for i in row["result"]["initialized_skill_ids"])
    counts = {"cards": len(catalog.cards), "guide_cards": len(catalog.guide_ids),
        "non_guide_cards": len(set(catalog.cards) - catalog.guide_ids),
        "star_profiles_requested": sum(int(v["attributes"]["maxstar"]) for v in catalog.cards.values()),
        "star_profiles_completed": sum(len(v["stars"]) for v in cards),
        "selected_skills": len(catalog.skills), "raw_skill_rows": len(catalog.skill_records),
        "factory_completed": len(factory), "factory_nonnull": sum(r["status"] == "native_factory_nonnull" for r in factory),
        "factory_null": sum(r["status"] == "native_factory_null" for r in factory),
        "nonnull_selected_prototypes": len({r["prototype"] for r in factory if r["status"] == "native_factory_nonnull"}),
        "distinct_attached_skill_ids": len(attached_ids),
        "factory_only_skill_ids": len(constructed_ids - attached_ids),
        "equipment_profiles_requested": len(equipment),
        "equipment_profiles_completed": sum(r["result"] is not None for r in equipment),
        "summon_candidate_parameter_groups_requested": len(groups),
        "summon_candidate_parameter_groups_completed": len(summon_candidates),
        "failures": len(failures), "battle_microsteps_run_in_this_audit": 0}
    source_changed = source_start != [file_record(root / p, root=root) for p in source_paths]
    return {"schema_version": "1.0", "kind": "native_construction_and_reference_capabilities",
        "domain": "hypothesis", "game_validated": False,
        "scope": catalog.scope, "input_policy": {"level": 70, "stars": "1..each CardConfig.maxstar",
            "base_slots": "explicit zero inscription/rune/skin", "equipment_owner": "Card10 except Skin.cardid",
            "legality_claimed": False, "checkpoint_isolation": "verified eight-table config restored before each case"},
        "sources_at_execution_start": source_start,
        "sources_changed_during_run": source_changed,
        "library_sha256": LIBRARY_SHA256,
        "counts": counts, "construction_complete": not failures and not source_changed,
        "cards": cards, "factory": factory, "equipment": equipment,
        "layered_equipment_profile": layered_equipment,
        "layered_synthetic_profile": layered, "reference_closure": closure,
        "native_summon_candidates": summon_candidates, "failures": failures,
        "limits": ["Constructor/getter/type-gate results are not exec/onTrigger/effect-success coverage.",
            "Synthetic probes only; layered extra and candidate getters use original initialized BattlePlayers/logic without stepping a battle.",
            "Config maxstar is an input domain, not player legality or ownership.",
            "Factory-null 499 is recorded as unavailable, never as a generic noop/nonbattle proof.",
            "Unreferenced/empty templates are not labelled noncombat without a proven consumer.",
            "Target-dependent copies, wrapper event/chance branches and server equivalence remain outside this audit."]}
