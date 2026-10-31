"""Optional real-ELF checks; normal unit tests do not need a local game APK."""
import importlib.util
import os
from pathlib import Path
import struct
import unittest

from sanguo.native_oracle import NativeOracle, NativeOracleError


LIBRARY = os.environ.get("SANGUO_NATIVE_LIBRARY")
AVAILABLE = bool(LIBRARY and Path(LIBRARY).is_file()
                 and importlib.util.find_spec("unicorn") and importlib.util.find_spec("elftools"))


@unittest.skipUnless(AVAILABLE, "Optional frozen ELF and oracle dependencies required")
class NativeOracleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.oracle = NativeOracle(LIBRARY)
        cls.baseline = cls.oracle.checkpoint()

    def setUp(self):
        self.oracle.restore(self.baseline)

    def test_true_native_getter_reads_wraps_and_resets(self):
        o = self.oracle
        obj, data = o.allocate(32), o.bytes(bytes([1, 100, 50]))
        o.write64(obj + 8, data)
        o.write64(obj + 16, data + 3)
        self.assertEqual([o.call(0xA52158, obj) for _ in range(5)], [1, 100, 50, 1, 100])
        o.call(0xA523D4, obj)
        self.assertEqual(o.read32(obj), 0)
        self.assertEqual(o.calls, [])

    def test_nonpositive_and_boolean_instruction_budgets_are_rejected(self):
        for count in (0, -1, True, 1.5):
            with self.subTest(count=count), self.assertRaises(NativeOracleError):
                self.oracle.call(0xA523D4, self.oracle.HEAP, instruction_limit=count)
        with self.assertRaisesRegex(NativeOracleError, "instruction limit"):
            self.oracle.call(0xA523D4, self.oracle.HEAP, instruction_limit=1)

    def test_guest_data_imports_are_not_zero_returning_function_stubs(self):
        o = self.oracle
        code = o.bytes(struct.pack("<II", 0xF9400000, 0xD65F03C0))  # ldr x0,[x0]; ret
        o.uc.ctl_remove_cache(code, code+8)
        self.assertEqual(o.call(code-o.BASE, o.data_imports["__stack_chk_guard"]), o.CANARY)
        for name in ("stdout", "stderr", "__sF"):
            with self.subTest(name=name), self.assertRaisesRegex(NativeOracleError, "data import"):
                o.call(code-o.BASE, o.data_imports[name])
        with self.assertRaisesRegex(NativeOracleError, "data-import"):
            o.string(o.data_imports["stdout"])

    def test_native_code_cannot_write_readonly_elf(self):
        o = self.oracle
        code = o.bytes(struct.pack("<II", 0xF9000001, 0xD65F03C0))  # str x1,[x0]; ret
        o.uc.ctl_remove_cache(code, code+8)
        with self.assertRaisesRegex(NativeOracleError, "WRITE_PROT"):
            o.call(code-o.BASE, o.BASE + 0xA523D4, 0)

    def test_double_free_is_not_hidden_by_monotonic_heap(self):
        o = self.oracle
        value = o.allocate(32)
        free = o.imports["free"]-o.BASE
        o.call(free, value)
        with self.assertRaisesRegex(NativeOracleError, "Double free"):
            o.call(free, value)

    def test_checkpoint_restores_native_bytes_and_clears_reclaimed_tail(self):
        o = self.oracle
        value = o.allocate(32)
        o.write32(value, 123)
        point = o.checkpoint()
        tail = o.allocate(32)
        o.uc.mem_write(tail, b"\xff" * 32)
        o.call(0xA523D4, value)
        o.restore(point)
        self.assertEqual(o.read32(value), 123)
        self.assertEqual(bytes(o.uc.mem_read(tail, 32)), b"\0" * 32)
        self.assertNotIn(tail, o.allocations)
        self.assertEqual(o.cursor, tail)

    def test_later_checkpoint_restores_call_history_after_earlier_restore(self):
        o = self.oracle
        early = o.checkpoint()
        value = o.bytes(b"abc")
        self.assertEqual(o.call(o.imports["strlen"]-o.BASE, value), 3)
        later = o.checkpoint()
        calls = list(o.calls)
        o.restore(early)
        self.assertEqual(o.calls, [])
        o.restore(later)
        self.assertEqual(o.calls, calls)
        self.assertEqual(o.string(value), b"abc")

    def test_strncmp_respects_n_and_stops_at_first_difference(self):
        o = self.oracle
        first = o.bytes(b"abc" + b"x" * 20000)
        second = o.bytes(b"abd")
        self.assertEqual(o.compare_strings(first, second, 2), 0)
        self.assertLess(o.compare_strings(first, second, 3), 0)
        self.assertEqual(o.compare_strings(0, 0, 0), 0)
        self.assertEqual(len(o.string(first)), 20003)


if __name__ == "__main__":
    unittest.main()
