"""Artificial ADB responses only; these are not game observations."""

import contextlib
import hashlib
import io
import json
from pathlib import Path
import struct
import subprocess
import tempfile
import unittest
from unittest.mock import Mock, patch
import zlib

from sanguo.capture import ADB, CaptureError, main, record, screenshot, validate_png


SERIAL = "test-device-do-not-store-123"
PACKAGE = "org.example.synthetic"


def chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)


def png():
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(b"\0\xff\0\0\xff")) + chunk(b"IEND", b""))


def metadata():
    return {
        "device_ref": "sha256:synthetic",
        "android_release": "12",
        "android_sdk": "31",
        "display_size": {"physical": {"width": 720, "height": 1280}},
        "package": PACKAGE,
        "package_version_name": "fixture-1",
        "package_version_code": 123,
        "foreground_package_verified": False,
    }


class CaptureTests(unittest.TestCase):
    def test_screenshot_keeps_binary_bytes_and_provenance_without_serial(self):
        binary = png()

        def respond(command, **kwargs):
            self.assertFalse(kwargs["shell"])
            self.assertNotIn("text", kwargs)
            self.assertEqual(command[:3], ["adb-fixture.exe", "-s", SERIAL])
            operation = command[3:]
            answers = {
                ("shell", "getprop", "ro.build.version.release"): b"12\r\n",
                ("shell", "getprop", "ro.build.version.sdk"): b"31\r\n",
                ("shell", "wm", "size"): b"Physical size: 720x1280\r\nOverride size: 1080x1920\r\n",
                ("shell", "dumpsys", "package", PACKAGE): b"versionCode=123 minSdk=23\r\nversionName=fixture-1\r\n",
                ("exec-out", "screencap", "-p"): binary,
            }
            return subprocess.CompletedProcess(command, 0, answers[tuple(operation)], b"")

        with tempfile.TemporaryDirectory() as directory, patch("sanguo.capture.subprocess.run", side_effect=respond):
            output = Path(directory) / "nested" / "panel.png"
            result = screenshot(ADB("adb-fixture.exe", SERIAL), PACKAGE, output, mode="synthetic")
            self.assertEqual(output.read_bytes(), binary)
            manifest_bytes = Path(result["manifest"]).read_bytes()
            self.assertFalse(manifest_bytes.startswith(b"\xef\xbb\xbf"))
            manifest = json.loads(manifest_bytes)
            self.assertEqual(manifest["sha256"], hashlib.sha256(binary).hexdigest())
            self.assertEqual(manifest["bytes"], len(binary))
            self.assertEqual(manifest["timezone"], "Asia/Taipei")
            self.assertTrue(manifest["captured_at"].endswith("+08:00"))
            self.assertEqual(manifest["device"]["package_version_code"], 123)
            self.assertEqual(manifest["device"]["display_size"]["override"]["width"], 1080)
            self.assertIsNone(manifest["scope"]["server"])
            self.assertIsNone(manifest["scope"]["channel"])
            self.assertEqual(manifest["scope"]["mode"], "synthetic")
            self.assertEqual(manifest["review"]["status"], "raw_unreviewed")
            self.assertFalse(manifest["review"]["game_mechanics_verified"])
            self.assertNotIn(SERIAL, manifest_bytes.decode("utf-8"))

    def test_corrupt_truncated_and_text_png_do_not_create_files(self):
        corrupted = bytearray(png())
        corrupted[-1] ^= 1
        for data in (b"permission denied", bytes(corrupted), png()[:-5], png() + b"trailing"):
            with self.subTest(length=len(data)), tempfile.TemporaryDirectory() as directory:
                adb = Mock()
                adb.metadata.return_value = metadata()
                adb.run.return_value = data
                output = Path(directory) / "bad.png"
                with self.assertRaises(CaptureError):
                    screenshot(adb, PACKAGE, output)
                self.assertFalse(output.exists())
                self.assertEqual(list(Path(directory).iterdir()), [])

    def test_no_overwrite_before_device_interaction(self):
        for existing in ("panel.png", "panel.png.manifest.json"):
            with self.subTest(existing=existing), tempfile.TemporaryDirectory() as directory:
                target = Path(directory) / existing
                target.write_bytes(b"frozen original")
                adb = Mock()
                with self.assertRaisesRegex(CaptureError, "拒絕覆寫"):
                    screenshot(adb, PACKAGE, Path(directory) / "panel.png")
                self.assertEqual(target.read_bytes(), b"frozen original")
                adb.assert_not_called()
                adb.metadata.assert_not_called()
                adb.run.assert_not_called()

    def test_manifest_failure_retains_successfully_captured_media(self):
        adb = Mock()
        adb.metadata.return_value = metadata()
        adb.run.return_value = png()
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "panel.png"
            with patch("sanguo.capture.save_manifest", side_effect=CaptureError("manifest unavailable")):
                with self.assertRaises(CaptureError):
                    screenshot(adb, PACKAGE, output)
            self.assertEqual(output.read_bytes(), png())

    def test_missing_package_fails_before_screen_capture(self):
        def respond(command, **kwargs):
            data = b"Unable to find package: org.example.synthetic" if command[-2:] == ["package", PACKAGE] else b""
            return subprocess.CompletedProcess(command, 0, data, b"")

        with tempfile.TemporaryDirectory() as directory, patch("sanguo.capture.subprocess.run", side_effect=respond) as run:
            with self.assertRaisesRegex(CaptureError, "未讀到指定套件版本"):
                screenshot(ADB("adb", SERIAL), PACKAGE, Path(directory) / "panel.png")
            self.assertFalse(any("screencap" in call.args[0] for call in run.call_args_list))
            self.assertEqual(list(Path(directory).iterdir()), [])

    def test_package_shell_syntax_rejected(self):
        with patch("sanguo.capture.subprocess.run") as run:
            with self.assertRaises(CaptureError):
                ADB("adb", SERIAL).metadata("org.example;rm -rf /")
            run.assert_not_called()

    def test_adb_failure_and_timeout_do_not_echo_raw_diagnostics(self):
        with patch("sanguo.capture.subprocess.run", return_value=subprocess.CompletedProcess([], 1, b"", SERIAL.encode())):
            with self.assertRaises(CaptureError) as failure:
                ADB("adb", SERIAL).run("get-state")
            self.assertNotIn(SERIAL, str(failure.exception))
        with patch("sanguo.capture.subprocess.run", side_effect=subprocess.TimeoutExpired([SERIAL], 1)) as run:
            with self.assertRaisesRegex(CaptureError, "逾時") as failure:
                ADB("adb", SERIAL).run("get-state")
            self.assertNotIn(SERIAL, str(failure.exception))
            self.assertEqual(run.call_count, 1)

    def test_device_list_redacts_serial_by_default(self):
        response = f"List of devices attached\n{SERIAL}\tdevice\nother-secret\toffline\n".encode()
        with patch("sanguo.capture.subprocess.run", return_value=subprocess.CompletedProcess([], 0, response, b"")):
            devices = ADB("adb").devices()
            self.assertEqual([row["state"] for row in devices], ["device", "offline"])
            self.assertNotIn(SERIAL, json.dumps(devices))
            self.assertNotIn("other-secret", json.dumps(devices))
            self.assertEqual(ADB("adb").devices(show_serial=True)[0]["serial"], SERIAL)

    def test_record_pulls_bytes_and_cleans_only_generated_device_file(self):
        fake_mp4 = struct.pack(">I", 24) + b"ftypisom" + b"\0" * 12
        adb = Mock()
        adb.metadata.return_value = metadata()
        calls = []

        def respond(*arguments, **kwargs):
            calls.append(arguments)
            if arguments[0] == "pull":
                Path(arguments[2]).write_bytes(fake_mp4)
            return b""

        adb.run.side_effect = respond
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "battle.mp4"
            result = record(adb, PACKAGE, output, seconds=2)
            self.assertEqual(output.read_bytes(), fake_mp4)
            remote = calls[0][-1]
            self.assertRegex(remote, r"^/sdcard/sgyr-capture-[a-f0-9]{32}\.mp4$")
            self.assertEqual(calls[0], ("shell", "screenrecord", "--time-limit", "2", remote))
            self.assertEqual(calls[-1], ("shell", "rm", "-f", remote))
            manifest = json.loads(Path(result["manifest"]).read_text(encoding="utf-8"))
            self.assertTrue(manifest["device_temporary_file_removed"])
            self.assertEqual(manifest["media_validation"]["method"], "mp4_ftyp_header_only")
            self.assertFalse(manifest["review"]["full_decode_verified"])

    def test_record_failure_keeps_device_partial_and_does_not_retry(self):
        adb = Mock()
        adb.metadata.return_value = metadata()
        adb.run.side_effect = CaptureError("synthetic failure")
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "battle.mp4"
            with self.assertRaisesRegex(CaptureError, "裝置暫存檔"):
                record(adb, PACKAGE, output, seconds=2)
            self.assertFalse(output.exists())
            self.assertEqual(adb.run.call_count, 1)
            self.assertIn("screenrecord", adb.run.call_args.args)

    def test_record_mkdir_failure_reaches_cli_with_device_recovery_location(self):
        fake_mp4 = struct.pack(">I", 24) + b"ftypisom" + b"\0" * 12
        adb = Mock()
        adb.metadata.return_value = metadata()
        calls = []

        def respond(*arguments, **kwargs):
            calls.append(arguments)
            if arguments[0] == "pull":
                Path(arguments[2]).write_bytes(fake_mp4)
            return b""

        adb.run.side_effect = respond
        original_mkdir = Path.mkdir
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory).resolve() / "unwritable" / "battle.mp4"

            def fail_output_directory(path, *arguments, **kwargs):
                if path == output.parent:
                    raise OSError("private diagnostic token=do-not-echo")
                return original_mkdir(path, *arguments, **kwargs)

            with patch("sanguo.capture.ADB", return_value=adb), patch.object(Path, "mkdir", fail_output_directory):
                with contextlib.redirect_stderr(io.StringIO()) as errors:
                    code = main(["--adb", "adb", "record", "--serial", SERIAL, "--package", PACKAGE,
                                 "--output", str(output), "--seconds", "1"])
            self.assertEqual(code, 2)
            message = json.loads(errors.getvalue())["message"]
            self.assertIn(calls[0][-1], message)
            self.assertIn("裝置原始錄影保留", message)
            self.assertNotIn("do-not-echo", message)
            self.assertNotIn(SERIAL, message)
            self.assertFalse(output.exists())
            self.assertEqual(len(calls), 2)
            self.assertFalse(any("rm" in arguments for arguments in calls))

    def test_record_write_failure_keeps_partial_local_file_and_remote_original(self):
        fake_mp4 = struct.pack(">I", 24) + b"ftypisom" + b"\0" * 12
        adb = Mock()
        adb.metadata.return_value = metadata()
        calls = []

        def respond(*arguments, **kwargs):
            calls.append(arguments)
            if arguments[0] == "pull":
                Path(arguments[2]).write_bytes(fake_mp4)
            return b""

        def partial_copy(source, target):
            target.write(source.read(7))
            raise OSError("private diagnostic token=do-not-echo")

        adb.run.side_effect = respond
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory).resolve() / "battle.mp4"
            with patch("sanguo.capture.shutil.copyfileobj", side_effect=partial_copy):
                with self.assertRaises(CaptureError) as failure:
                    record(adb, PACKAGE, output, seconds=1)
            self.assertEqual(output.read_bytes(), fake_mp4[:7])
            self.assertIn(calls[0][-1], str(failure.exception))
            self.assertIn("本機部分檔案保留", str(failure.exception))
            self.assertIn(str(output), str(failure.exception))
            self.assertNotIn("do-not-echo", str(failure.exception))
            self.assertFalse(output.with_name(output.name + ".manifest.json").exists())
            self.assertEqual(len(calls), 2)
            self.assertFalse(any("rm" in arguments for arguments in calls))

    def test_record_invalid_container_is_not_saved_or_deleted_on_device(self):
        adb = Mock()
        adb.metadata.return_value = metadata()

        def respond(*arguments, **kwargs):
            if arguments[0] == "pull":
                Path(arguments[2]).write_bytes(b"not a recording")
            return b""

        adb.run.side_effect = respond
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "bad.mp4"
            with self.assertRaisesRegex(CaptureError, "裝置暫存檔"):
                record(adb, PACKAGE, output, seconds=1)
            self.assertFalse(output.exists())
            self.assertEqual(adb.run.call_count, 2)
            self.assertFalse(any("rm" in call.args for call in adb.run.call_args_list))

    def test_record_rejects_duration_before_device_operations(self):
        adb = Mock()
        for seconds in (0, 181, -1):
            with self.subTest(seconds=seconds), self.assertRaises(CaptureError):
                record(adb, PACKAGE, "battle.mp4", seconds=seconds)
        adb.metadata.assert_not_called()
        adb.run.assert_not_called()

    def test_cli_probe_reports_missing_pair_without_traceback(self):
        with patch.object(ADB, "devices", return_value=[]), contextlib.redirect_stderr(io.StringIO()) as errors:
            code = main(["--adb", "adb", "probe", "--serial", SERIAL])
        self.assertEqual(code, 2)
        payload = json.loads(errors.getvalue())
        self.assertEqual(payload["status"], "error")
        self.assertNotIn(SERIAL, errors.getvalue())

    def test_png_dimensions_are_read_from_integrity_checked_header(self):
        self.assertEqual(validate_png(png()), {"width": 1, "height": 1})


if __name__ == "__main__":
    unittest.main()
