"""Version-bounded player inputs and native loadout constraints.

This is a constraint model, not an acquisition/ownership oracle.  Enemy and
summoned cards must not be restricted by player progression constraints.
"""

from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

from .native_oracle import LIBRARY_SHA256, NativeOracleError


SOURCE = {"file": "src/sanguo/loadout_model.py", "sha256": sha256(Path(__file__).read_bytes()).hexdigest()}
FIELDS = {"card_id", "level", "stars", "inscription_skill_id", "rune_skill_id", "skin_id", "evolve", "input_source"}
CONFLICT_FUNCTIONS = {"inscription": 0xA3B26C, "rune": 0xA3B6C8}
MECHANISM_EVIDENCE = "evidence/native-loadout-legality-0433-20261031.json"
MECHANISM_EVIDENCE_SHA256 = "d6b929e064ff90c52ab1e9d1ea79577084b415fe3078b9b1c82ebe9b1e9e878c"
# This bound prevents signed32 arithmetic overflow; it is not a game cap.
MAX_EVOLVE_ARITHMETIC_DOMAIN = ((1 << 31) - 1 - 20) // 10


class LoadoutError(ValueError):
    pass


def validate_player_input(value):
    if not isinstance(value, dict) or set(value) != FIELDS:
        raise LoadoutError("Player input requires exactly: " + ", ".join(sorted(FIELDS)))
    for key in FIELDS - {"input_source", "evolve"}:
        minimum = 1 if key in {"card_id", "level", "stars"} else 0
        if type(value[key]) is not int or not minimum <= value[key] < (1 << 31):
            raise LoadoutError(key + " requires a signed32 nonnegative integer (identity/level/stars positive)")
    if value["evolve"] is not None and (type(value["evolve"]) is not int or
            not 0 <= value["evolve"] <= MAX_EVOLVE_ARITHMETIC_DOMAIN):
        raise LoadoutError("evolve requires an explicit nonnegative integer in the safe arithmetic domain, or null")
    if not isinstance(value["input_source"], str) or not value["input_source"].strip():
        raise LoadoutError("input_source must identify the supplied player-instance evidence or artificial fixture")


class LoadoutModel:
    def __init__(self, catalog):
        self.catalog = catalog
        evidence_bytes = (catalog.repo / MECHANISM_EVIDENCE).read_bytes()
        if sha256(evidence_bytes).hexdigest() != MECHANISM_EVIDENCE_SHA256:
            raise LoadoutError("Loadout mechanism receipt differs from the frozen audit")
        evidence = json.loads(evidence_bytes.decode("utf-8"))
        if evidence["library"]["sha256"] != LIBRARY_SHA256 or catalog.provenance["manifest_sha256"] not in {
                row["manifest_sha256"] for row in evidence["snapshots"]}:
            raise LoadoutError("Loadout rules are not bound to this native library/configuration profile")
        matches = [(node, path) for node, path, _ in catalog.locations["assets/config/CommonConfig.xml"]
                   if node.tag == "MaxEvolveTimes"]
        if len(matches) != 1:
            raise LoadoutError("A unique configured MaxEvolveTimes is required")
        node, path = matches[0]
        self.max_evolve = int(node.attrib["value"])
        if not 0 <= self.max_evolve <= MAX_EVOLVE_ARITHMETIC_DOMAIN:
            raise LoadoutError("Configured evolve cap is outside the supported arithmetic domain")
        self.evolve_source = {"member": "assets/config/CommonConfig.xml", "node_path": path,
                              "client_cap_compare_va": "0x82f150"}

    def assess(self, value):
        """Check supported player constraints without promoting to legal/owned.

        Card.parseFromJson writes JSON ``evolve`` at +0x30.  getMaxLevel reads
        that field and returns 20+10*evolve.  Card.makeInfo's six fields do not
        provide evolve, so its freshly constructed zero is not player evidence.
        """
        validate_player_input(value)
        checks = []

        def check(name, passed, **details):
            checks.append({"constraint": name, "passed": passed, **details})

        card = self.catalog.cards.get(str(value["card_id"]))
        check("configured_card_id", card is not None)
        if card is not None:
            maximum = int(card["attributes"]["maxstar"])
            check("configuration_maxstar", value["stars"] <= maximum,
                  requested=value["stars"], maximum=maximum, source=deepcopy(card["source"]))
        if value["evolve"] is None:
            check("player_level_ceiling", None, value=None, reason="Explicit Card.parseFromJson evolve input is missing.")
            check("client_evolve_cap", None, maximum=self.max_evolve, source=deepcopy(self.evolve_source))
        else:
            maximum = 20 + 10 * value["evolve"]
            check("player_level_ceiling", value["level"] <= maximum,
                  requested=value["level"], maximum=maximum, evolve=value["evolve"],
                  native_getter_va="0x9d341c", native_parse_evolve_store_va="0x9d4da8")
            check("client_evolve_cap", value["evolve"] <= self.max_evolve,
                  requested=value["evolve"], maximum=self.max_evolve, source=deepcopy(self.evolve_source))
        skin = self.catalog.skins.get(str(value["skin_id"])) if value["skin_id"] else None
        check("skin_configuration_relationship", not value["skin_id"] or
              (skin is not None and skin["attributes"].get("cardid") == str(value["card_id"])),
              skin_id=value["skin_id"], source=deepcopy(skin["source"]) if skin else None)
        if value["skin_id"] and card is not None:
            check("skin_client_maxstar_gate", value["stars"] >= int(card["attributes"]["maxstar"]),
                  requested_stars=value["stars"], required_stars=int(card["attributes"]["maxstar"]),
                  native_compare_va="0x81e0d4..0x81e0e0")
        for field, table in (("inscription_skill_id", self.catalog.inscriptions), ("rune_skill_id", self.catalog.runes)):
            identifier = value[field]
            row = table.get(str(identifier)) if identifier else None
            check(field + "_table_membership", identifier == 0 or row is not None,
                  skill_id=identifier, source=deepcopy(row["source"]) if row else None)
            skill = self.catalog.skills.get(str(identifier)) if identifier else None
            check(field + "_skill_definition", identifier == 0 or
                  (skill is not None and not skill.get("ambiguous")), skill_id=identifier)
            if identifier and row is not None:
                required_evolve = int(row["attributes"]["rare"]) + (-1 if field == "inscription_skill_id" else 5)
                check(field + "_client_evolve_gate", None if value["evolve"] is None else value["evolve"] >= required_evolve,
                      required_evolve=required_evolve, actual_evolve=value["evolve"], source=deepcopy(row["source"]))
                if field == "rune_skill_id" and card is not None:
                    check("rune_client_maxstar_gate", value["stars"] >= int(card["attributes"]["maxstar"]),
                          requested_stars=value["stars"], required_stars=int(card["attributes"]["maxstar"]),
                          native_compare_va="0x84d6a0..0x84d6c0")
        violations = [row for row in checks if row["passed"] is False]
        return {"kind": "player_loadout_constraint_assessment", "domain": "hypothesis",
                "status": "rejected" if violations else "partial", "player_legal": None,
                "all_known_constraints_passed": not violations,
                "input": deepcopy(value), "scope": deepcopy(self.catalog.scope),
                "configuration_manifest_sha256": self.catalog.provenance["manifest_sha256"],
                "mechanism_evidence": {"file": MECHANISM_EVIDENCE, "sha256": MECHANISM_EVIDENCE_SHA256},
                "source": dict(SOURCE), "checks": checks,
                "violations": [row["constraint"] for row in violations],
                "unknown": ["player acquisition/ownership and deck/mode legality",
                            "progression/attachment costs and server acceptance",
                            "full UI equip gates and server acceptance",
                            "live configuration/code equivalence"],
                "limitations": ["Inscription/rune table membership is not a proof that a player can equip them.",
                                "Native conflict queries are separate raw getter results, not complete UI equip acceptance.",
                                "Do not apply player level/star constraints to enemy or summoned-card overrides."]}

    def native_conflict(self, backend, *, candidate_slot, card_id, stars, existing_skill_id, candidate_skill_id):
        """Execute the slot-specific real conflict getter with validated inputs.

        Zero candidates and missing SkillConfigs return false natively.  Reject
        absent nonzero definitions first so false cannot masquerade as valid.
        Neither slot assignment nor UI acceptance is inferred from this getter.
        """
        if backend.failure is not None:
            raise NativeOracleError("Cannot query a failed native VM")
        if not backend.combat_readiness or not backend.combat_readiness.get("passed"):
            raise NativeOracleError("Native loadout query requires validated combat configuration")
        if backend.provider.manifest_sha256 != self.catalog.provenance["manifest_sha256"]:
            raise LoadoutError("Native query and player constraint catalog use different manifests")
        if not isinstance(candidate_slot, str) or candidate_slot not in CONFLICT_FUNCTIONS:
            raise LoadoutError("candidate_slot must explicitly name inscription or rune")
        for name, number, minimum in (("card_id", card_id, 1), ("stars", stars, 1),
                ("existing_skill_id", existing_skill_id, 0), ("candidate_skill_id", candidate_skill_id, 1)):
            if type(number) is not int or not minimum <= number < (1 << 31):
                raise LoadoutError(name + " is outside the explicit signed32 input domain")
        card = self.catalog.cards.get(str(card_id))
        if card is None or stars > int(card["attributes"]["maxstar"]):
            raise LoadoutError("Unknown CardID or star exceeds the configured player maxstar")
        for identifier in (existing_skill_id, candidate_skill_id):
            if identifier and (str(identifier) not in self.catalog.skills or
                               self.catalog.skills[str(identifier)].get("ambiguous")):
                raise LoadoutError("Missing or ambiguous native conflict SkillID")
        candidate_table, existing_table = (self.catalog.inscriptions, self.catalog.runes) if candidate_slot == "inscription" else (self.catalog.runes, self.catalog.inscriptions)
        if str(candidate_skill_id) not in candidate_table or (existing_skill_id and str(existing_skill_id) not in existing_table):
            raise LoadoutError("Conflict inputs must belong to the candidate slot and the opposite existing slot")
        function = CONFLICT_FUNCTIONS[candidate_slot]
        outcome = backend._call(function, backend.config, card_id, stars,
                                existing_skill_id, candidate_skill_id)
        if outcome not in (0, 1):
            raise NativeOracleError("Native conflict getter returned a non-boolean result")
        return {"kind": "native_slot_conflict_query", "candidate_slot": candidate_slot, "function_va": hex(function),
                "card_id": card_id, "stars": stars, "existing_skill_id": existing_skill_id,
                "candidate_skill_id": candidate_skill_id, "native_conflict": bool(outcome),
                "configuration_manifest_sha256": self.catalog.provenance["manifest_sha256"],
                "player_legal": None,
                "scope": "original client getter; not full UI equip gates or server acceptance"}
