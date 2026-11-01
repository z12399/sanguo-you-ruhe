"""Offline native configuration/battle bootstrap with explicit IO boundaries.

The frozen library parses its own XML and constructs its own C++ objects. Only
the FileUtils file-data provider is injected; unimplemented native calls fail
closed in NativeOracle. This is not an account or live-server adapter.
"""

from hashlib import sha256
from collections import Counter
from copy import deepcopy
from decimal import Decimal, InvalidOperation
from functools import wraps
import json
import math
from pathlib import Path
import re
import struct
import sys
import xml.etree.ElementTree as ET

from .native_oracle import NativeOracle, NativeOracleError


# Capture the files when this executor module is imported. A later edit on disk
# must not relabel a VM already running older Python code.
EXECUTOR_SOURCES = {
    "native_battle_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
    "native_oracle_sha256": sha256(Path(__file__).with_name("native_oracle.py").read_bytes()).hexdigest(),
}

CONFIG_CTOR = 0xA2FC54
CONFIG_GLOBAL = "_ZZN13ConfigManager8instanceEvE9_instance"
CONFIG_GUARD = "_ZGVZN13ConfigManager8instanceEvE9_instance"
FILEUTILS_GETTER = 0xB9747C
LOADERS = {"CardBaseInfo.xml": 0xA31DB4, "CardSkill.xml": 0xA3416C,
           "Skin.xml": 0xA35E54, "Strategy.xml": 0xA361A4,
           "StrategyExpConfig.xml": 0xA3699C, "NumberConfig.xml": 0xA366E8,
           "CardPool.xml": 0x9D5280, "Inscription.xml": 0xA35254}
GETTERS = {"CardBaseInfo.xml": 0xA395DC, "CardSkill.xml": 0xA38754,
           "Skin.xml": 0xA3C284, "Strategy.xml": 0xA3C450}
COMBAT_REQUIRED_TABLES = ("CardBaseInfo.xml", "CardSkill.xml", "Skin.xml", "NumberConfig.xml",
                          "Strategy.xml", "StrategyExpConfig.xml", "CardPool.xml", "Inscription.xml")


def _guard_mutation(method):
    @wraps(method)
    def guarded(self, *args, **kwargs):
        if self.failure is not None:
            raise NativeOracleError("Native VM is unusable after a failed operation")
        try:
            return method(self, *args, **kwargs)
        except Exception as exc:
            if self.failure is None:
                self.failure = {"entry": method.__name__, "error": str(exc)}
            self.started = False
            raise
    return guarded


class FrozenXmlProvider:
    """Manifest-addressed bytes; no native-requested host path is ever opened."""

    def __init__(self, repository, manifest=None):
        self.repository = Path(repository).resolve()
        chosen = Path(manifest or "evidence/client-resources/game-google-0.43.3/manifest.json")
        self.manifest_path = (chosen if chosen.is_absolute() else self.repository / chosen).resolve()
        if self.repository not in self.manifest_path.parents:
            raise NativeOracleError("Configuration manifest escapes repository")
        raw = self.manifest_path.read_bytes()
        self.manifest_sha256 = sha256(raw).hexdigest()
        document = json.loads(raw.decode("utf-8"))
        scope = document.get("scope", {})
        self.kind = document.get("kind")
        self.scope = scope
        if scope.get("package") != "org.longs.cardgame.google":
            raise NativeOracleError("Expected Google international configuration package")
        if self.kind == "complete_packaged_config_snapshot":
            valid = scope.get("release") == "0.43.3" and scope.get("hot_update_included") is False
            self.status = "packaged_not_live"
        elif self.kind == "runtime_cache_overlay_candidate":
            valid = (scope.get("release") == "0.43.3.18" and scope.get("base_release") == "0.43.3"
                     and scope.get("hot_update_included") is True
                     and scope.get("effective_search_path_verified") is False
                     and scope.get("server_equivalence_verified") is False)
            self.status = "observed_cache_candidate"
        else:
            valid = False
        if not valid:
            raise NativeOracleError("Unsupported configuration manifest kind/scope")
        self.entries = {}
        self.aliases = {}
        self.reads = []
        for item in document["members"]:
            member = item["member"]
            if not member.startswith("assets/config/") or not member.endswith(".xml"):
                raise NativeOracleError("Unexpected non-config XML in manifest")
            filename = member.rsplit("/", 1)[1]
            if filename in self.entries:
                raise NativeOracleError("Ambiguous frozen XML filename")
            path = (self.repository / item["path"]).resolve()
            if self.repository not in path.parents:
                raise NativeOracleError("Manifest XML escapes repository")
            self.entries[filename] = dict(item, resolved_path=path)
            for alias in (filename, "config/" + filename, member):
                self.aliases[alias] = filename

    def read(self, requested, *, reason="native_io"):
        if not isinstance(requested, str) or requested not in self.aliases:
            raise NativeOracleError("Native file request is outside frozen XML allowlist")
        filename = self.aliases[requested]
        entry = self.entries[filename]
        raw = entry["resolved_path"].read_bytes()
        if len(raw) != entry["bytes"] or sha256(raw).hexdigest() != entry["sha256"]:
            raise NativeOracleError("Frozen XML differs from its manifest: " + filename)
        self.reads.append({"requested": requested, "reason": reason, "member": entry["member"],
                           "bytes": len(raw), "sha256": entry["sha256"]})
        return raw


class NativeBattle:
    """Stateful native bootstrap; unsupported operations produce no result."""

    def __init__(self, library, repository, *, manifest=None, oracle=None, observe=True):
        self.oracle = oracle or NativeOracle(library)
        self.provider = FrozenXmlProvider(repository, manifest)
        self.boundaries = []
        self.loaded = []
        self.validations = []
        self.combat_readiness = None
        self.cards = []
        self.card_inputs = {}
        self.input_readback = None
        self.logic = None
        self.started = False
        self.failure = None
        self.effect_entries = Counter()
        self.skill_emissions = []
        self.damage_entries = []
        self.strategy_emissions = []
        self.strategy_definitions = {}
        self.number_definitions = {}
        self.strategy_exp_definitions = {}
        self.strategy_config_ids = {}
        self.cardpool = None
        self.cardpool_definitions = {}
        self.inscription_definitions = []
        self.inscription_conflicts = []
        self.destructor_registrations = []
        self._install_single_thread_cxx()
        self.config = None
        self._install_decimal_parser()
        self._install_file_provider()
        if observe:
            self._install_observers()

    def _call(self, target, *arguments, **options):
        if self.failure is not None:
            raise NativeOracleError("Native VM is unusable after a failed call")
        try:
            return self.oracle.call(target, *arguments, **options)
        except Exception as exc:
            self.failure = {"entry": hex(target) if isinstance(target, int) else target,
                            "error": str(exc)}
            raise

    def checkpoint(self):
        """Capture this isolated VM and host observers; opaque, same-owner only.

        This is a rollback point, not a serialized game save. All callbacks stay
        installed and refer to this object's restored attributes.
        """
        if self.failure is not None or self.cxx_guards_in_progress:
            raise NativeOracleError("Cannot checkpoint a failed or initializing native VM")
        state = {key: deepcopy(value) for key, value in self.__dict__.items()
                 if key not in ("oracle", "provider")}
        return {"owner": self, "provider": self.provider,
                "manifest_sha256": self.provider.manifest_sha256,
                "native": self.oracle.checkpoint(), "host": state,
                "provider_reads": deepcopy(self.provider.reads)}

    def restore(self, checkpoint):
        """Rollback both original native memory/CPU and all host observations."""
        if (not isinstance(checkpoint, dict) or checkpoint.get("owner") is not self
                or checkpoint.get("provider") is not self.provider
                or checkpoint.get("manifest_sha256") != self.provider.manifest_sha256):
            raise NativeOracleError("Native battle checkpoint belongs to another session")
        try:
            self.oracle.restore(checkpoint["native"])
            state = deepcopy(checkpoint["host"])
            oracle, provider = self.oracle, self.provider
            self.__dict__.clear()
            self.__dict__.update(state, oracle=oracle, provider=provider)
            self.provider.reads = deepcopy(checkpoint["provider_reads"])
        except Exception as exc:
            self.failure = {"entry": "restore", "error": str(exc)}
            self.started = False
            raise

    def _install_observers(self):
        """Read-only instruction-entry observations, never native overrides."""
        oracle = self.oracle
        inventory = self.provider.repository / "evidence/native-mechanics-complete-0433-20261031.json"
        raw = inventory.read_bytes()
        if sha256(raw).hexdigest() != "9ebd46afad8454573452166394100ba40fba0dccae979cd06c7bacfa64556e00":
            raise NativeOracleError("Frozen native class inventory differs")
        seen = set()
        for item in json.loads(raw.decode("utf-8"))["classes"]:
            for method in item["methods"]:
                if "::exec(BattleLogic*)" not in method["name"]:
                    continue
                address = oracle.BASE + int(method["va"], 16)
                if address in seen:
                    continue
                seen.add(address)

                def visit(machine, pc, size, context, prototype=item["prototype"]):
                    self.effect_entries[prototype] += 1

                oracle.uc.hook_add(oracle.uc_api.UC_HOOK_CODE, visit, begin=address, end=address)

        def emit_skill(machine, pc, size, context):
            if len(self.skill_emissions) >= 20_000:
                raise NativeOracleError("Native skill observation budget exhausted")
            pointer = machine.reg_read(oracle.regs.UC_ARM64_REG_X0)
            config, source = oracle.read64(pointer + 0x30), oracle.read64(pointer + 0x38)
            self.skill_emissions.append({"skill_id": oracle.read32(config + 0x48) if config else None,
                                         "prototype": oracle.read32(pointer + 8),
                                         "source_card_id": oracle.read32(source + 0x48) if source else None,
                                         "source_instance": hex(source) if source else None})

        def receive_damage(machine, pc, size, context):
            if len(self.damage_entries) >= 20_000:
                raise NativeOracleError("Native damage observation budget exhausted")
            target = machine.reg_read(oracle.regs.UC_ARM64_REG_X0)
            amount = machine.reg_read(oracle.regs.UC_ARM64_REG_W1)
            self.damage_entries.append({"target_instance": hex(target),
                                        "target_card_id": oracle.read32(target + 0x48),
                                        "hp_before": oracle.read32(target + 0x84, signed=True),
                                        "requested_signed32": amount if amount < 1 << 31 else amount - (1 << 32)})

        def emit_strategy(machine, pc, size, context):
            if len(self.strategy_emissions) >= 20_000:
                raise NativeOracleError("Native strategy observation budget exhausted")
            instance = machine.reg_read(oracle.regs.UC_ARM64_REG_X0)
            logic = machine.reg_read(oracle.regs.UC_ARM64_REG_X1)
            config = oracle.read64(instance + 0x20)
            self.strategy_emissions.append({"strategy_id": self.strategy_config_ids.get(config),
                                             "level": oracle.read32(instance + 0x14),
                                             "turn_internal": oracle.read32(logic + 0x28),
                                             "current_player": hex(oracle.read64(logic + 0x10))})

        for va, callback in ((0x9E4D28, emit_skill), (0x9DD05C, receive_damage),
                             (0x9E0E40, emit_strategy)):
            oracle.uc.hook_add(oracle.uc_api.UC_HOOK_CODE, callback,
                               begin=oracle.BASE + va, end=oracle.BASE + va)

    def _install_single_thread_cxx(self):
        self.cxx_guards_in_progress = set()

        def acquire(machine, arguments):
            address = arguments[0]
            if machine.uc.mem_read(address, 1)[0] & 1:
                return 0
            if address in self.cxx_guards_in_progress:
                raise NativeOracleError("Recursive C++ static initialization")
            self.cxx_guards_in_progress.add(address)
            return 1

        def release(machine, arguments):
            address = arguments[0]
            if address not in self.cxx_guards_in_progress:
                raise NativeOracleError("C++ guard release without acquisition")
            machine.write_memory(address, b"\x01")
            self.cxx_guards_in_progress.remove(address)
            return None

        def register_destructor(machine, arguments):
            if not arguments[0]:
                raise NativeOracleError("Null C++ destructor registration")
            self.destructor_registrations.append({"function": arguments[0],
                                                  "object": arguments[1], "dso": arguments[2]})
            return 0  # Successful registration, retained for this isolated VM lifetime.

        for name, callback in (("__cxa_guard_acquire", acquire),
                               ("__cxa_guard_release", release),
                               ("__cxa_atexit", register_destructor)):
            if name in self.oracle.symbols:
                self.oracle.override(name, callback, label="single-thread C++ ABI " + name)
            else:
                self.oracle.stub_handlers[name] = callback
            self.boundaries.append({"kind": "single_thread_cxx_abi", "symbol": name,
                                    "semantics": "initialized-byte guard with recursion rejection; destructor registration retained",
                                    "limitation": "no concurrent threads or VM finalization"})

    def _install_decimal_parser(self):
        """Bounded strtod dependency for the manifest's ASCII decimal values."""
        pattern = re.compile(rb"[\t\n\v\f\r ]*[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")

        def strtod(machine, arguments):
            raw = machine.string(arguments[0])
            prefix = raw.lstrip(b"\t\n\v\f\r ").lstrip(b"+-").lower()
            if prefix.startswith(b"0x"):
                raise NativeOracleError("Oracle strtod hexadecimal input is unsupported")
            match = pattern.match(raw)
            if match is None:
                raise NativeOracleError("Oracle strtod supports finite ASCII decimal input only")
            number = float(match[0])
            if not math.isfinite(number):
                raise NativeOracleError("Oracle strtod range handling is unsupported")
            try:
                nonzero_input = not Decimal(match[0].decode("ascii")).is_zero()
            except InvalidOperation as exc:
                raise NativeOracleError("Oracle strtod decimal range is unsupported") from exc
            if nonzero_input and abs(number) < sys.float_info.min:
                raise NativeOracleError("Oracle strtod underflow/errno handling is unsupported")
            if arguments[1]:
                machine.write64(arguments[1], arguments[0] + match.end())
            bits = struct.unpack("<Q", struct.pack("<d", number))[0]
            machine.uc.reg_write(machine.regs.UC_ARM64_REG_D0, bits)
            return None

        # NativeOracle exposes explicit handlers for imported dependency names.
        # This adds one exact implementation, never a generic missing-call stub.
        self.oracle.stub_handlers["strtod"] = strtod
        self.boundaries.append({"kind": "libc_dependency", "symbol": "strtod",
                                "semantics": "finite ASCII decimal, binary64 result in D0, exact endptr",
                                "unsupported": "hex float, NaN/Inf, range/errno handling"})

        def checked_strlen(machine, arguments):
            limit = min(arguments[1], 1_000_000)
            return len(machine.string(arguments[0], maximum=limit))

        self.oracle.stub_handlers["__strlen_chk"] = checked_strlen
        self.boundaries.append({"kind": "libc_dependency", "symbol": "__strlen_chk",
                                "semantics": "NUL must occur strictly within object bound; otherwise stop"})

        def memchr(machine, arguments):
            if arguments[2] > 1_000_000:
                raise NativeOracleError("Oracle memchr size limit")
            raw = bytes(machine.uc.mem_read(arguments[0], arguments[2]))
            offset = raw.find(bytes([arguments[1] & 255]))
            return 0 if offset < 0 else arguments[0] + offset

        self.oracle.stub_handlers["memchr"] = memchr
        self.boundaries.append({"kind": "libc_dependency", "symbol": "memchr",
                                "semantics": "unsigned-byte search over exactly n bytes"})

        errno_address = self.oracle.allocate(16)
        self.oracle.stub_handlers["__errno"] = lambda machine, arguments: errno_address
        self.boundaries.append({"kind": "libc_dependency", "symbol": "__errno",
                                "semantics": "isolated single-thread errno int storage"})

        def decimal_long(machine, arguments):
            if arguments[2] != 10:
                raise NativeOracleError("Oracle strtol supports base 10 only")
            raw = machine.string(arguments[0])
            match = re.match(rb"[\t\n\v\f\r ]*([+-]?[0-9]+)", raw)
            if match is None:
                raise NativeOracleError("Oracle strtol requires an ASCII decimal prefix")
            number = int(match[1])
            if arguments[1]:
                machine.write64(arguments[1], arguments[0] + match.end())
            if not -(1 << 63) <= number < (1 << 63):
                machine.write32(errno_address, 34)  # Android ERANGE.
                number = max(-(1 << 63), min((1 << 63) - 1, number))
            return number

        self.oracle.stub_handlers["strtol"] = decimal_long
        self.boundaries.append({"kind": "libc_dependency", "symbol": "strtol",
                                "semantics": "base10 signed64 prefix/endptr; overflow clamps and sets ERANGE",
                                "unsupported": "other bases and locale-dependent input"})

        def xml_error_format(machine, arguments):
            fmt = machine.string(arguments[4])
            if fmt != b"Error=%s ErrorID=%d (0x%x) Line number=%d":
                raise NativeOracleError("Unsupported native formatted diagnostic")
            stack, gp_top, fp_top, gp_offset, fp_offset = struct.unpack(
                "<QQQii", machine.uc.mem_read(arguments[5], 32))
            values = []
            for _ in range(4):
                if gp_offset < 0:
                    address = gp_top + gp_offset
                    gp_offset += 8
                else:
                    address = stack
                    stack += 8
                values.append(machine.read64(address))
            message = machine.string(values[0]).decode("utf-8")
            code = struct.unpack("<i", struct.pack("<I", values[1] & 0xFFFFFFFF))[0]
            line = struct.unpack("<i", struct.pack("<I", values[3] & 0xFFFFFFFF))[0]
            raw = (f"Error={message} ErrorID={code} (0x{values[2] & 0xFFFFFFFF:x}) "
                   f"Line number={line}").encode("utf-8")
            size, bound = arguments[1], arguments[3]
            if size > bound or size > 1_000_000:
                raise NativeOracleError("Native diagnostic buffer bound exceeded")
            if size:
                machine.write_memory(arguments[0], raw[:size - 1] + b"\0")
            return len(raw)

        self.oracle.stub_handlers["__vsnprintf_chk"] = xml_error_format
        self.boundaries.append({"kind": "libc_dependency", "symbol": "__vsnprintf_chk",
                                "semantics": "exact tinyxml2 Error/ID/line diagnostic format; AArch64 va_list",
                                "unsupported": "every other format string"})

        def ascii_isspace(machine, arguments):
            value = arguments[0] & 0xFFFFFFFF
            if value != 0xFFFFFFFF and value > 255:
                raise NativeOracleError("isspace input outside unsigned char / EOF")
            return int(value in (9, 10, 11, 12, 13, 32))

        self.oracle.stub_handlers["isspace"] = ascii_isspace
        self.boundaries.append({"kind": "libc_dependency", "symbol": "isspace",
                                "semantics": "C-locale ASCII whitespace membership; EOF false"})

        def ascii_isalpha(machine, arguments):
            value = arguments[0] & 0xFFFFFFFF
            if value != 0xFFFFFFFF and value > 255:
                raise NativeOracleError("isalpha input outside unsigned char / EOF")
            return int(65 <= value <= 90 or 97 <= value <= 122)

        self.oracle.stub_handlers["isalpha"] = ascii_isalpha
        self.boundaries.append({"kind": "libc_dependency", "symbol": "isalpha",
                                "semantics": "C-locale ASCII alphabet membership; EOF false"})

        def scan_decimal_int(machine, arguments):
            if machine.string(arguments[1]) != b"%d":
                raise NativeOracleError("Oracle sscanf supports exact %d only")
            raw = machine.string(arguments[0])
            match = re.match(rb"[\t\n\v\f\r ]*([+-]?[0-9]+)", raw)
            if match is None:
                return -1 if not raw.strip(b"\t\n\v\f\r ") else 0
            number = int(match[1])
            if not -(1 << 31) <= number < (1 << 31):
                raise NativeOracleError("sscanf %d out-of-range conversion is unsupported")
            machine.write32(arguments[2], number)
            return 1

        self.oracle.stub_handlers["sscanf"] = scan_decimal_int
        self.boundaries.append({"kind": "libc_dependency", "symbol": "sscanf",
                                "semantics": "exact %d ASCII decimal prefix, signed32 out pointer",
                                "unsupported": "all other formats and out-of-range conversion"})

    def _install_file_provider(self):
        oracle = self.oracle
        vtable = oracle.allocate(0x28)
        instance = oracle.allocate(16)

        def get_file_data(machine, arguments):
            if arguments[0] != instance or not arguments[3]:
                raise NativeOracleError("Unexpected FileUtils ABI")
            path = machine.string(arguments[1]).decode("utf-8")
            mode = machine.string(arguments[2])
            if mode != b"rb":
                raise NativeOracleError("Unexpected native file mode")
            raw = self.provider.read(path)
            data = machine.bytes(raw)
            machine.write64(arguments[3], len(raw))
            return data

        address = oracle.make_stub("frozen_xml_getFileData", get_file_data)
        oracle.write64(vtable + 0x20, address)
        oracle.write64(instance, vtable)
        oracle.override(FILEUTILS_GETTER, lambda machine, args: instance,
                        label="CCFileUtils singleton -> manifest-only XML provider")
        self.boundaries.append({"kind": "io_dependency_injection",
                                "native_getter_va": hex(FILEUTILS_GETTER),
                                "vtable_offset": "0x20", "mode": "rb",
                                "returns": "owned oracle heap byte buffer; native delete[] allowed",
                                "allowlist": "exact manifest members with three explicit path aliases"})

    def initialize_config(self):
        if self.config is not None:
            raise NativeOracleError("Configuration is already initialized")
        oracle = self.oracle
        if CONFIG_GLOBAL not in oracle.symbols or CONFIG_GUARD not in oracle.symbols:
            raise NativeOracleError("ConfigManager singleton symbols unavailable")
        self.config = oracle.symbols[CONFIG_GLOBAL]
        self._call(CONFIG_CTOR, self.config)
        # The real constructor has just initialized the isolated singleton.
        # Mark its C++ guard initialized so later inline instance() paths do
        # not construct it again. No game state or configuration is fabricated.
        oracle.write_memory(oracle.symbols[CONFIG_GUARD], b"\x01")
        self.boundaries.append({"kind": "abi_bootstrap", "function_va": hex(CONFIG_CTOR),
                                "object": CONFIG_GLOBAL, "guard": CONFIG_GUARD,
                                "reason": "native constructor executed once in isolated address space"})
        return self.config

    @_guard_mutation
    def load_config(self, filename, *, instruction_limit=100_000_000):
        if self.config is None:
            self.initialize_config()
        if filename not in LOADERS or filename in self.loaded:
            raise NativeOracleError("Unsupported or duplicate native configuration load")
        path = self.oracle.cpp_string("config/" + filename)
        target = self.config
        if filename == "CardPool.xml":
            object_symbol = "_ZZN8CardPool8instanceEvE9_instance"
            guard_symbol = "_ZGVZN8CardPool8instanceEvE9_instance"
            if object_symbol not in self.oracle.symbols or guard_symbol not in self.oracle.symbols:
                raise NativeOracleError("CardPool singleton symbols unavailable")
            self.cardpool = self.oracle.symbols[object_symbol]
            self._call(0x9D51D0, self.cardpool)
            self.oracle.write_memory(self.oracle.symbols[guard_symbol], b"\x01")
            target = self.cardpool
            self.boundaries.append({"kind": "abi_bootstrap", "function_va": "0x9d51d0",
                                    "object": object_symbol, "guard": guard_symbol,
                                    "reason": "native CardPool constructor before native XML load"})
        outcome = self._call(LOADERS[filename], target, path,
                             instruction_limit=instruction_limit)
        if filename == "CardPool.xml" and outcome != 1:
            raise NativeOracleError("Native CardPool XML loader did not report success")
        self.loaded.append(filename)
        if filename == "CardPool.xml":
            root = ET.fromstring(self.provider.read(filename, reason="definition_binding"))
            groups = {}
            for row in root:
                if row.tag not in {"Abandon", "NotCopyable", "Broadcast", "Conjure", "Rog", "EntireCompete"}:
                    raise NativeOracleError("Unsupported native CardPool section")
                key = (row.tag, int(row.attrib["type"]) if "type" in row.attrib else None)
                if key in groups:
                    raise NativeOracleError("Duplicate native CardPool section is unsupported")
                groups[key] = [int(card.attrib["id"]) for card in row]
            self.cardpool_definitions = groups
        if filename == "Inscription.xml":
            root = ET.fromstring(self.provider.read(filename, reason="definition_binding"))
            self.inscription_definitions = [dict(row.attrib) for row in root.findall("InscriptionList/Inscription")]
            self.inscription_conflicts = [[int(skill.attrib["id"]) for skill in row]
                                         for row in root.findall("ConflictSkills/ConflictArray")]
        if filename in {"Strategy.xml", "NumberConfig.xml", "StrategyExpConfig.xml"}:
            root = ET.fromstring(self.provider.read(filename, reason="definition_binding"))
            if filename == "Strategy.xml":
                rows = list(root.iter("Strategy"))
                identifiers = [int(row.attrib["ID"]) for row in rows]
                if identifiers != list(range(1, len(rows) + 1)):
                    raise NativeOracleError("Native strategy vector requires verified consecutive source IDs")
                self.strategy_definitions = {int(row.attrib["ID"]): dict(row.attrib) for row in rows}
                for identifier in identifiers:
                    pointer = self.get_config(filename, identifier)
                    self.strategy_config_ids[pointer] = identifier
            else:
                definitions = {}
                attribute = "Value" if filename == "NumberConfig.xml" else "exp"
                for row in root.iter("GrowType"):
                    identifier = int(row.attrib["type"])
                    if identifier in definitions:
                        raise NativeOracleError("Duplicate native numeric group is unsupported")
                    definitions[identifier] = [int(level.attrib[attribute]) for level in row]
                if filename == "NumberConfig.xml":
                    self.number_definitions = definitions
                else:
                    self.strategy_exp_definitions = definitions

    def get_config(self, filename, identifier):
        if filename not in self.loaded or type(identifier) is not int or identifier <= 0:
            raise NativeOracleError("Configuration lookup requires a loaded table and positive ID")
        if filename not in GETTERS:
            raise NativeOracleError("Table does not have a supported single-ID native getter")
        if filename == "Strategy.xml" and identifier not in self.strategy_definitions:
            raise NativeOracleError("Strategy ID outside verified native vector")
        return self._call(GETTERS[filename], self.config, identifier)

    @_guard_mutation
    def load_combat_config(self):
        """Load and read back every supported shared combat data dependency."""
        self.combat_readiness = None
        for filename in COMBAT_REQUIRED_TABLES:
            if filename not in self.loaded:
                self.load_config(filename)
        validations = [self.validate_table(filename) for filename in COMBAT_REQUIRED_TABLES]
        self.combat_readiness = {"required_tables": list(COMBAT_REQUIRED_TABLES),
                                 "validated_tables": validations,
                                 "manifest_sha256": self.provider.manifest_sha256,
                                 "passed": True}
        return deepcopy(self.combat_readiness)

    def validate_table(self, filename):
        if filename == "Inscription.xml":
            if not {filename, "CardBaseInfo.xml", "CardSkill.xml"} <= set(self.loaded):
                raise NativeOracleError("Inscription validation requires loaded card/skill tables")
            identifiers = [int(row["id"]) for row in self.inscription_definitions]
            if len(identifiers) != len(set(identifiers)):
                raise NativeOracleError("Duplicate Inscription IDs require explicit resolution")
            for row in self.inscription_definitions:
                pointer = self._call(0xA3B18C, self.config, int(row["id"]))
                if not pointer or any(self.oracle.read32(pointer + offset, signed=True) != int(row.get(name, 0))
                                      for offset, name in ((0, "id"), (4, "rare"), (8, "section"), (12, "price"))):
                    raise NativeOracleError("Native Inscription numeric fields differ from XML")
            begin, end = self.oracle.read64(self.config + 0xA8), self.oracle.read64(self.config + 0xB0)
            if end < begin or end - begin != len(self.inscription_conflicts) * 24:
                raise NativeOracleError("Native inscription conflict section count differs from XML")
            actual = [self._int_vector(pointer) for pointer in range(begin, end, 24)]
            if actual != self.inscription_conflicts:
                raise NativeOracleError("Native inscription conflict prototypes differ from XML")
            checks = []
            for card_id, stars, existing, candidate, expected in ((4, 5, 0, 2080, 1),
                                                               (4, 5, 0, 2065, 1),
                                                               (4, 5, 0, 2000, 0)):
                outcome = self._call(0xA3B26C, self.config, card_id, stars, existing, candidate)
                if outcome != expected:
                    raise NativeOracleError("Native cross-prototype inscription conflict check differs")
                checks.append({"card_id": card_id, "stars": stars, "existing_skill": existing,
                               "candidate_skill": candidate, "native_conflict": outcome})
            result = {"table": filename, "native_lookups_found": len(identifiers),
                      "native_numeric_fields_checked": len(identifiers) * 4,
                      "native_conflict_sections": actual, "mismatches": [],
                      "native_conflict_cases": checks,
                      "field_sources": "loadInscriptionConfig 0xa35350/68/80/98; conflicts vector 0xa35570..a356b0",
                      "excluded_from_battle_readback": "localized description strings are presentation fields"}
            self.validations.append(result)
            return result
        if filename == "CardPool.xml":
            if filename not in self.loaded or self.cardpool is None:
                raise NativeOracleError("CardPool must be loaded before validation")
            vectors, memberships = {}, 0
            for (kind, group), expected in self.cardpool_definitions.items():
                if group is not None:
                    actual = self.pool_cards(kind, group)
                else:
                    offset, contains = {"Abandon": (0, 0x9D5870), "NotCopyable": (0x18, 0x9D58A0),
                                        "Broadcast": (0x30, 0x9D58D0)}[kind]
                    actual = self._int_vector(self.cardpool + offset)
                    for identifier in set(expected) | {-1, (1 << 31) - 1}:
                        if bool(self._call(contains, self.cardpool, identifier)) != (identifier in expected):
                            raise NativeOracleError("Native CardPool membership differs from XML")
                        memberships += 1
                if actual != expected:
                    raise NativeOracleError("Native CardPool vector differs from XML")
                vectors[kind + (":" + str(group) if group is not None else "")] = actual
            result = {"table": filename, "native_pool_groups_checked": len(vectors),
                      "native_membership_lookups_checked": memberships,
                      "native_vectors": vectors, "mismatches": []}
            self.validations.append(result)
            return result
        if filename in {"NumberConfig.xml", "StrategyExpConfig.xml"}:
            definitions = (self.number_definitions if filename == "NumberConfig.xml"
                           else self.strategy_exp_definitions)
            getter = 0xA3C7F0 if filename == "NumberConfig.xml" else 0xA3C974
            checked = 0
            for group, values in definitions.items():
                for index, expected in enumerate(values):
                    if filename == "StrategyExpConfig.xml" and index == 0:
                        continue  # Native getStrategyExp accesses values[level], not level-1.
                    level = index + 1 if filename == "NumberConfig.xml" else index
                    actual = self._call(getter, self.config, group, level) & 0xFFFFFFFF
                    actual = actual if actual < 1 << 31 else actual - (1 << 32)
                    if actual != expected:
                        raise NativeOracleError("Native strategy numeric lookup differs from frozen XML")
                    checked += 1
            if not checked:
                raise NativeOracleError("Native strategy numeric table is empty")
            result = {"table": filename, "native_numeric_lookups_checked": checked, "mismatches": []}
            self.validations.append(result)
            return result
        raw = self.provider.read(filename, reason="lookup_validation")
        root = ET.fromstring(raw)
        tag, attribute = ("Skin", "id") if filename == "Skin.xml" else (
            ("Card", "ID") if filename == "CardBaseInfo.xml" else (
                ("Strategy", "ID") if filename == "Strategy.xml" else ("Skill", "ID")))
        identifiers = [int(node.attrib[attribute]) for node in root.iter(tag)]
        if not identifiers:
            raise NativeOracleError("Expected a nonempty native table")
        unique = list(dict.fromkeys(identifiers))
        duplicates = {identifier: count for identifier, count in Counter(identifiers).items() if count > 1}
        missing = [identifier for identifier in unique if not self.get_config(filename, identifier)]
        if missing:
            raise NativeOracleError("Native parser omitted manifest records: " + repr(missing[:10]))
        result = {"table": filename, "expected_records": len(identifiers),
                  "distinct_source_ids": len(unique), "duplicate_source_ids": duplicates,
                  "native_lookups_found": len(unique), "missing": []}
        if filename == "CardSkill.xml" and duplicates:
            result["native_duplicate_bindings"] = {
                identifier: self.skill_config_snapshot(identifier) for identifier in duplicates}
        self.validations.append(result)
        return result

    def _int_vector(self, vector):
        begin, end = self.oracle.read64(vector), self.oracle.read64(vector + 8)
        if end < begin or (end - begin) % 4 or end - begin > 100_000:
            raise NativeOracleError("Invalid native int vector")
        return [self.oracle.read32(address, signed=True) for address in range(begin, end, 4)]

    def pool_cards(self, kind, group):
        if ("CardPool.xml" not in self.loaded or type(group) is not int
                or (kind, group) not in self.cardpool_definitions):
            raise NativeOracleError("Native pool lookup requires an initialized known group")
        getter = {"Conjure": 0x9D5900, "Rog": 0x9D59F4, "EntireCompete": 0x9D5AE8}.get(kind)
        if getter is None:
            raise NativeOracleError("Unsupported native card-pool getter")
        vector = self.oracle.allocate(24)
        self.oracle.uc.reg_write(self.oracle.regs.UC_ARM64_REG_X8, vector)
        self._call(getter, self.cardpool, group)
        result = self._int_vector(vector)
        data = self.oracle.read64(vector)
        if data:
            self._call(0x685C50, data)  # Native caller's vector destructor uses operator delete.
        return result

    def skill_config_snapshot(self, identifier):
        config = self.get_config("CardSkill.xml", identifier)
        if not config:
            raise NativeOracleError("Native skill configuration is absent")
        begin, end = self.oracle.read64(config + 0x60), self.oracle.read64(config + 0x68)
        if end < begin or (end - begin) % 4 or end - begin > 4096:
            raise NativeOracleError("Invalid native SkillConfig parameter vector")
        return {"id": self.oracle.read32(config + 0x48),
                "prototype": self.oracle.read32(config + 0x4C),
                "params": [self.oracle.read32(address, signed=True) for address in range(begin, end, 4)]}

    def strategy_snapshot(self, player):
        pointer = self.oracle.read64(player + 0x168)
        if not pointer:
            return None
        config = self.oracle.read64(pointer + 0x20)
        identifier = self.strategy_config_ids.get(config)
        if identifier is None:
            raise NativeOracleError("Native strategy points outside loaded configuration vector")
        definition = self.strategy_definitions[identifier]
        level = self.oracle.read32(pointer + 0x14)
        parameter_key = int(definition["param"])
        value = self._call(0xA3C7F0, self.config, parameter_key, level)
        cooldown = self._call(0x9E0E38, pointer) & 0xFFFFFFFF
        return {"id": identifier, "level": level,
                "prototype": self.oracle.read32(config + 0x34),
                "cooldown": cooldown if cooldown < 1 << 31 else cooldown - (1 << 32),
                "cooldown_reset_value": self.oracle.read32(pointer + 0x10, signed=True),
                "round_gate": self.oracle.read32(player + 0x15C, signed=True),
                "param_key": parameter_key, "param_value": value,
                "auto_enabled": bool(self.oracle.uc.mem_read(player + 0x158, 1)[0]),
                "gate_enabled": bool(self.oracle.uc.mem_read(player + 0x159, 1)[0]),
                "command_mode": bool(self.oracle.uc.mem_read(player + 0x15A, 1)[0])}

    @_guard_mutation
    def create_card(self, card_id, level, stars, *, blessing1=0, blessing2=0, skin=0):
        if not {"CardBaseInfo.xml", "CardSkill.xml", "Skin.xml"} <= set(self.loaded):
            raise NativeOracleError("Card creation requires all three native configuration tables")
        values = (card_id, level, stars, blessing1, blessing2, skin)
        if any(type(value) is not int for value in values) or min(values[:3]) < 1:
            raise NativeOracleError("Invalid Card.makeInfo arguments")
        if any(value >= 1 << 31 for value in values) or any(value < 0 for value in values[3:]):
            raise NativeOracleError("Card.makeInfo requires nonnegative signed32 input fields")
        if not self.get_config("CardBaseInfo.xml", card_id):
            raise NativeOracleError("Unknown native card ID")
        if any(value and not self.get_config("CardSkill.xml", value) for value in (blessing1, blessing2)):
            raise NativeOracleError("Unknown native blessing skill ID")
        if skin and not self.get_config("Skin.xml", skin):
            raise NativeOracleError("Unknown native skin ID")
        card = self.oracle.allocate(0x40)
        self._call(0x9D2A7C, card)
        self._call(0x9D2AA4, card, *values)
        actual = {name: self.oracle.read32(card + offset) for name, offset in
                  (("card_id", 8), ("level", 0x14), ("stars", 0x1C),
                   ("blessing1", 0x24), ("blessing2", 0x28), ("skin", 0x2C))}
        requested = dict(zip(("card_id", "level", "stars", "blessing1", "blessing2", "skin"), values))
        if actual != requested:
            raise NativeOracleError("Card.makeInfo did not preserve requested inputs: " + repr(actual))
        self.cards.append(card)
        self.card_inputs[card] = requested
        return card

    @_guard_mutation
    def create_battle_card(self, card):
        if card not in self.cards:
            raise NativeOracleError("BattleCard input must be an owned native Card")
        instance = self.oracle.allocate(0x188)
        self._call(0x9DA80C, instance, card, 0)
        return instance

    def card_snapshot(self, instance):
        oracle = self.oracle
        begin, end = oracle.read64(instance + 0xB8), oracle.read64(instance + 0xC0)
        if end < begin or (end - begin) % 8 or end - begin > 4096:
            raise NativeOracleError("Invalid native skill vector")
        skills = []
        for address in range(begin, end, 8):
            pointer = oracle.read64(address)
            if not pointer:
                skills.append(None)
                continue
            config = oracle.read64(pointer + 0x30)
            skills.append({"skill_id": oracle.read32(config + 0x48) if config else None,
                           "prototype": oracle.read32(pointer + 8, signed=True),
                           "priority": oracle.read32(pointer + 12, signed=True)})
        def signed_getter(va):
            value = self._call(va, instance) & 0xFFFFFFFF
            return value if value < 1 << 31 else value - (1 << 32)

        return {"card_id": oracle.read32(instance + 0x48),
                "level": oracle.read32(instance + 0x4C),
                "stars": oracle.read32(instance + 0x50),
                "blessing1": oracle.read32(instance + 0x54),
                "blessing2": oracle.read32(instance + 0x58),
                "skin": oracle.read32(instance + 0x5C),
                "attack": signed_getter(0x9DB25C),
                "hp": signed_getter(0x9DB274),
                "max_hp": signed_getter(0x9DB284),
                "state": self._call(0x9DB28C, instance), "skills": skills}

    def _card_vector(self, cards):
        if not isinstance(cards, (list, tuple)) or any(card not in self.cards for card in cards):
            raise NativeOracleError("Native battle needs vectors of owned Card objects")
        data = self.oracle.allocate(len(cards) * 0x40)
        for index, card in enumerate(cards):
            self.oracle.write_memory(data + index * 0x40,
                                     bytes(self.oracle.uc.mem_read(card, 0x40)))
        vector = self.oracle.allocate(24)
        self.oracle.write64(vector, data)
        self.oracle.write64(vector + 8, data + len(cards) * 0x40)
        self.oracle.write64(vector + 16, data + len(cards) * 0x40)
        return vector

    def _special_source(self, source):
        if (not isinstance(source, dict) or set(source) != {"member", "node_path"}
                or not isinstance(source["member"], str)
                or not source["member"].startswith("assets/config/")):
            raise NativeOracleError("SpecialInfo requires an exact manifest member/node_path reference")
        path = source["node_path"]
        if not isinstance(path, str):
            raise NativeOracleError("SpecialInfo node_path must be an indexed XML path")
        segments = re.findall(r"/([A-Za-z_][A-Za-z_0-9.-]*)\[([1-9][0-9]*)\]", path)
        if not segments or "".join(f"/{tag}[{index}]" for tag, index in segments) != path:
            raise NativeOracleError("Unsupported SpecialInfo XML node_path")
        raw = self.provider.read(source["member"], reason="special_info_source")
        node = ET.fromstring(raw)
        if segments[0] != (node.tag, "1"):
            raise NativeOracleError("SpecialInfo XML root path differs from manifest")
        for tag, index in segments[1:]:
            matches = [child for child in node if child.tag == tag]
            if int(index) > len(matches):
                raise NativeOracleError("SpecialInfo XML node_path does not exist")
            node = matches[int(index) - 1]
        if node.tag != "SpecialInfo":
            raise NativeOracleError("SpecialInfo reference does not select a SpecialInfo element")

        def integer(row, key):
            raw_value = row.attrib.get(key, "0")
            try:
                value = int(raw_value)
            except (ValueError, TypeError) as exc:
                raise NativeOracleError("Noninteger SpecialInfo source field") from exc
            if str(value) != raw_value.strip() or not -(1 << 31) <= value < 1 << 31:
                raise NativeOracleError("Noncanonical signed32 SpecialInfo source field")
            return value

        def down_flag(row):
            raw_value = row.attrib.get("down", "false")
            if raw_value not in {"true", "false", "1", "0"}:
                raise NativeOracleError("Unsupported native SpecialInfo Boolean source")
            return raw_value in {"true", "1"}

        expected = {"dialog_id": 0, "extra_cards": [], "victory_conditions": []}
        for row in node:
            if row.tag == "ExtraCard":
                record = {"down": down_flag(row)}
                record.update({name: integer(row, key) for name, key in
                               (("card_id", "id"), ("level", "level"), ("stars", "star"),
                                ("blessing1", "ins"), ("blessing2", "rune"), ("skin", "skin"))})
                if (min(record[key] for key in ("card_id", "level", "stars")) < 1
                        or min(record[key] for key in ("blessing1", "blessing2", "skin")) < 0):
                    raise NativeOracleError("SpecialInfo extra card has invalid six-field inputs")
                expected["extra_cards"].append(record)
            elif row.tag == "VictoryCondition":
                expected["victory_conditions"].append({"down": down_flag(row),
                                                        "type": integer(row, "type"),
                                                        "value": integer(row, "value")})
            elif row.tag == "Dialog":
                if sum(child.tag == "Dialog" for child in node) != 1:
                    raise NativeOracleError("Duplicate SpecialInfo Dialog elements are unsupported")
                expected["dialog_id"] = integer(row, "id")
            else:
                raise NativeOracleError("Unsupported SpecialInfo source child")
        if len(expected["victory_conditions"]) > 1000 or len(expected["extra_cards"]) > 10:
            raise NativeOracleError("SpecialInfo source collection budget exceeded")
        return {"source": dict(source), "segments": segments, "expected": expected}

    def _special_snapshot(self, pointer):
        result = {"dialog_id": self.oracle.read32(pointer, signed=True)}
        for key, offset in (("extra_cards", 8), ("victory_conditions", 0x20)):
            sentinel, values = pointer + offset, []
            current = self.oracle.read64(sentinel + 8)
            count = self.oracle.read64(sentinel + 16)
            if count > 1000:
                raise NativeOracleError("Native SpecialInfo collection budget exceeded")
            for _ in range(count):
                if not current or current == sentinel:
                    raise NativeOracleError("Native SpecialInfo list ended prematurely")
                value = {"down": bool(self.oracle.uc.mem_read(current + 0x10, 1)[0])}
                names = (("card_id", "level", "stars", "blessing1", "blessing2", "skin")
                         if key == "extra_cards" else ("type", "value"))
                value.update({name: self.oracle.read32(current + 0x14 + index * 4, signed=True)
                              for index, name in enumerate(names)})
                values.append(value)
                current = self.oracle.read64(current + 8)
            if current != sentinel:
                raise NativeOracleError("Native SpecialInfo list/count differs")
            result[key] = values
        return result

    def _apply_special_info(self, prepared):
        # Original native XML parser, original indexed element traversal, and
        # original BattleSpecialInfo loader; no Python victory-rule interpreter.
        path = self.oracle.cpp_string(prepared["source"]["member"])
        unique_document = self.oracle.allocate(8)
        self.oracle.uc.reg_write(self.oracle.regs.UC_ARM64_REG_X8, unique_document)
        self._call(0x6ED838, path, instruction_limit=100_000_000)
        document = self.oracle.read64(unique_document)
        if not document:
            raise NativeOracleError("Native SpecialInfo XML loader returned no document")
        element = document
        for tag, index in prepared["segments"]:
            name = self.oracle.bytes(tag.encode("ascii"))
            element = self._call(0xBB25B8, element, name)
            for _ in range(int(index) - 1):
                if not element:
                    break
                element = self._call(0xBB2780, element, name)
            if not element:
                raise NativeOracleError("Native SpecialInfo element path differs from XML source")
        temporary = self.oracle.allocate(0x38)
        self._call(0x7BDAF8, temporary, self.logic + 0x128)
        self._call(0xA13EB0, temporary, element)
        before = self._special_snapshot(temporary)
        if before != prepared["expected"]:
            raise NativeOracleError("Native parsed SpecialInfo fields differ from source")
        self._call(0x9D70E4, self.logic, temporary)
        after = self._special_snapshot(self.logic + 0x128)
        if after != before:
            raise NativeOracleError("Native SpecialInfo copy differs from parsed source")
        self._call(0xA14D74, temporary)  # Original clear, after original assignment has copied the lists.
        destructor = self.oracle.read64(self.oracle.read64(document) + 0x80)
        self._call(destructor - self.oracle.BASE, document)
        return {"source": prepared["source"], "native_before_start": after,
                "field_sources": {"loader": "BattleSpecialInfo.load 0xa13eb0",
                                  "assignment_and_extra_cards": "setCardBattleSpecialInfo 0x9d70e4",
                                  "native_object_offset": "BattleLogic+0x128 from 0x9d70f8"}}

    @_guard_mutation
    def initialize_battle(self, player_down, player_up, *, tape, max_turns=60,
                          wall_hp=(500, 500), extra_skills=((), ()), strategies=(None, None),
                          extra_cards=((), ()), special_info=None):
        if self.logic is not None:
            raise NativeOracleError("A native BattleLogic is already initialized")
        if (not self.combat_readiness or not self.combat_readiness.get("passed")
                or self.combat_readiness.get("required_tables") != list(COMBAT_REQUIRED_TABLES)
                or not set(COMBAT_REQUIRED_TABLES) <= set(self.loaded)):
            raise NativeOracleError("Native battles require load_combat_config() and complete dependency readback")
        if not isinstance(tape, (bytes, bytearray)) or not tape or any(v > 127 for v in tape):
            raise NativeOracleError("Explicit nonempty signed-byte-compatible random tape required")
        if type(max_turns) is not int or not 1 <= max_turns <= 180:
            raise NativeOracleError("Native turn limit must be 1..180")
        if (not isinstance(wall_hp, (tuple, list)) or len(wall_hp) != 2
                or any(type(value) is not int or not 1 <= value < 1 << 31 for value in wall_hp)):
            raise NativeOracleError("Two positive signed32 wall HP inputs required")
        if (not isinstance(extra_skills, (tuple, list)) or len(extra_skills) != 2
                or any(not isinstance(row, (tuple, list)) or any(type(v) is not int or v <= 0 for v in row)
                       for row in extra_skills)):
            raise NativeOracleError("Two explicit native extra-skill ID vectors required")
        if (not isinstance(extra_cards, (tuple, list)) or len(extra_cards) != 2
                or any(not isinstance(row, (list, tuple)) or len(row) > 5
                       or any(card not in self.cards for card in row) for row in extra_cards)):
            raise NativeOracleError("Two extra-card vectors of at most five owned Card objects required")
        prepared_special = self._special_source(special_info) if special_info is not None else None
        special_extras = ([row for row in prepared_special["expected"]["extra_cards"] if row["down"]],
                          [row for row in prepared_special["expected"]["extra_cards"] if not row["down"]]) if prepared_special else ([], [])
        for primary, extra, from_source in zip((player_down, player_up), extra_cards, special_extras):
            if len(extra) + len(from_source) > 5:
                raise NativeOracleError("Combined preplaced extra-card count exceeds native five-slot field")
            if not isinstance(primary, (list, tuple)) or not (primary or extra or from_source):
                raise NativeOracleError("Each side needs a primary or preplaced extra card")
        if any(skills and not primary for skills, primary in zip(extra_skills, (player_down, player_up))):
            raise NativeOracleError("Explicit extra_skills bind primary deck cards; an empty primary deck cannot consume this input")
        if not isinstance(strategies, (tuple, list)) or len(strategies) != 2:
            raise NativeOracleError("Two explicit strategy specifications required")
        for spec in strategies:
            if spec is None:
                continue
            if (not isinstance(spec, dict) or set(spec) != {"id", "level", "round_gate"}
                    or any(type(value) is not int for value in spec.values())
                    or spec["id"] not in self.strategy_definitions
                    or not 1 <= spec["level"] <= self._call(0xA3C9E0, self.config)
                    or not 0 <= spec["round_gate"] <= 180):
                raise NativeOracleError("Unsupported native strategy specification")
            if not {"Strategy.xml", "NumberConfig.xml", "StrategyExpConfig.xml"} <= set(self.loaded):
                raise NativeOracleError("Native strategies require Strategy/Number/StrategyExp tables")
        oracle = self.oracle
        logic = oracle.allocate(0x160)
        self._call(0x9D68DC, logic)
        down, up = self._card_vector(player_down), self._card_vector(player_up)
        self._call(0x9D6C88, logic, down, up, -1, -1, -1)
        self._call(0xA10570, oracle.read64(logic), wall_hp[0])
        self._call(0xA10570, oracle.read64(logic + 8), wall_hp[1])
        self._call(0x9D91D8, logic, max_turns)
        data, rand_info = oracle.bytes(bytes(tape)), oracle.allocate(32)
        oracle.write32(rand_info, 0)
        for offset, value in ((8, data), (16, data + len(tape)), (24, data + len(tape))):
            oracle.write64(rand_info + offset, value)
        self._call(0x9D7010, logic, rand_info)
        self.logic = logic
        special_readback = self._apply_special_info(prepared_special) if prepared_special else None
        preflight = []
        extra_preflight = []
        for side_index, inputs in enumerate((player_down, player_up)):
            player = oracle.read64(logic + side_index * 8)
            deck = self._pointer_deque(player + 8)
            if len(deck) != len(inputs):
                raise NativeOracleError("Native deck count differs from requested inputs")
            for raw_card, instance in zip(inputs, deck):
                before = self.card_snapshot(instance)
                wanted = self.card_inputs[raw_card]
                if any(before[key] != value for key, value in wanted.items()):
                    raise NativeOracleError("Native BattleCard identity/bless/skin differs from inputs")
                extras = extra_skills[side_index]
                if extras:
                    extra_data, vector = oracle.allocate(len(extras) * 4), oracle.allocate(24)
                    for index, identifier in enumerate(extras):
                        if not self.get_config("CardSkill.xml", identifier):
                            raise NativeOracleError("Unknown extra skill ID")
                        oracle.write32(extra_data + index * 4, identifier)
                    for offset, value in ((0, extra_data), (8, extra_data + len(extras) * 4),
                                          (16, extra_data + len(extras) * 4)):
                        oracle.write64(vector + offset, value)
                    self._call(0x9DB620, instance, vector)
                after = self.card_snapshot(instance)
                prior_ids = Counter(row["skill_id"] for row in before["skills"] if row)
                actual_ids = Counter(row["skill_id"] for row in after["skills"] if row)
                if actual_ids != prior_ids + Counter(extras):
                    raise NativeOracleError("Native extra skill vector did not bind exactly")
                preflight.append({"side": "down" if side_index == 0 else "up",
                                  "requested": wanted, "native_before_start": after,
                                  "extra_skills": list(extras), "native_instance": hex(instance)})
            for raw_card in extra_cards[side_index]:
                wanted = self.card_inputs[raw_card]
                self._call(0xA109CC, player, *(wanted[key] for key in
                           ("card_id", "level", "stars", "blessing1", "blessing2", "skin")))
            native_extras = self._pointer_deque(player + 0x68)
            expected_extras = [{key: value for key, value in row.items() if key != "down"}
                               for row in special_extras[side_index]] + [self.card_inputs[card]
                                                                       for card in extra_cards[side_index]]
            if len(native_extras) != len(expected_extras):
                raise NativeOracleError("Native preplaced extra-card count differs from requested inputs")
            for wanted, instance in zip(expected_extras, native_extras):
                actual = self.card_snapshot(instance)
                if any(actual[key] != value for key, value in wanted.items()) or actual["state"] != 2:
                    raise NativeOracleError("Native preplaced extra-card fields/state differ from inputs")
                extra_preflight.append({"side": "down" if side_index == 0 else "up",
                                        "requested": wanted, "native_before_start": actual,
                                        "native_instance": hex(instance)})
            if self._call(0xA0B8AC, player) != wall_hp[side_index] or self._call(0xA0B7A4, player) != wall_hp[side_index]:
                raise NativeOracleError("Native wall HP/max HP differs from input")
            spec = strategies[side_index]
            if spec is not None:
                self._call(0xA1057C, player, spec["id"], spec["level"], spec["round_gate"])
                actual = self.strategy_snapshot(player)
                if actual is None or any(actual[key] != spec[key] for key in spec):
                    raise NativeOracleError("Native strategy ID/level/round gate differs from inputs")
                definition = self.strategy_definitions[spec["id"]]
                expected_cd = int(definition["Pre"]) + int(definition["PrePL"] or 0) * (spec["level"] - 1)
                expected_param = self.number_definitions[int(definition["param"])][spec["level"] - 1]
                if (actual["prototype"] != int(definition["Prototype"])
                        or actual["param_value"] != expected_param
                        or actual["cooldown"] != -1 or actual["cooldown_reset_value"] != expected_cd
                        or not actual["auto_enabled"] or not actual["gate_enabled"] or actual["command_mode"]):
                    raise NativeOracleError("Native strategy numeric fields/auto mode did not bind exactly")
            elif self.strategy_snapshot(player) is not None:
                raise NativeOracleError("Disabled native strategy unexpectedly exists")
        native_rand = self._call(0x9D7050, logic)
        begin, end = oracle.read64(native_rand + 8), oracle.read64(native_rand + 16)
        if end < begin or bytes(oracle.uc.mem_read(begin, end - begin)) != bytes(tape):
            raise NativeOracleError("Native RNG tape differs from explicit input")
        if oracle.read32(native_rand) != 0 or oracle.read32(logic + 0x38) != max_turns:
            raise NativeOracleError("Native RNG position or max-turn field differs from input")
        self.input_readback = {"cards": preflight, "extra_cards": extra_preflight,
                               "special_info": special_readback, "wall_hp": list(wall_hp),
                               "max_native_turns": max_turns, "random_tape": list(tape),
                               "random_position": 0, "passed": True,
                               "strategies": [self.strategy_snapshot(oracle.read64(logic + index * 8))
                                              for index in (0, 1)],
                               "field_sources": {"Card": "Card.makeInfo 0x9d2afc..1c",
                                                 "BattleCard": "BattleCard constructor 0x9da80c",
                                                 "max_turn": "setMaxTurn 0x9d91e0 stores +0x38",
                                                 "random_tape": "setCardBattleRandInfo 0x9d7010; getter 0x9d7050",
                                                 "blessing1_blessing2_aliases": "inscription/rune; direct producer evidence/encounter-producers-0433-20261031.json",
                                                 "extra_cards": "BattlePlayer.addExtraCard 0xa109cc; makeInfo six fields; native preplaced state2",
                                                 "extra_skills": "BattleCard.initExtraSkill 0x9db620 applied to each primary deck card",
                                                 "wall_hp": "initPlayerHP 0xa10570; getPlayerHP/getPlayerMaxHP"}}
        self._call(0x9D71D8, logic)
        self.started = True
        self.boundaries.append({"kind": "explicit_battle_input", "random_tape": list(tape),
                                "max_native_turns": max_turns,
                                "wall_hp": list(wall_hp),
                                "boss_overrides": "disabled: native initPlayers(-1,-1,-1)"})
        return self.battle_snapshot()

    def _pointer_deque(self, base):
        oracle = self.oracle
        start, size = oracle.read64(base + 0x20), oracle.read64(base + 0x28)
        if size > 2000:
            raise NativeOracleError("Native deque snapshot size limit")
        map_begin = oracle.read64(base + 8)
        result = []
        for index in range(start, start + size):
            block = oracle.read64(map_begin + (index // 512) * 8)
            result.append(oracle.read64(block + (index % 512) * 8))
        return result

    def battle_snapshot(self):
        if self.logic is None or not self.started or self.failure is not None:
            raise NativeOracleError("Native battle has not passed initialization/start")
        oracle = self.oracle
        down, up = oracle.read64(self.logic), oracle.read64(self.logic + 8)
        current = oracle.read64(self.logic + 0x10)
        players = {}
        for side, player in (("down", down), ("up", up)):
            players[side] = {name: [dict(self.card_snapshot(card), native_instance=hex(card))
                                    for card in self._pointer_deque(player + offset) if card]
                             for name, offset in (("deck", 8), ("hand", 0x38),
                                                  ("field", 0x68), ("grave", 0x98))}
            value = self._call(0xA0B8AC, player) & 0xFFFFFFFF
            players[side]["wall_hp"] = value if value < 1 << 31 else value - (1 << 32)
            players[side]["strategy"] = self.strategy_snapshot(player)
        return {"turn_internal": self._call(0x9D708C, self.logic),
                "phase": self._call(0x9D7094, self.logic),
                "next_phase": self._call(0x9D709C, self.logic),
                "current_side": "down" if current == down else "up" if current == up else None,
                "battle_end": bool(self._call(0x9D70A4, self.logic)),
                "player_down_win": bool(self._call(0x9D70AC, self.logic)),
                "time_over": bool(self._call(0x9D70BC, self.logic)),
                "random_position": oracle.read32(self.logic + 0x108), "players": players}

    def step(self):
        if self.logic is None or not self.started or self.failure is not None:
            raise NativeOracleError("Native battle has not passed initialization/start")
        if self._call(0x9D70A4, self.logic):
            raise NativeOracleError("Native battle has already ended")
        self._call(0x9D7424, self.logic)
        return self.battle_snapshot()

    def run(self, *, max_steps=20_000):
        if type(max_steps) is not int or max_steps < 1:
            raise NativeOracleError("Positive microstep budget required")
        snapshots = [self.battle_snapshot()]
        for _ in range(max_steps):
            if snapshots[-1]["battle_end"]:
                return {"status": "native_battle_end", "snapshots": snapshots,
                        "microsteps": len(snapshots) - 1}
            snapshots.append(self.step())
        if snapshots[-1]["battle_end"]:
            return {"status": "native_battle_end", "snapshots": snapshots,
                    "microsteps": len(snapshots) - 1}
        raise NativeOracleError("Native microstep budget exhausted; no completed battle result")

    def receipt(self):
        return {"scope": self.provider.status, "configuration_scope": dict(self.provider.scope),
                "manifest_kind": self.provider.kind,
                "execution": "original AArch64 machine code",
                "loaded": list(self.loaded), "file_reads": list(self.provider.reads),
                "manifest_sha256": self.provider.manifest_sha256,
                "table_validations": list(self.validations),
                "combat_dependency_readiness": deepcopy(self.combat_readiness),
                "input_readback_before_start": self.input_readback,
                "effect_exec_entry_counts": dict(self.effect_entries),
                "skill_name_emissions": list(self.skill_emissions),
                "receive_damage_entries": list(self.damage_entries),
                "strategy_base_exec_entries": list(self.strategy_emissions),
                "boundaries": list(self.boundaries),
                "overrides": list(self.oracle.overrides),
                "data_boundaries": list(getattr(self.oracle, "data_boundaries", [])),
                "executor_sources": dict(EXECUTOR_SOURCES),
                "failed_closed": self.failure,
                "dependency_call_counts": dict(Counter(call.get("import", call.get("boundary"))
                                                        for call in self.oracle.calls)),
                "limitations": ["Not live calibrated", "Unknown native calls stop execution",
                                "Configuration bootstrap alone is not a completed battle",
                                "Cache candidate precedence/search paths/server equivalence are unverified",
                                "Allocator is monotonic/no reuse; free/double-free are tracked; no UAF shadow memory",
                                "Effect exec/skill-name/strategy-base entry observations do not prove successful effects or damage attribution"]}
