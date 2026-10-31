"""Execute the frozen legacy encounter loader and its initialization RNG.

This is a source-addressed native descriptor generator.  Its optional battle
bridge is an explicitly attributed experiment, not proof of the missing
client/server CardLevelInfo -> runtime Card producer.  No legacy coverage is
silently promoted, and missing rune/skin/side inputs have no host defaults.
"""

from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from .encounter_model import EncounterModel
from .native_battle import NativeBattle
from .native_oracle import NativeOracleError


BATTLEINFO_LOAD = 0xA503E8
CARDLEVEL_GETCARD = 0xA4FC9C
XML_LOAD = 0x6ED838
XML_FIRST = 0xBB25B8
XML_NEXT = 0xBB2780
RAND_RETURN_VAS = (0xA4FDAC, 0xA4FDFC)
CARDLEVEL_SIZE = 0x48
MODULE_SHA256 = sha256(Path(__file__).read_bytes()).hexdigest()
XML_DELETING_DTOR = 0xBB6518
XML_DELETING_DTOR_BYTES = 36
XML_DELETING_DTOR_SHA256 = "3e9d80aa8c40c0ca9b005515c9352a6538974057ec66e3826769df176bca8de3"
XML_DESTRUCTOR_BUDGET = 20_000_000


class NativeEncounterError(ValueError):
    pass


class NativeEncounterBattle(NativeBattle):
    """Frozen combat implementation, with one bounded XML-cleanup budget change.

    The complete LevelInfo XML can exceed the base wrapper's default 2M
    instructions during its original deleting destructor. Only that exact,
    hashed non-combat entry gets 20M when no explicit budget was supplied.
    No original function or effect is replaced; all other calls are unchanged.
    """

    def __init__(self, *args, **kwargs):
        self.xml_destructor_budget_calls = []
        super().__init__(*args, **kwargs)
        raw = bytes(self.oracle.uc.mem_read(self.oracle.BASE + XML_DELETING_DTOR, XML_DELETING_DTOR_BYTES))
        if sha256(raw).hexdigest() != XML_DELETING_DTOR_SHA256:
            raise NativeEncounterError("XML deleting destructor differs from the audited function")
        self.boundaries.append({"kind": "bounded_host_instruction_budget", "function_va": hex(XML_DELETING_DTOR),
            "function_sha256": XML_DELETING_DTOR_SHA256, "instruction_limit": XML_DESTRUCTOR_BUDGET,
            "source_sha256": MODULE_SHA256, "scope": "only default-budget calls to the original XMLDocument deleting destructor",
            "reason": "Full LevelInfo XML destruction exceeded 2M; no combat budget was changed"})

    def _call(self, target, *arguments, **options):
        if target == XML_DELETING_DTOR and "instruction_limit" not in options:
            options["instruction_limit"] = XML_DESTRUCTOR_BUDGET
            self.xml_destructor_budget_calls.append({"target": hex(target), "instruction_limit": XML_DESTRUCTOR_BUDGET})
        return super()._call(target, *arguments, **options)


def _integer(value, where, *, minimum=0):
    if type(value) is not int or not minimum <= value < 1 << 31:
        raise NativeEncounterError(where + " requires an explicit signed32 integer")
    return value


def _segments(path):
    if not isinstance(path, str):
        raise NativeEncounterError("An indexed native XML path is required")
    parts = re.findall(r"/([A-Za-z_][A-Za-z_0-9.-]*)\[([1-9][0-9]*)\]", path)
    if not parts or "".join(f"/{tag}[{number}]" for tag, number in parts) != path:
        raise NativeEncounterError("Malformed indexed native XML path")
    return parts


class NativeEncounter:
    """Original BattleInfo.load/getCard, with a finite independent libc tape."""

    def __init__(self, battle, model=None):
        self.battle = battle
        self.model = model or EncounterModel()
        if battle.provider.manifest_sha256 != self.model.catalog.provenance["manifest_sha256"]:
            raise NativeEncounterError("Encounter/native configuration manifests differ")
        if "rand" not in battle.oracle.imports or "rand" in battle.oracle.stub_handlers:
            raise NativeEncounterError("The isolated libc rand boundary is unavailable/already supplied")
        self.documents = {}
        self.resolutions = []
        self.active = None
        self.failure = None
        self.rand_values = []
        self.rand_position = 0
        self.rand_calls = []
        # An import provider, not an override of getCard or a skill function.
        # Register it before taking checkpoints; only its two known callers may
        # consume values and an exhausted tape never wraps or returns zero.
        battle.oracle.stub_handlers["rand"] = self._rand
        battle.boundaries.append({"kind": "explicit_initialization_rng", "symbol": "rand",
            "provider": "sanguo.native_encounter", "source_sha256": MODULE_SHA256,
            "allowed_return_vas": [hex(v) for v in RAND_RETURN_VAS],
            "semantics": "finite explicit libc-return values; no seed generation or wrap; distinct from BattleRandom"})

    def _usable(self):
        if self.failure or self.battle.failure:
            raise NativeEncounterError("Native encounter session failed; restore a same-owner checkpoint")

    def _rand(self, oracle, arguments):
        return_va = oracle.uc.reg_read(oracle.regs.UC_ARM64_REG_LR) - oracle.BASE
        if self.active is None or return_va not in RAND_RETURN_VAS:
            raise NativeOracleError("libc rand requested outside the two active CardLevelInfo.getCard callsites")
        if self.rand_position >= len(self.rand_values):
            raise NativeOracleError("Explicit initialization libc rand tape exhausted; no result accepted")
        value = self.rand_values[self.rand_position]
        self.rand_calls.append({"index": self.rand_position, "value": value,
                                "return_va": hex(return_va), "instance_id": self.active})
        self.rand_position += 1
        return value

    def checkpoint(self):
        self._usable()
        if self.active is not None:
            raise NativeEncounterError("Cannot checkpoint during native descriptor selection")
        state = {key: deepcopy(value) for key, value in self.__dict__.items()
                 if key not in ("battle", "model")}
        return {"owner": self, "battle": self.battle.checkpoint(), "state": state}

    def restore(self, checkpoint):
        if not isinstance(checkpoint, dict) or checkpoint.get("owner") is not self:
            raise NativeEncounterError("Native encounter checkpoint belongs to another session")
        self.battle.restore(checkpoint["battle"])
        battle, model = self.battle, self.model
        self.__dict__.clear()
        self.__dict__.update(deepcopy(checkpoint["state"]), battle=battle, model=model)

    def _document(self, member):
        if member in self.documents:
            return self.documents[member]
        if member not in self.model.catalog.documents:
            raise NativeEncounterError("Source member is absent from the catalog manifest")
        self.battle.provider.read(member, reason="legacy_encounter_source")
        oracle = self.battle.oracle
        unique = oracle.allocate(8)
        path = oracle.cpp_string(member)
        oracle.uc.reg_write(oracle.regs.UC_ARM64_REG_X8, unique)
        self.battle._call(XML_LOAD, path, instruction_limit=100_000_000)
        document = oracle.read64(unique)
        if not document:
            raise NativeEncounterError("Original XML loader returned no document")
        self.documents[member] = document
        return document

    def _element(self, source):
        parts = _segments(source["node_path"])
        native = self._document(source["member"])
        oracle = self.battle.oracle
        for tag, number in parts:
            name = oracle.bytes(tag.encode("ascii"))
            native = self.battle._call(XML_FIRST, native, name)
            for _ in range(int(number) - 1):
                if not native:
                    break
                native = self.battle._call(XML_NEXT, native, name)
            if not native:
                raise NativeEncounterError("Original XML parser could not traverse the exact source path")
        return native

    def _vector(self, owner, offset, stride, names):
        oracle = self.battle.oracle
        begin, end, capacity = (oracle.read64(owner + offset + delta) for delta in (0, 8, 16))
        if begin == end == capacity == 0:
            return []
        if (not 0 < begin <= end <= capacity or (end - begin) % stride
                or end - begin > 1000 * stride):
            raise NativeEncounterError("Invalid native encounter vector layout")
        return [{name: oracle.read32(pointer + index * 4, signed=True) for index, name in enumerate(names)}
                for pointer in range(begin, end, stride)]

    def _snapshot(self, pointer):
        oracle = self.battle.oracle
        return {"fields": {name: oracle.read32(pointer + index * 4, signed=True)
                           for index, name in enumerate(("id", "level", "star", "ins"))},
                "mode": oracle.read32(pointer + 0x10, signed=True),
                "random_cards": self._vector(pointer, 0x18, 20, ("id", "level", "star", "ins", "rate")),
                "random_inscriptions": self._vector(pointer, 0x30, 8, ("id", "rate"))}

    def _expected(self, card):
        node = card["raw"]
        attrs = node["attributes"]
        choices = card["random_card_candidates"]
        inscriptions = card["random_inscription_candidates"]
        mode = 2 if "id" not in attrs else (1 if inscriptions else 0)
        return mode, [row["fields"] for row in choices], [row["fields"] for row in inscriptions]

    def resolve(self, encounter_id, *, rand_values):
        """Execute native loading/selection, retaining unconsumed source fields.

        rand_values are raw nonnegative libc rand() results, not battle bytes,
        seed values or sampled candidate indices. Fixed descriptors consume no
        draw; random descriptors require exactly the values the native helper
        actually consumes. The original getCard performs all selection math.
        """
        self._usable()
        if self.battle.logic is not None or self.active is not None:
            raise NativeEncounterError("Resolve initialization before battle start and outside a selection")
        if not isinstance(rand_values, (list, tuple)):
            raise NativeEncounterError("Explicit finite initialization rand values are required")
        values = [_integer(v, "libc rand value") for v in rand_values]
        encounter = self.model.encounter(encounter_id)
        if encounter["card_parameter_binding"] != "legacy_level_descriptor":
            raise NativeEncounterError("This adapter accepts only the legacy BattleInfo producer")
        self.rand_values, self.rand_position, self.rand_calls = list(values), 0, []
        try:
            element = self._element(encounter["source"])
            oracle = self.battle.oracle
            # BattleInfo is the 24-byte libc++ vector ABI. Its empty state is
            # zero pointers; the original loader supplies each descriptor's
            # initial values from its own literal, rather than host defaults.
            vector = oracle.allocate(24)
            result = self.battle._call(BATTLEINFO_LOAD, vector, element)
            if not result & 1:
                raise NativeEncounterError("Original BattleInfo.load rejected source")
            begin, end, capacity = (oracle.read64(vector + delta) for delta in (0, 8, 16))
            if begin == end == capacity == 0:
                pointers = []
            elif not 0 < begin <= end <= capacity or (end - begin) % CARDLEVEL_SIZE:
                raise NativeEncounterError("Native BattleInfo vector layout is invalid")
            else:
                pointers = list(range(begin, end, CARDLEVEL_SIZE))
            if len(pointers) != len(encounter["cards"]):
                raise NativeEncounterError("Native/source CardLevelInfo count differs")
            rows = []
            for pointer, card in zip(pointers, encounter["cards"]):
                before = self._snapshot(pointer)
                mode, choices, inscriptions = self._expected(card)
                if (before["mode"] != mode or before["random_cards"] != choices
                        or before["random_inscriptions"] != inscriptions):
                    raise NativeEncounterError("Native candidate vectors/mode differ from source")
                if "id" in card["raw_overrides"] and before["fields"] != card["typed_fields"]:
                    raise NativeEncounterError("Native fixed descriptor fields differ from source")
                random_rows = before["random_cards"] if mode == 2 else before["random_inscriptions"]
                if mode in (1, 2):
                    rates = [r["rate"] for r in random_rows]
                    if any(v < 0 for v in rates) or sum(rates) >= 1 << 31:
                        raise NativeEncounterError("Negative/overflowing initialization rates are unsupported")
                start = self.rand_position
                self.active = card["instance_id"]
                self.battle._call(CARDLEVEL_GETCARD, pointer)
                self.active = None
                after = self._snapshot(pointer)
                if before["random_cards"] != after["random_cards"] or before["random_inscriptions"] != after["random_inscriptions"]:
                    raise NativeEncounterError("Native selection unexpectedly changed its candidate vectors")
                changed = after["fields"]
                selected = None
                if self.rand_position > start:
                    target = random_rows
                    matched = [index for index, row in enumerate(target) if (
                        all(changed[key] == row[key] for key in ("id", "level", "star", "ins")) if mode == 2
                        else changed["ins"] == row["id"])]
                    selected = {"matching_source_indices": matched}
                    if not matched:
                        raise NativeEncounterError("Native selection has no source candidate")
                unconsumed = list(card["unconsumed_attributes"]) + ["child:" + tag for tag in card["unconsumed_children"]]
                for child_index, child in enumerate(card["raw"].get("children", [])):
                    allowed = {"id", "level", "star", "ins", "rate"} if child["tag"] == "RandomCard" else (
                        {"id", "rate"} if child["tag"] == "Inscription" else set())
                    unconsumed.extend(f"{child['tag']}[{child_index}].{key}"
                                      for key in sorted(set(child["attributes"]) - allowed))
                    if child.get("children"):
                        unconsumed.append(f"{child['tag']}[{child_index}].nested_children")
                rows.append({"instance_id": card["instance_id"], "source": deepcopy(card["source"]),
                    "raw": deepcopy(card["raw"]), "native_before": before, "native_after": after,
                    "rand_consumed": self.rand_calls[start:self.rand_position], "selected_source": selected,
                    "unconsumed_source_fields": unconsumed,
                    "descriptor_resolved": changed["id"] > 0 and changed["level"] > 0 and changed["star"] > 0,
                    "runtime_card_producer_verified": False})
            if self.rand_position != len(self.rand_values):
                raise NativeEncounterError("Initialization rand tape contains unconsumed values")
            output = {"kind": "native_legacy_encounter_resolution", "domain": "hypothesis",
                "configuration_scope": deepcopy(self.model.catalog.scope),
                "manifest_sha256": self.battle.provider.manifest_sha256,
                "encounter_id": encounter_id, "source": deepcopy(encounter["source"]),
                "raw_context": deepcopy(encounter["raw"]["context"]), "cards": rows,
                "rand_values": list(self.rand_values), "rand_calls": deepcopy(self.rand_calls),
                "native_load_getcard_passed": True, "runtime_card_producer_verified": False,
                "source_module_sha256": MODULE_SHA256,
                "blocked_fields": sorted({field for row in rows for field in row["unconsumed_source_fields"]}),
                "limits": ["原生helper已執行；未找到真正client/server最終Card producer。",
                           "libc rand值由實驗明示，未重建libc RNG種子或分布。"]}
            self.resolutions.append(deepcopy(output))
            return output
        except Exception as exc:
            self.active = None
            self.failure = {"operation": "resolve", "error": str(exc)}
            if self.battle.failure is None:
                self.battle.failure = {"entry": "NativeEncounter.resolve", "error": str(exc)}
            raise

    def create_experimental_cards(self, resolution, *, rune_skill_ids, skin_ids, bridge_source):
        """Explicit experimental bridge; never promotes official encounter coverage."""
        self._usable()
        if (not isinstance(resolution, dict) or resolution not in self.resolutions
                or resolution["manifest_sha256"] != self.battle.provider.manifest_sha256):
            raise NativeEncounterError("Resolution is not owned by this same native session")
        rows = resolution["cards"]
        if (not isinstance(rune_skill_ids, (list, tuple)) or not isinstance(skin_ids, (list, tuple))
                or len(rune_skill_ids) != len(rows) or len(skin_ids) != len(rows)):
            raise NativeEncounterError("Each descriptor needs explicit rune and skin inputs; no zero defaults")
        if not isinstance(bridge_source, dict) or not bridge_source.get("description"):
            raise NativeEncounterError("Experimental descriptor-to-makeInfo attribution is mandatory")
        if any(not row["descriptor_resolved"] or row["unconsumed_source_fields"] for row in rows):
            raise NativeEncounterError("Unresolved descriptor/source fields remain blocked")
        args = []
        for row, rune, skin in zip(rows, rune_skill_ids, skin_ids):
            f = row["native_after"]["fields"]
            args.append({"card_id": f["id"], "level": f["level"], "stars": f["star"],
                         "blessing1": f["ins"], "blessing2": _integer(rune, "rune input"),
                         "skin": _integer(skin, "skin input")})
        # Preflight every ID before creating the first object.
        for row in args:
            if not self.battle.get_config("CardBaseInfo.xml", row["card_id"]):
                raise NativeEncounterError("Native descriptor references unknown CardID")
            for key in ("blessing1", "blessing2"):
                if row[key] and not self.battle.get_config("CardSkill.xml", row[key]):
                    raise NativeEncounterError("Unknown experimental equipment SkillID")
            if row["skin"] and not self.battle.get_config("Skin.xml", row["skin"]):
                raise NativeEncounterError("Unknown experimental skin ID")
        cards = [self.battle.create_card(**row) for row in args]
        return {"cards": cards, "native_inputs": args, "bridge_source": deepcopy(bridge_source),
                "runtime_card_producer_verified": False, "domain": "hypothesis",
                "instance_ids": [row["instance_id"] for row in rows]}

    def start_experiment(self, resolution, *, player_cards, wall_hp, strategies,
                         max_turns, battle_tape, rune_skill_ids, skin_ids, input_source):
        """Start a specified native battle with original source SpecialInfo.

        Side HP, strategies, turn/tape and unparsed rune/skin are explicit
        experimental inputs. Source SpecialInfo is loaded once by NativeBattle.
        Legacy carryover, nonpositive source HP and final producer equivalence
        stay unverified; this method does not rewrite EncounterModel blockers.
        """
        self._usable()
        encounter = self.model.encounter(resolution["encounter_id"])
        if len(encounter["special_info"]) > 1 or encounter["mode_fields"]:
            raise NativeEncounterError("Multiple SpecialInfo or mode runtime overrides remain blocked")
        if any(s["blockers"] for s in encounter["special_info"]):
            raise NativeEncounterError("Unconsumed SpecialInfo source remains blocked")
        if not isinstance(input_source, dict) or not input_source.get("description"):
            raise NativeEncounterError("Every experimental bridge/side input needs attribution")
        if (not isinstance(wall_hp, (tuple, list)) or len(wall_hp) != 2
                or any(type(v) is not int or not 1 <= v < 1 << 31 for v in wall_hp)):
            raise NativeEncounterError("Two explicit positive wall HP values are required")
        if type(max_turns) is not int or not 1 <= max_turns <= 180:
            raise NativeEncounterError("An explicit native turn limit is required")
        if not isinstance(battle_tape, (bytes, bytearray)) or not battle_tape or any(v > 127 for v in battle_tape):
            raise NativeEncounterError("An explicit, separate native battle tape is required")
        if not isinstance(strategies, (tuple, list)) or len(strategies) != 2:
            raise NativeEncounterError("Two explicit strategy inputs (including None) are required")
        bridge = self.create_experimental_cards(resolution, rune_skill_ids=rune_skill_ids,
                                               skin_ids=skin_ids, bridge_source=input_source)
        specials = encounter["special_info"]
        source = deepcopy(specials[0]["source"]) if specials else None
        initial = self.battle.initialize_battle(player_cards, bridge["cards"], wall_hp=wall_hp,
            strategies=strategies, max_turns=max_turns, tape=battle_tape, special_info=source)
        return {"kind": "native_legacy_encounter_experiment", "domain": "hypothesis",
                "runtime_card_producer_verified": False, "encounter_id": resolution["encounter_id"],
                "resolution": deepcopy(resolution), "bridge": bridge, "special_info_source": source,
                "input_source": deepcopy(input_source), "native_initialization": initial}

    def receipt(self):
        return {"kind": "native_legacy_encounter_receipt", "source_sha256": MODULE_SHA256,
                "scope": deepcopy(self.model.catalog.scope), "failure": deepcopy(self.failure),
                "runtime_card_producer_verified": False, "resolutions": deepcopy(self.resolutions),
                "xml_destructor_budget_calls": deepcopy(getattr(self.battle, "xml_destructor_budget_calls", [])),
                "native_receipt": self.battle.receipt()}
