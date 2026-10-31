import io
import struct
import threading
import time
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from sanguo.read_only_memory import (
    AdbReadOnlyMemory, AVD, HELPER, HELPER_SHA256, MAX_REQUEST, PACKAGE, SERIAL,
    ReadBudgets, ReadOnlyMemoryError, ReadableMaps,
    _AdbRawTunnel as OriginalRawTunnel,
)


class WireOutput:
    def __init__(self, initial=b"SGR1"):
        self.data = bytearray(initial)
        self.condition = threading.Condition()
        self.closed = False

    def add(self, value):
        with self.condition:
            self.data.extend(value)
            self.condition.notify_all()

    def read(self, count):
        with self.condition:
            while not self.data and not self.closed:
                self.condition.wait()
            if not self.data:
                return b""
            # Fragment both the magic and reply headers deliberately.
            size = min(count, 3, len(self.data))
            result = bytes(self.data[:size])
            del self.data[:size]
            return result

    def close(self):
        with self.condition:
            self.closed = True
            self.condition.notify_all()


class WireInput:
    def __init__(self, parent):
        self.parent, self.partial, self.closed = parent, bytearray(), False

    def write(self, value):
        size = min(len(value), 5)
        self.partial.extend(value[:size])
        while len(self.partial) >= 12:
            packet = bytes(self.partial[:12])
            del self.partial[:12]
            address, count = struct.unpack("<QI", packet)
            self.parent.requests.append((address, count))
            response = self.parent.response(address, count)
            if response is not None:
                self.parent.stdout.add(response)
        return size

    def flush(self):
        pass

    def close(self):
        self.closed = True


class FakeTunnel:
    def __init__(self, response=None, magic=b"SGR1"):
        self.stdout, self.requests = WireOutput(magic), []
        self.stdin = WireInput(self)
        self.response = response or (lambda address, count: struct.pack("<iI", 0, count) + bytes(range(count)))
        self.terminated = False

    def terminate(self):
        self.terminated = True
        self.stdout.close()

    kill = terminate

    def wait(self, timeout=None):
        return 0

    def close(self):
        self.stdout.close()


class ReadOnlyMemoryTests(unittest.TestCase):
    def setUp(self):
        self.commands = []
        self.tunnel = FakeTunnel()
        self.avd, self.pids = b"SanguoResearch11\r\r\nOK\r\r\n", b"123\n"
        self.helper_hash = f"{HELPER_SHA256}  {HELPER}\n".encode("ascii")
        self.maps = b"1000-2000 r--p 0000 00:00 0\n2000-3000 rw-p 0000 00:00 0\n4000-5000 ---p 0000 00:00 0\nffffffffff600000-ffffffffff601000 --xp 0000 00:00 0\n"
        self.run_patch = patch("sanguo.read_only_memory.subprocess.run", side_effect=self.run_command)
        self.tunnel_patch = patch("sanguo.read_only_memory._AdbRawTunnel", return_value=self.tunnel)
        self.run_patch.start()
        self.factory = self.tunnel_patch.start()
        self.addCleanup(self.run_patch.stop)
        self.addCleanup(self.tunnel_patch.stop)

    def run_command(self, command, **kwargs):
        self.commands.append(command)
        self.assertEqual(command[1:7], ["-H", "127.0.0.1", "-P", "5037", "-s", SERIAL])
        arguments = command[7:]
        if arguments == ["emu", "avd", "name"]:
            data = self.avd
        elif arguments == ["shell", "pidof", PACKAGE]:
            data = self.pids
        elif arguments == ["shell", "sha256sum", HELPER]:
            data = self.helper_hash
        elif arguments == ["shell", "cat", "/proc/123/maps"]:
            data = self.maps
        else:
            self.fail("Unexpected device command")
        return SimpleNamespace(returncode=0, stdout=data)

    def channel(self, **kwargs):
        channel = AdbReadOnlyMemory("adb.exe", 123, **kwargs)
        self.addCleanup(channel.close)
        return channel

    def test_raw_packed_requests_fragmented_io_and_callback_compatibility(self):
        channel = self.channel()
        self.assertEqual(channel(0x1FFC, 8), bytes(range(8)))
        self.assertEqual(channel.read(0x1000, 4), bytes(range(4)))
        self.assertEqual(self.tunnel.requests, [(0x1FFC, 8), (0x1000, 4)])
        self.assertEqual(channel.statistics["requests"], 2)
        self.assertEqual(channel.statistics["requested_bytes"], 12)
        self.assertNotIn("pid", channel.statistics)
        self.assertNotIn("ranges", channel.statistics)
        self.assertTrue(channel.statistics["remote_helper_verified_before_session"])
        self.assertEqual(channel.statistics["helper_sha256"], HELPER_SHA256)
        self.assertEqual(len(self.commands), 4)

    def test_map_gaps_permission_and_range_integer_limits_reject_before_io(self):
        channel = self.channel()
        for address, count, code in ((0x3000, 1, "outside_readable_maps"),
                                      (0x2FFF, 2, "outside_readable_maps"),
                                      (0x4000, 1, "outside_readable_maps"),
                                      (True, 1, "invalid_read_request"),
                                      (0x1000, True, "invalid_read_request"),
                                      (0x1000, 0, "invalid_read_request"),
                                      (0x1000, MAX_REQUEST + 1, "invalid_read_request"),
                                      ((1 << 63) - 1, 1, "invalid_read_request")):
            with self.subTest(code=code), self.assertRaises(ReadOnlyMemoryError) as caught:
                channel.read(address, count)
            self.assertEqual(caught.exception.code, code)
        self.assertEqual(self.tunnel.requests, [])

    def test_fixed_avd_serial_and_pid_guard_before_helper(self):
        with self.assertRaises(ValueError):
            self.channel(serial="emulator-1234")
        self.avd = b"OtherAVD\nOK\n"
        with self.assertRaises(ReadOnlyMemoryError) as caught:
            self.channel()
        self.assertEqual(caught.exception.code, "wrong_research_avd")
        self.avd, self.pids = b"SanguoResearch11\nOK\n", b"124\n"
        with self.assertRaises(ReadOnlyMemoryError) as caught:
            self.channel()
        self.assertEqual(caught.exception.code, "process_id_changed_or_ambiguous")
        self.factory.assert_not_called()

    def test_pid_bound_provided_maps_skip_cat_and_do_not_expose_addresses_in_repr(self):
        maps = ReadableMaps(123, ((0x1000, 0x2000),))
        self.assertEqual(repr(maps), "ReadableMaps()")
        channel = self.channel(readable_maps=maps)
        self.assertEqual(len(self.commands), 3)
        self.assertEqual(channel(0x1000, 2), b"\x00\x01")
        with self.assertRaises(ReadOnlyMemoryError) as caught:
            self.channel(readable_maps=ReadableMaps(124, ((0x1000, 0x2000),)))
        self.assertEqual(caught.exception.code, "maps_process_mismatch")

    def test_maps_parser_keeps_only_readable_ranges_and_handles_high_unreadable_tail(self):
        parsed = ReadableMaps.from_proc_maps(123, self.maps)
        self.assertEqual(parsed.ranges, ((0x1000, 0x2000), (0x2000, 0x3000)))
        self.assertTrue(parsed.contains(0x1FFF, 2))
        self.assertFalse(parsed.contains(0x2FFF, 2))
        for text in ("garbage", "2000-3000 r--p 0 0 0\n1000-2000 r--p 0 0 0", "1000-2000 ---p 0 0 0"):
            with self.assertRaises(ReadOnlyMemoryError):
                ReadableMaps.from_proc_maps(123, text)

    def test_error_or_short_frames_abort_only_tunnel_and_cannot_resume(self):
        for reply, code in ((struct.pack("<iI", 5, 0), "remote_read_failed"),
                             (struct.pack("<iI", 5, 1), "invalid_helper_frame"),
                             (struct.pack("<iI", -1, 0), "invalid_helper_frame"),
                             (struct.pack("<iI", 0, 3), "short_helper_read"),
                             (struct.pack("<iI", 0, MAX_REQUEST + 1), "invalid_helper_frame")):
            self.tunnel = FakeTunnel(response=lambda address, count, data=reply: data)
            self.factory.return_value = self.tunnel
            channel = self.channel()
            with self.assertRaises(ReadOnlyMemoryError) as caught:
                channel.read(0x1000, 4)
            self.assertEqual(caught.exception.code, code)
            self.assertTrue(self.tunnel.terminated)
            with self.assertRaises(ReadOnlyMemoryError):
                channel.read(0x1000, 4)

    def test_per_request_deadline_does_not_block_caller_and_aborts_tunnel(self):
        self.tunnel.response = lambda address, count: None
        channel = self.channel(deadline_seconds=0.04)
        start = time.monotonic()
        with self.assertRaises(ReadOnlyMemoryError) as caught:
            channel.read(0x1000, 4)
        self.assertEqual(caught.exception.code, "read_deadline")
        self.assertLess(time.monotonic() - start, 0.3)
        self.assertTrue(self.tunnel.terminated)

    def test_budget_is_total_and_failure_cannot_be_used_for_extra_io(self):
        channel = self.channel(budgets=ReadBudgets(max_requests=1, max_bytes=8))
        channel.read(0x1000, 4)
        with self.assertRaises(ReadOnlyMemoryError) as caught:
            channel.read(0x1000, 4)
        self.assertEqual(caught.exception.code, "read_budget_exceeded")
        self.assertEqual(len(self.tunnel.requests), 1)
        self.assertTrue(channel.statistics["closed"])

    def test_invalid_magic_and_input_types_fail_without_private_exception_output(self):
        self.tunnel = FakeTunnel(magic=b"FAIL")
        self.factory.return_value = self.tunnel
        with self.assertRaises(ReadOnlyMemoryError) as caught:
            self.channel()
        self.assertEqual(caught.exception.code, "invalid_helper_magic")
        self.assertTrue(self.tunnel.terminated)
        for value in (True, 0, -1, 1 << 31):
            with self.assertRaises(ValueError):
                AdbReadOnlyMemory("adb.exe", value)
        for deadline in (True, 0, 26, float("nan")):
            with self.assertRaises(ValueError):
                self.channel(deadline_seconds=deadline)

    def test_concurrent_reads_are_rejected_immediately_instead_of_extending_deadline(self):
        channel = self.channel()
        channel._lock.acquire()
        try:
            with self.assertRaises(ReadOnlyMemoryError) as caught:
                channel.read(0x1000, 4)
            self.assertEqual(caught.exception.code, "concurrent_read_rejected")
        finally:
            channel._lock.release()

    def test_internal_raw_tunnel_rejects_text_pid_before_socket_or_exec_service(self):
        with patch("sanguo.read_only_memory.socket.create_connection") as connect:
            for value in ("123", "123;echo", True, 0, 1 << 31):
                with self.assertRaises(ValueError):
                    OriginalRawTunnel(value, 25)
            connect.assert_not_called()

    def test_remote_helper_hash_filename_and_extra_output_are_checked_each_session(self):
        for output in (f"{'0' * 64}  {HELPER}\n", f"{HELPER_SHA256}  /wrong/path\n",
                       f"{HELPER_SHA256}  {HELPER}\nextra\n", "not-a-hash path\n"):
            self.helper_hash = output.encode("ascii")
            with self.assertRaises(ReadOnlyMemoryError) as caught:
                self.channel()
            self.assertEqual(caught.exception.code, "remote_helper_fingerprint_mismatch")
        self.factory.assert_not_called()
        self.helper_hash = f"{HELPER_SHA256}  {HELPER}\n".encode("ascii")
        self.factory.side_effect = lambda *args: FakeTunnel()
        self.channel().close()
        self.channel().close()
        self.assertEqual(sum(command[7:] == ["shell", "sha256sum", HELPER]
                             for command in self.commands), 6)

    def test_slow_drip_raw_handshake_cannot_extend_absolute_setup_deadline(self):
        clock = [0.0]
        class DripSocket:
            def __init__(self):
                self.data, self.timeouts, self.closed = bytearray(b"OKAYOKAY"), [], False
                self.receives = 0
            def setsockopt(self, *args):
                pass
            def settimeout(self, value):
                self.timeouts.append(value)
            def sendall(self, value):
                pass
            def recv(self, count):
                # Model the reviewer's 30ms per byte, ignoring the fake
                # socket timeout so the monotonic post-read check matters.
                self.receives += 1
                clock[0] += 0.030
                value = bytes(self.data[:1])
                del self.data[:1]
                return value
            def close(self):
                self.closed = True
        raw = DripSocket()
        with patch("sanguo.read_only_memory.time.monotonic", side_effect=lambda: clock[0]), \
                patch("sanguo.read_only_memory.socket.create_connection", return_value=raw):
            with self.assertRaises(ReadOnlyMemoryError) as caught:
                OriginalRawTunnel(123, 0.040)
        self.assertEqual(caught.exception.code, "adb_raw_setup_deadline")
        self.assertTrue(raw.closed)
        self.assertLess(raw.receives, 8)
        self.assertLessEqual(clock[0], 0.060)
        self.assertTrue(all(later <= earlier for earlier, later in zip(raw.timeouts, raw.timeouts[1:])))


if __name__ == "__main__":
    unittest.main()
