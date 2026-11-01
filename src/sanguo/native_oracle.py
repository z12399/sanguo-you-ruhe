"""Fail-closed AArch64 execution of the frozen local client library.

This is an optional offline mechanism oracle, not a live game adapter. Unknown
imports stop execution; they are never replaced with a zero-returning stub.
No native syscall, host filesystem, network, account or graphics call is made.
Install unicorn==2.1.4 and pyelftools==0.32 separately to use this module.
"""

from hashlib import sha256
from pathlib import Path
import struct


LIBRARY_SHA256 = "31ee9c660dfabc1e324d89e23dcdbf4e2c4cb44eb49e5c0cd6c2079c2c0a1e4a"


class NativeOracleError(RuntimeError):
    pass


class _CallRecord(dict):
    """JSON-compatible immutable record, safe to share between checkpoints."""

    def _immutable(self, *args, **kwargs):
        raise TypeError("Native call records are immutable")

    __setitem__ = __delitem__ = clear = pop = popitem = setdefault = update = __ior__ = _immutable

    def __deepcopy__(self, memo):
        return self


class NativeOracle:
    BASE = 0x10000000
    HEAP = 0x20000000
    HEAP_SIZE = 0x08000000
    STACK = 0x40000000
    STACK_SIZE = 0x00100000
    STUBS = 0x50000000
    RETURN = 0x60000000
    TLS = 0x61000000
    OBJECTS = 0x62000000
    CANARY = 0x64D38B219AF07500

    def __init__(self, library):
        try:
            import unicorn as uc
            from unicorn import arm64_const as regs
            from elftools.elf.elffile import ELFFile
        except ImportError as exc:
            raise NativeOracleError("Optional oracle needs unicorn==2.1.4 and pyelftools==0.32") from exc
        self.uc_api, self.regs = uc, regs
        raw = Path(library).read_bytes()
        if sha256(raw).hexdigest() != LIBRARY_SHA256:
            raise NativeOracleError("Native library differs from frozen evidence")
        import io
        elf = ELFFile(io.BytesIO(raw))
        if elf["e_machine"] != "EM_AARCH64" or elf.elfclass != 64:
            raise NativeOracleError("Expected ELF64 AArch64")
        self.uc = uc.Uc(uc.UC_ARCH_ARM64, uc.UC_MODE_ARM)
        loads = [s for s in elf.iter_segments() if s["p_type"] == "PT_LOAD"]
        end = max(s["p_vaddr"] + s["p_memsz"] for s in loads)
        self.uc.mem_map(self.BASE, (end + 0xFFF) & ~0xFFF)
        self.writable_regions = []
        for segment in loads:
            self.write_memory(self.BASE + segment["p_vaddr"], segment.data())
        for start, size in [(self.HEAP, self.HEAP_SIZE), (self.STACK, self.STACK_SIZE),
                            (self.STUBS, 0x10000), (self.RETURN, 0x1000), (self.TLS, 0x1000), (self.OBJECTS, 0x1000)]:
            self.uc.mem_map(start, size)
        self.cursor = self.HEAP
        self.allocations = {}
        self.freed_allocations = {}
        self.imports = {}
        self.data_imports = {}
        self.stub_handlers = {}
        self.overrides = []
        self.calls = []
        symbols = elf.get_section_by_name(".dynsym")
        self.symbols = {s.name: self.BASE + s["st_value"] for s in symbols.iter_symbols()
                        if s.name and s["st_shndx"] != "SHN_UNDEF"}
        for section in elf.iter_sections():
            if section["sh_type"] != "SHT_RELA":
                continue
            table = elf.get_section(section["sh_link"])
            for relocation in section.iter_relocations():
                kind = relocation["r_info_type"]
                if kind == 1027:  # R_AARCH64_RELATIVE
                    value = self.BASE + relocation["r_addend"]
                elif kind in {257, 1025, 1026}:  # ABS64/GLOB_DAT/JUMP_SLOT
                    symbol = table.get_symbol(relocation["r_info_sym"])
                    if symbol["st_shndx"] == "SHN_UNDEF":
                        name = symbol.name
                        if name not in self.imports:
                            if symbol["st_info"]["type"] == "STT_OBJECT":
                                address = self.OBJECTS + len(self.data_imports) * 16
                                self.data_imports[name] = address
                            else:
                                address = self.STUBS + len(self.imports) * 16
                            self.imports[name] = address
                        value = self.imports[name] + relocation["r_addend"]
                    else:
                        value = self.BASE + symbol["st_value"] + relocation["r_addend"]
                else:
                    raise NativeOracleError(f"Unsupported ELF relocation {kind}")
                self.write64(self.BASE + relocation["r_offset"], value)
        for segment in loads:
            start = segment["p_vaddr"] & ~0xFFF
            finish = (segment["p_vaddr"] + segment["p_memsz"] + 0xFFF) & ~0xFFF
            flags = segment["p_flags"]
            protection = ((uc.UC_PROT_READ if flags & 4 else 0)
                          | (uc.UC_PROT_WRITE if flags & 2 else 0)
                          | (uc.UC_PROT_EXEC if flags & 1 else 0))
            self.uc.mem_protect(self.BASE + start, finish - start, protection)
            if flags & 2:
                self.writable_regions.append((self.BASE + start, finish - start))
        self.import_names = {address: name for name, address in self.imports.items()}
        self.uc.hook_add(uc.UC_HOOK_CODE, self._import_call, begin=self.STUBS, end=self.STUBS + 0xFFFF)
        self.uc.hook_add(uc.UC_HOOK_MEM_READ | uc.UC_HOOK_MEM_WRITE, self._data_access,
                         begin=self.OBJECTS, end=self.OBJECTS + 0xFFF)
        self.uc.reg_write(regs.UC_ARM64_REG_TPIDR_EL0, self.TLS)
        self.uc.reg_write(regs.UC_ARM64_REG_CPACR_EL1, 3 << 20)
        self.write64(self.TLS + 0x28, self.CANARY)
        if "__stack_chk_guard" in self.data_imports:
            self.write64(self.data_imports["__stack_chk_guard"], self.CANARY)
        self.data_boundaries = [{"name": "__stack_chk_guard", "policy": "fixed isolated ABI canary, same as TLS+0x28"}]

    def checkpoint(self):
        """Capture a reusable isolated VM state; no host callback state included.

        Wrappers must additionally snapshot their own observer/guard/lifecycle
        state. Restore is restricted to this exact VM and unchanged boundaries.
        """
        ranges = [*self.writable_regions, (self.HEAP, self.cursor-self.HEAP),
                  (self.STACK, self.STACK_SIZE), (self.TLS, 0x1000), (self.OBJECTS, 0x1000)]
        result = {"owner": self, "cpu": self.uc.context_save(),
                "memory": [(start, bytes(self.uc.mem_read(start, size))) for start, size in ranges if size],
                "cursor": self.cursor, "allocations": dict(self.allocations),
                "freed_allocations": dict(self.freed_allocations), "calls": tuple(self.calls),
                "imports": dict(self.imports), "overrides": list(self.overrides),
                "stub_handlers": dict(self.stub_handlers)}
        if getattr(self, "readonly_memory_listeners", ()):
            result["readonly_memory_listener_identity"] = self.readonly_memory_listeners
        return result

    def restore(self, checkpoint):
        if checkpoint.get("owner") is not self:
            raise NativeOracleError("Checkpoint belongs to a different native VM")
        if (checkpoint["imports"] != self.imports or checkpoint["overrides"] != self.overrides
                or checkpoint["stub_handlers"] != self.stub_handlers):
            raise NativeOracleError("Native boundaries changed after checkpoint")
        if checkpoint.get("readonly_memory_listener_identity", ()) != getattr(self, "readonly_memory_listeners", ()):
            raise NativeOracleError("Readonly memory listener boundary changed after checkpoint")
        start, end = checkpoint["cursor"], self.cursor
        # Memory beyond the captured heap was zero in the checkpoint. Clear it
        # before reusing addresses, rather than retaining a prior battle's data.
        while start < end:
            size = min(1 << 20, end-start)
            self.write_memory(start, b"\0" * size)
            start += size
        for address, raw in checkpoint["memory"]:
            self.write_memory(address, raw)
        self.uc.context_restore(checkpoint["cpu"])
        self.cursor = checkpoint["cursor"]
        self.allocations = dict(checkpoint["allocations"])
        self.freed_allocations = dict(checkpoint["freed_allocations"])
        self.calls = list(checkpoint["calls"])

    def register_readonly_memory_listener(self, listener):
        """Normal source-versioned observation extension; never an override."""
        if not callable(getattr(listener, "before_host_write", None)) or not callable(getattr(listener, "after_host_write", None)):
            raise NativeOracleError("Readonly listener requires before/after methods")
        listeners = getattr(self, "readonly_memory_listeners", ())
        if listener in listeners:
            raise NativeOracleError("Duplicate readonly memory listener")
        self.readonly_memory_listeners = (*listeners, listener)

    def write_memory(self, address, payload):
        """Notify exact host writes; same original payload, one original write.

        Native emulated instructions are observed by the existing memory hook.
        The no-listener path does not create counters/events or copy the payload.
        """
        listeners = getattr(self, "readonly_memory_listeners", ())
        if not listeners:
            return self.uc.mem_write(address, payload)
        tokens = [(p, p.before_host_write(address, bytes(payload))) for p in listeners]
        try:
            result = self.uc.mem_write(address, payload)
        except BaseException:
            for p, token in tokens:
                failed = getattr(p, "failed_host_write", None)
                if failed is not None: failed(token)
            raise
        for p, token in tokens: p.after_host_write(token)
        return result

    def _data_access(self, uc, access, address, size, value, context):
        guard = self.data_imports.get("__stack_chk_guard")
        if access == self.uc_api.UC_MEM_READ and guard is not None and guard <= address and address + size <= guard + 8:
            return
        name = next((name for name, start in self.data_imports.items() if start <= address < start + 16), "unmapped object")
        raise NativeOracleError(f"Unsupported native data import access {name}; no result accepted")

    def make_stub(self, name, callback):
        """Register an explicit dependency boundary, never a fallback handler.

        callback(oracle, eight_integer_arguments) returns x0 or None for void.
        The caller must disclose all such boundaries in its oracle receipt.
        """
        if name in self.imports:
            raise NativeOracleError("Duplicate native stub name " + name)
        address = self.STUBS + len(self.imports) * 16
        if address >= self.STUBS + 0x10000:
            raise NativeOracleError("Oracle import table limit")
        self.imports[name] = address
        self.import_names[address] = name
        self.stub_handlers[name] = callback
        return address

    def override(self, symbol_or_va, callback, *, label):
        """Inject a named IO/config boundary; does not imply semantic identity."""
        if not label:
            raise NativeOracleError("Native override requires a disclosed label")
        address = self.symbols[symbol_or_va] if isinstance(symbol_or_va, str) else self.BASE + symbol_or_va
        def hook(uc, pc, size, context):
            arguments = [uc.reg_read(getattr(self.regs, "UC_ARM64_REG_X" + str(i))) for i in range(8)]
            self.calls.append(_CallRecord(boundary=label, address=address, arguments=tuple(arguments)))
            result = callback(self, arguments)
            if result is not None:
                uc.reg_write(self.regs.UC_ARM64_REG_X0, result & 0xFFFFFFFFFFFFFFFF)
            uc.reg_write(self.regs.UC_ARM64_REG_PC, uc.reg_read(self.regs.UC_ARM64_REG_LR))
        self.uc.hook_add(self.uc_api.UC_HOOK_CODE, hook, begin=address, end=address)
        self.overrides.append({"label": label, "address": address, "symbol_or_va": symbol_or_va})

    def cpp_string(self, value):
        """Construct the frozen library's libc++ 24-byte string ABI."""
        raw = value.encode("utf-8") if isinstance(value, str) else bytes(value)
        obj = self.allocate(24)
        if len(raw) <= 22:
            self.write_memory(obj, bytes([len(raw) << 1]) + raw + b"\0")
        else:
            data = self.bytes(raw)
            self.write64(obj, self.allocations[data] | 1)
            self.write64(obj + 8, len(raw))
            self.write64(obj + 16, data)
        return obj

    def read_cpp_string(self, obj):
        header = self.uc.mem_read(obj, 1)[0]
        if header & 1:
            length, data = self.read64(obj + 8), self.read64(obj + 16)
        else:
            length, data = header >> 1, obj + 1
        if length > 1_000_000:
            raise NativeOracleError("Native string size limit")
        return bytes(self.uc.mem_read(data, length))

    def allocate(self, size):
        if type(size) is not int or size < 0:
            raise NativeOracleError("Invalid allocation size")
        size = max(16, (size + 15) & ~15)
        address = self.cursor
        self.cursor += size
        if self.cursor > self.HEAP + self.HEAP_SIZE:
            raise NativeOracleError("Oracle heap limit")
        self.allocations[address] = size
        return address

    def write64(self, address, value):
        self.write_memory(address, struct.pack("<Q", value & 0xFFFFFFFFFFFFFFFF))

    def read64(self, address):
        return struct.unpack("<Q", self.uc.mem_read(address, 8))[0]

    def write32(self, address, value):
        self.write_memory(address, struct.pack("<I", value & 0xFFFFFFFF))

    def read32(self, address, *, signed=False):
        return struct.unpack("<i" if signed else "<I", self.uc.mem_read(address, 4))[0]

    def bytes(self, value):
        address = self.allocate(len(value) + 1)
        self.write_memory(address, value + b"\0")
        return address

    def string(self, address, maximum=1_000_000):
        if type(maximum) is not int or maximum <= 0:
            raise NativeOracleError("C string bound must be positive")
        result = bytearray()
        while len(result) < maximum:
            current = address + len(result)
            size = min(256, 0x1000-(current & 0xFFF), maximum-len(result))
            value = self._host_read(current, size)
            end = value.find(b"\0")
            if end >= 0:
                result.extend(value[:end])
                return bytes(result)
            result.extend(value)
        raise NativeOracleError("Unterminated native string")

    def _host_read(self, address, size):
        # Unicorn's host mem_read does not invoke guest memory hooks. Preserve
        # the same fail-closed policy for libc callbacks reading data imports.
        if address < self.OBJECTS + 0x1000 and address + size > self.OBJECTS:
            raise NativeOracleError("Libc callback attempted an unsupported data-import read")
        return bytes(self.uc.mem_read(address, size))

    def compare_strings(self, left, right, limit=None, maximum=1_000_000):
        if limit is not None and (type(limit) is not int or limit < 0):
            raise NativeOracleError("Invalid strncmp bound")
        if limit == 0:
            return 0
        offset = 0
        while offset < maximum and (limit is None or offset < limit):
            a, b = left+offset, right+offset
            size = min(256, 0x1000-(a & 0xFFF), 0x1000-(b & 0xFFF), maximum-offset)
            if limit is not None:
                size = min(size, limit-offset)
            first, second = self._host_read(a, size), self._host_read(b, size)
            for x, y in zip(first, second):
                if x != y:
                    return x-y
                if x == 0:
                    return 0
            offset += size
        if limit is not None and offset == limit:
            return 0
        raise NativeOracleError("Native string comparison exceeds bounded oracle scope")

    def call(self, symbol_or_va, *arguments, instruction_limit=2_000_000):
        if type(instruction_limit) is not int or instruction_limit <= 0:
            raise NativeOracleError("Native instruction limit must be a positive integer")
        if isinstance(symbol_or_va, str):
            if symbol_or_va not in self.symbols:
                raise NativeOracleError("Unknown native symbol " + symbol_or_va)
            address = self.symbols[symbol_or_va]
        else:
            address = self.BASE + symbol_or_va
        if len(arguments) > 8 or any(type(value) is not int for value in arguments):
            raise NativeOracleError("Only register integer/pointer arguments are implemented")
        for i, argument in enumerate(arguments):
            self.uc.reg_write(getattr(self.regs, "UC_ARM64_REG_X" + str(i)), argument & 0xFFFFFFFFFFFFFFFF)
        self.uc.reg_write(self.regs.UC_ARM64_REG_SP, self.STACK + self.STACK_SIZE - 0x100)
        self.uc.reg_write(self.regs.UC_ARM64_REG_LR, self.RETURN)
        self.uc.reg_write(self.regs.UC_ARM64_REG_X29, 0)
        try:
            self.uc.emu_start(address, self.RETURN, count=instruction_limit)
        except self.uc_api.UcError as exc:
            pc = self.uc.reg_read(self.regs.UC_ARM64_REG_PC)
            raise NativeOracleError(f"Native execution stopped at {pc-self.BASE:#x}: {exc}") from exc
        if self.uc.reg_read(self.regs.UC_ARM64_REG_PC) != self.RETURN:
            raise NativeOracleError("Native instruction limit; no usable result")
        return self.uc.reg_read(self.regs.UC_ARM64_REG_X0)

    def _import_call(self, uc, address, size, context):
        name = self.import_names.get(address)
        if name is None:
            raise NativeOracleError("Execution entered unknown import address")
        args = [uc.reg_read(getattr(self.regs, "UC_ARM64_REG_X" + str(i))) for i in range(8)]
        self.calls.append(_CallRecord({"import": name, "arguments": tuple(args)}))
        if name in self.stub_handlers:
            result = self.stub_handlers[name](self, args)
            if result is None:
                result = uc.reg_read(self.regs.UC_ARM64_REG_X0)
        elif name in {"malloc", "_Znwm", "_Znam"}:
            result = self.allocate(args[0])
        elif name == "calloc":
            result = self.allocate(args[0] * args[1])
        elif name in {"free", "_ZdlPv", "_ZdaPv"}:
            if args[0] and args[0] not in self.allocations:
                label = "Double free" if args[0] in self.freed_allocations else "Free of unknown allocation"
                raise NativeOracleError(label + "; native execution is not usable")
            if args[0]:
                self.freed_allocations[args[0]] = self.allocations.pop(args[0])
            result = 0
        elif name in {"memcpy", "memmove"}:
            self.write_memory(args[0], bytes(uc.mem_read(args[1], args[2])))
            result = args[0]
        elif name == "memset":
            self.write_memory(args[0], bytes([args[1] & 255]) * args[2])
            result = args[0]
        elif name == "strlen":
            result = len(self.string(args[0]))
        elif name in {"strcmp", "strncmp"}:
            result = self.compare_strings(args[0], args[1], args[2] if name == "strncmp" else None)
        else:
            raise NativeOracleError(f"Unimplemented native import {name}; no result accepted")
        uc.reg_write(self.regs.UC_ARM64_REG_X0, result & 0xFFFFFFFFFFFFFFFF)
        uc.reg_write(self.regs.UC_ARM64_REG_PC, uc.reg_read(self.regs.UC_ARM64_REG_LR))
