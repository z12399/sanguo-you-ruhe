"""Fixed-research-AVD read-only memory channel; no general device command API."""

from dataclasses import dataclass, field
from hashlib import sha256
import math
from pathlib import Path
import queue
import re
import socket
import struct
import subprocess
import threading
import time


SERIAL = "emulator-5582"
AVD = "SanguoResearch11"
PACKAGE = "org.longs.cardgame.google"
HELPER = "/data/local/tmp/sanguo-readonly-memory-v1"
HELPER_SHA256 = "af71bcbd11d40d4d765a26524bef197c639657ed8126c46b9075715e23d321b1"
SOURCE_SHA256 = sha256(Path(__file__).read_bytes()).hexdigest()
MAX_REQUEST = 1024 * 1024


class ReadOnlyMemoryError(RuntimeError):
    """Fixed public codes; never include memory addresses or device output."""

    def __init__(self, code, *, remote_errno=None):
        super().__init__(code)
        self.code, self.remote_errno = code, remote_errno


@dataclass(frozen=True)
class ReadBudgets:
    max_requests: int = 100000
    max_bytes: int = 256 * 1024 * 1024

    def __post_init__(self):
        if any(type(value) is not int or value < 1 for value in (self.max_requests, self.max_bytes)):
            raise ValueError("Read budgets require positive integers")


@dataclass(frozen=True)
class ReadableMaps:
    """Private PID-bound readable ranges. repr deliberately omits pointers."""

    pid: int = field(repr=False)
    ranges: tuple = field(repr=False)

    def __post_init__(self):
        if type(self.pid) is not int or not 1 <= self.pid <= 2147483647:
            raise ValueError("A positive explicit process ID is required")
        if not isinstance(self.ranges, tuple) or not self.ranges:
            raise ValueError("Readable map ranges must be a nonempty tuple")
        previous = 0
        for entry in self.ranges:
            if (not isinstance(entry, tuple) or len(entry) != 2
                    or any(type(n) is not int for n in entry)
                    or not 0 <= entry[0] < entry[1] <= 1 << 64 or entry[0] < previous):
                raise ValueError("Readable maps must be ordered nonoverlapping uint64 ranges")
            previous = entry[1]

    @classmethod
    def from_proc_maps(cls, pid, text):
        if isinstance(text, bytes):
            try:
                text = text.decode("utf-8", errors="strict")
            except UnicodeDecodeError:
                raise ReadOnlyMemoryError("invalid_maps_encoding") from None
        if not isinstance(text, str):
            raise TypeError("maps must be proc-maps text")
        ranges, last_end = [], 0
        for line in text.splitlines():
            if not line.strip():
                continue
            parts = line.split(maxsplit=5)
            if (len(parts) < 5 or not re.fullmatch(r"[0-9a-fA-F]+-[0-9a-fA-F]+", parts[0])
                    or not re.fullmatch(r"[r-][w-][x-][ps]", parts[1])):
                raise ReadOnlyMemoryError("invalid_maps_format")
            start, end = (int(value, 16) for value in parts[0].split("-"))
            if not 0 <= start < end <= 1 << 64 or start < last_end:
                raise ReadOnlyMemoryError("invalid_maps_order")
            last_end = end
            if parts[1][0] == "r":
                ranges.append((start, end))
        try:
            return cls(pid, tuple(ranges))
        except ValueError:
            raise ReadOnlyMemoryError("invalid_readable_maps") from None

    def contains(self, address, count):
        cursor, end = address, address + count
        for start, stop in self.ranges:
            if stop <= cursor:
                continue
            if start > cursor:
                return False
            cursor = min(end, stop)
            if cursor == end:
                return True
        return False


@dataclass
class _Pending:
    payload: bytes
    count: int
    ready: threading.Event = field(default_factory=threading.Event)
    result: bytes | None = None
    error: ReadOnlyMemoryError | None = None


class _AdbRawTunnel:
    """Only localhost ADB smart-socket transport and the fixed helper service.

    Windows adb.exe exec-out is output-only; shell stdin translates binary.
    The same exec service is duplex when accessed through the local server.
    """

    def __init__(self, pid, deadline):
        if type(pid) is not int or not 1 <= pid <= 2147483647:
            raise ValueError("Raw tunnel also requires a positive numeric process ID")
        self.socket = None
        deadline_end = time.monotonic() + deadline
        def remaining():
            seconds = deadline_end - time.monotonic()
            if seconds <= 0:
                raise ReadOnlyMemoryError("adb_raw_setup_deadline")
            return seconds
        try:
            self.socket = socket.create_connection(("127.0.0.1", 5037), timeout=remaining())
            self.socket.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            for service in (f"host:transport:{SERIAL}", f"exec:{HELPER} {pid}"):
                command = service.encode("ascii")
                self.socket.settimeout(remaining())
                self.socket.sendall(f"{len(command):04x}".encode("ascii") + command)
                remaining()
                status = b""
                while len(status) < 4:
                    self.socket.settimeout(remaining())
                    part = self.socket.recv(4 - len(status))
                    remaining()
                    if not part:
                        raise ReadOnlyMemoryError("adb_service_rejected")
                    status += part
                if status != b"OKAY":
                    raise ReadOnlyMemoryError("adb_service_rejected")
            self.socket.settimeout(remaining())
            self.stdin = self.socket.makefile("wb", buffering=0)
            self.stdout = self.socket.makefile("rb", buffering=0)
            remaining()
            # The setup deadline is absolute; each subsequent full read is
            # independently bounded by its caller Event.wait deadline.
            self.socket.settimeout(deadline)
        except Exception as exc:
            if self.socket is not None:
                self.socket.close()
            if isinstance(exc, ReadOnlyMemoryError):
                raise
            if isinstance(exc, TimeoutError):
                raise ReadOnlyMemoryError("adb_raw_setup_deadline") from None
            raise ReadOnlyMemoryError("adb_raw_tunnel_failed") from None

    def terminate(self):
        try:
            self.socket.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass

    kill = terminate

    def wait(self, timeout=None):
        return 0

    def close(self):
        self.socket.close()


class AdbReadOnlyMemory:
    """Persistent SGR1 channel, directly callable by LiveBattleSnapshot.

    Only the fixed research serial/AVD/package/helper can be selected. Provided
    maps must be PID-bound ReadableMaps; otherwise maps are read through the
    fixed /proc/PID/maps command. Helper rechecks cmdline/starttime per request.
    """

    def __init__(self, adb_path, pid, *, readable_maps=None, serial=SERIAL,
                 deadline_seconds=25.0, budgets=None):
        if serial != SERIAL:
            raise ValueError("Only the fixed research emulator is supported")
        if type(pid) is not int or not 1 <= pid <= 2147483647:
            raise ValueError("A positive explicit process ID is required")
        if (type(deadline_seconds) not in (int, float) or not math.isfinite(deadline_seconds)
                or not 0 < deadline_seconds <= 25):
            raise ValueError("Per-request deadline must be positive and at most25 seconds")
        if budgets is None:
            budgets = ReadBudgets()
        if not isinstance(budgets, ReadBudgets):
            raise TypeError("budgets must be ReadBudgets")
        self._adb_path, self._pid = str(Path(adb_path).resolve()), pid
        self._deadline, self._budgets = float(deadline_seconds), budgets
        self._closed, self._requests, self._bytes = False, 0, 0
        self._lock, self._queue = threading.Lock(), queue.Queue()
        self._process = None
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        self._creationflags = flags
        avd = self._adb_output(["emu", "avd", "name"])
        if [line.strip() for line in avd.splitlines() if line.strip()] != [AVD.encode(), b"OK"]:
            raise ReadOnlyMemoryError("wrong_research_avd")
        actual = self._adb_output(["shell", "pidof", PACKAGE]).strip().split()
        if actual != [str(pid).encode("ascii")]:
            raise ReadOnlyMemoryError("process_id_changed_or_ambiguous")
        helper = self._adb_output(["shell", "sha256sum", HELPER]).split()
        if (len(helper) != 2 or helper[1] != HELPER.encode("ascii")
                or not re.fullmatch(rb"[0-9a-fA-F]{64}", helper[0])
                or helper[0].lower() != HELPER_SHA256.encode("ascii")):
            raise ReadOnlyMemoryError("remote_helper_fingerprint_mismatch")
        if readable_maps is None:
            text = self._adb_output(["shell", "cat", f"/proc/{pid}/maps"])
            readable_maps = ReadableMaps.from_proc_maps(pid, text)
        if not isinstance(readable_maps, ReadableMaps) or readable_maps.pid != pid:
            raise ReadOnlyMemoryError("maps_process_mismatch")
        self._maps = readable_maps
        self._process = _AdbRawTunnel(pid, self._deadline)
        self._handshake = _Pending(b"", 4)
        self._worker = threading.Thread(target=self._serve, daemon=True, name="sanguo-readonly-pipe")
        self._worker.start()
        if not self._handshake.ready.wait(self._deadline):
            self._abort()
            raise ReadOnlyMemoryError("helper_start_deadline")
        if self._handshake.error:
            self._abort()
            raise self._handshake.error

    def _adb_output(self, arguments):
        try:
            result = subprocess.run([self._adb_path, "-H", "127.0.0.1", "-P", "5037", "-s", SERIAL, *arguments],
                                    stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                    stderr=subprocess.DEVNULL, timeout=self._deadline,
                                    creationflags=self._creationflags, check=False)
        except subprocess.TimeoutExpired:
            raise ReadOnlyMemoryError("adb_metadata_deadline") from None
        except Exception:
            raise ReadOnlyMemoryError("adb_metadata_failed") from None
        if result.returncode:
            raise ReadOnlyMemoryError("adb_metadata_failed")
        return result.stdout

    def _exact(self, count):
        chunks, remaining = [], count
        while remaining:
            raw = self._process.stdout.read(remaining)
            if not raw:
                raise ReadOnlyMemoryError("helper_pipe_closed")
            chunks.append(raw)
            remaining -= len(raw)
        return b"".join(chunks)

    def _serve(self):
        try:
            if self._exact(4) != b"SGR1":
                raise ReadOnlyMemoryError("invalid_helper_magic")
        except Exception as exc:
            self._handshake.error = exc if isinstance(exc, ReadOnlyMemoryError) else ReadOnlyMemoryError("helper_pipe_error")
            self._handshake.ready.set()
            return
        self._handshake.result = b"SGR1"
        self._handshake.ready.set()
        while True:
            pending = self._queue.get()
            if pending is None:
                return
            try:
                # FileIO.write may be partial; do not assume a12-byte write.
                view = memoryview(pending.payload)
                while view:
                    sent = self._process.stdin.write(view)
                    if not sent:
                        raise ReadOnlyMemoryError("helper_pipe_closed")
                    view = view[sent:]
                self._process.stdin.flush()
                error, returned = struct.unpack("<iI", self._exact(8))
                if error < 0 or error > 4095 or returned > MAX_REQUEST:
                    raise ReadOnlyMemoryError("invalid_helper_frame")
                if error:
                    if returned:
                        raise ReadOnlyMemoryError("invalid_helper_frame")
                    raise ReadOnlyMemoryError("remote_read_failed", remote_errno=error)
                if returned != pending.count:
                    raise ReadOnlyMemoryError("short_helper_read")
                pending.result = self._exact(returned)
            except Exception as exc:
                pending.error = exc if isinstance(exc, ReadOnlyMemoryError) else ReadOnlyMemoryError("helper_pipe_error")
                pending.ready.set()
                return
            pending.ready.set()

    def read(self, address, count):
        if not self._lock.acquire(blocking=False):
            raise ReadOnlyMemoryError("concurrent_read_rejected")
        try:
            if self._closed:
                raise ReadOnlyMemoryError("channel_closed")
            if (type(address) is not int or type(count) is not int or address < 0
                    or not 1 <= count <= MAX_REQUEST or address + count > (1 << 63) - 1):
                raise ReadOnlyMemoryError("invalid_read_request")
            if not self._maps.contains(address, count):
                raise ReadOnlyMemoryError("outside_readable_maps")
            if (self._requests + 1 > self._budgets.max_requests
                    or self._bytes + count > self._budgets.max_bytes):
                self._abort()
                raise ReadOnlyMemoryError("read_budget_exceeded")
            self._requests += 1
            self._bytes += count
            pending = _Pending(struct.pack("<QI", address, count), count)
            self._queue.put(pending)
            if not pending.ready.wait(self._deadline):
                self._abort()
                raise ReadOnlyMemoryError("read_deadline")
            if pending.error:
                self._abort()
                raise pending.error
            return pending.result
        finally:
            self._lock.release()

    __call__ = read

    @property
    def statistics(self):
        return {"requests": self._requests, "requested_bytes": self._bytes,
                "closed": self._closed, "transport": "fixed_local_ADB_server_raw_exec_SGR1",
                "host_source_sha256": SOURCE_SHA256,
                "remote_helper_verified_before_session": True, "helper_sha256": HELPER_SHA256,
                "per_request_deadline_seconds": self._deadline}

    def _abort(self):
        if self._closed:
            return
        self._closed = True
        self._queue.put(None)
        process = self._process
        if process is None:
            return
        # Only the local ADB socket is closed, never the Android game PID.
        try:
            process.terminate()
        except Exception:
            pass
        def cleanup():
            try:
                process.wait(timeout=2)
            except Exception:
                try:
                    process.kill()
                except Exception:
                    pass
            for stream in (process.stdin, process.stdout):
                try:
                    stream.close()
                except Exception:
                    pass
            try:
                process.close()
            except Exception:
                pass
        threading.Thread(target=cleanup, daemon=True, name="sanguo-readonly-close").start()

    def close(self):
        self._abort()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
