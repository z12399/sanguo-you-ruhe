"""Mock subprocess/filesystem cases only; no Android or game observation."""

import argparse
import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import struct
import subprocess
import tempfile
import unittest
from unittest.mock import Mock, patch

from sanguo.capture import CaptureError
from sanguo.capture_scrcpy import main, record, seconds_argument


SERIAL = "synthetic-private-device-123"
PACKAGE = "org.example.synthetic"
MP4 = struct.pack(">I", 24) + b"ftypisom" + b"\0" * 12


def metadata():
    return {
        "device_ref": "sha256:synthetic", "android_release": "11", "android_sdk": "30",
        "display_size": {"physical": {"width": 720, "height": 1280}},
        "package": PACKAGE, "package_version_name": "0.43.3", "package_version_code": 1,
        "foreground_package_verified": False,
    }


class ScrcpyCaptureTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name).resolve()
        self.scrcpy = self.root / "portable with space" / "scrcpy.exe"
        self.scrcpy.parent.mkdir()
        self.scrcpy.write_bytes(b"synthetic scrcpy executable, never executed")
        self.adb_path = self.root / "SDK with space" / "adb.exe"
        self.adb_path.parent.mkdir()
        self.adb_path.write_bytes(b"synthetic adb, never executed")
        self.adb = Mock(executable=str(self.adb_path), serial=SERIAL)
        self.adb.metadata.return_value = metadata()
        self.output = self.root / "outputs" / "trial.mp4"

    def response(self, command, **kwargs):
        if command[-1] == "--version":
            kwargs["stdout"].write(b"scrcpy 5.0.1 <https://github.com/Genymobile/scrcpy>\n")
        else:
            target = Path(next(arg.split("=", 1)[1] for arg in command if arg.startswith("--record=")))
            target.write_bytes(MP4)
            kwargs["stdout"].write(b"raw serial: " + SERIAL.encode() + b"\n")
            kwargs["stderr"].write(b"synthetic raw diagnostics\n")
        return subprocess.CompletedProcess(command, 0)

    def call_record(self, **kwargs):
        return record(self.adb, self.scrcpy, PACKAGE, self.output, **kwargs)

    def sidecars(self):
        directories = list(self.output.parent.glob("trial.mp4.scrcpy-*"))
        self.assertEqual(len(directories), 1)
        return directories[0]

    def test_success_is_silent_no_control_with_explicit_adb_and_raw_provenance(self):
        original_env = os.environ.get("ADB")
        with patch("sanguo.capture_scrcpy.subprocess.run", side_effect=self.response) as run:
            result = self.call_record(seconds=600, channel="synthetic", server="fixture", mode="boss-trial")
        self.assertEqual(os.environ.get("ADB"), original_env)
        self.assertEqual(run.call_count, 2)
        version_command, version_options = run.call_args_list[0]
        self.assertEqual(version_command[0], [str(self.scrcpy), "--version"])
        command = run.call_args_list[1].args[0]
        options = run.call_args_list[1].kwargs
        self.assertEqual(command[:3], [str(self.scrcpy), "--serial", SERIAL])
        for flag in ("--no-control", "--no-window", "--no-playback", "--no-audio", "--time-limit=600"):
            self.assertIn(flag, command)
        self.assertFalse(options["shell"])
        self.assertFalse(options["check"])
        self.assertEqual(options["timeout"], 660)
        self.assertEqual(options["env"]["ADB"], str(self.adb_path))
        self.assertEqual(version_options["env"]["ADB"], str(self.adb_path))
        staging = Path(next(arg.split("=", 1)[1] for arg in command if arg.startswith("--record=")))
        self.assertTrue(staging.is_absolute())
        self.assertNotEqual(staging, self.output)
        self.assertFalse(staging.exists())
        self.assertEqual(self.output.read_bytes(), MP4)
        raw_manifest = Path(result["manifest"]).read_bytes()
        self.assertFalse(raw_manifest.startswith(b"\xef\xbb\xbf"))
        self.assertNotIn(SERIAL, raw_manifest.decode("utf-8"))
        manifest = json.loads(raw_manifest)
        self.assertEqual(manifest["sha256"], hashlib.sha256(MP4).hexdigest())
        self.assertEqual(manifest["scope"]["release"], "0.43.3")
        self.assertEqual(manifest["scope"]["mode"], "boss-trial")
        backend = manifest["capture_backend"]
        self.assertEqual(backend["version"], "5.0.1")
        self.assertEqual(backend["executable"]["sha256"], hashlib.sha256(self.scrcpy.read_bytes()).hexdigest())
        self.assertFalse(backend["control_enabled"])
        self.assertFalse(backend["audio_enabled"])
        self.assertIsNone(manifest["media_validation"]["actual_duration_seconds"])
        self.assertFalse(manifest["review"]["full_decode_verified"])
        self.assertFalse(manifest["review"]["visual_completeness_checked"])
        self.assertFalse(manifest["review"]["game_mechanics_verified"])
        self.assertFalse(manifest["device"]["foreground_package_verified"])
        command_path = self.output.parent / backend["raw_command_sidecar"]["file"]
        self.assertEqual(json.loads(command_path.read_text(encoding="utf-8"))["record_argv"], command)
        self.assertEqual(backend["raw_command_sidecar"]["sha256"], hashlib.sha256(command_path.read_bytes()).hexdigest())
        for log in backend["local_diagnostics"]:
            raw = (self.output.parent / log["file"]).read_bytes()
            self.assertEqual(log["sha256"], hashlib.sha256(raw).hexdigest())
        self.assertIn(SERIAL, (self.sidecars() / "record.stdout.log").read_text(encoding="utf-8"))

    def test_existing_media_or_manifest_is_rejected_before_metadata_or_process(self):
        for existing in (self.output, self.output.with_name(self.output.name + ".manifest.json")):
            with self.subTest(existing=existing):
                existing.parent.mkdir(parents=True, exist_ok=True)
                existing.write_bytes(b"frozen original")
                with patch("sanguo.capture_scrcpy.subprocess.run") as run:
                    with self.assertRaisesRegex(CaptureError, "拒絕覆寫"):
                        self.call_record()
                self.assertEqual(existing.read_bytes(), b"frozen original")
                self.adb.metadata.assert_not_called()
                run.assert_not_called()
                self.assertEqual(list(existing.parent.glob("*.scrcpy-*")), [])
                existing.unlink()

    def test_failure_preserves_partial_and_logs_without_echoing_raw_identifiers(self):
        def fail(command, **kwargs):
            result = self.response(command, **kwargs)
            if command[-1] != "--version":
                return subprocess.CompletedProcess(command, 7)
            return result

        with patch("sanguo.capture_scrcpy.subprocess.run", side_effect=fail) as run:
            with self.assertRaises(CaptureError) as caught:
                self.call_record()
        self.assertEqual(run.call_count, 2)
        self.assertIn("exit 7", str(caught.exception))
        self.assertNotIn(SERIAL, str(caught.exception))
        self.assertIn(str(self.sidecars()), str(caught.exception))
        self.assertEqual((self.sidecars() / "recording.partial.mp4").read_bytes(), MP4)
        self.assertIn(SERIAL.encode(), (self.sidecars() / "record.stdout.log").read_bytes())
        context = json.loads((self.sidecars() / "command.local.json").read_text(encoding="utf-8"))
        self.assertEqual(context["device_metadata"]["package_version_name"], "0.43.3")
        self.assertEqual(context["device_metadata"]["package"], PACKAGE)
        receipt = json.loads((self.sidecars() / "record.result.json").read_text(encoding="utf-8"))
        self.assertEqual(receipt["status"], "failed")
        self.assertEqual(receipt["returncode"], 7)
        self.assertTrue(receipt["finished_at"].endswith("+08:00"))
        self.assertFalse(self.output.exists())
        self.assertFalse(self.output.with_name(self.output.name + ".manifest.json").exists())

    def test_timeout_retains_partial_and_never_retries(self):
        def timeout(command, **kwargs):
            result = self.response(command, **kwargs)
            if command[-1] != "--version":
                raise subprocess.TimeoutExpired(command, kwargs["timeout"], output=b"private secret")
            return result

        with patch("sanguo.capture_scrcpy.subprocess.run", side_effect=timeout) as run:
            with self.assertRaises(CaptureError) as caught:
                self.call_record()
        self.assertEqual(run.call_count, 2)
        self.assertIn("等待上限", str(caught.exception))
        self.assertNotIn("private secret", str(caught.exception))
        self.assertEqual((self.sidecars() / "recording.partial.mp4").read_bytes(), MP4)
        receipt = json.loads((self.sidecars() / "record.result.json").read_text(encoding="utf-8"))
        self.assertEqual(receipt["status"], "timeout")
        self.assertIsNone(receipt["returncode"])
        self.assertTrue(receipt["finished_at"].endswith("+08:00"))
        self.assertFalse(self.output.exists())

    def test_operator_interrupt_retains_partial_and_machine_result(self):
        def interrupt(command, **kwargs):
            result = self.response(command, **kwargs)
            if command[-1] != "--version":
                raise KeyboardInterrupt()
            return result

        with patch("sanguo.capture_scrcpy.subprocess.run", side_effect=interrupt):
            with self.assertRaisesRegex(CaptureError, "中斷"):
                self.call_record()
        self.assertEqual((self.sidecars() / "recording.partial.mp4").read_bytes(), MP4)
        receipt = json.loads((self.sidecars() / "record.result.json").read_text(encoding="utf-8"))
        self.assertEqual(receipt["status"], "interrupted")
        self.assertIsNone(receipt["returncode"])
        self.assertFalse(self.output.exists())

    def test_invalid_mp4_is_retained_without_formal_media_or_manifest(self):
        def invalid(command, **kwargs):
            result = self.response(command, **kwargs)
            if command[-1] != "--version":
                target = next(arg.split("=", 1)[1] for arg in command if arg.startswith("--record="))
                Path(target).write_bytes(b"truncated stream")
            return result

        with patch("sanguo.capture_scrcpy.subprocess.run", side_effect=invalid):
            with self.assertRaisesRegex(CaptureError, "ftyp"):
                self.call_record()
        self.assertEqual((self.sidecars() / "recording.partial.mp4").read_bytes(), b"truncated stream")
        self.assertFalse(self.output.exists())

    def test_version_failure_retains_diagnostics_and_does_not_start_recording(self):
        def bad_version(command, **kwargs):
            kwargs["stderr"].write(b"private version diagnostics " + SERIAL.encode())
            return subprocess.CompletedProcess(command, 1)

        with patch("sanguo.capture_scrcpy.subprocess.run", side_effect=bad_version) as run:
            with self.assertRaises(CaptureError) as caught:
                self.call_record()
        self.assertEqual(run.call_count, 1)
        self.assertNotIn(SERIAL, str(caught.exception))
        self.assertIn(SERIAL.encode(), (self.sidecars() / "version.stderr.log").read_bytes())
        self.assertFalse((self.sidecars() / "recording.partial.mp4").exists())

    def test_during_recording_new_media_or_manifest_is_preserved_and_partial_kept(self):
        for name in ("trial.mp4", "trial.mp4.manifest.json"):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as directory:
                self.output = Path(directory).resolve() / "trial.mp4"
                frozen = self.output.parent / name

                def race(command, **kwargs):
                    result = self.response(command, **kwargs)
                    if command[-1] != "--version":
                        frozen.write_bytes(b"concurrent frozen original")
                    return result

                with patch("sanguo.capture_scrcpy.subprocess.run", side_effect=race):
                    with self.assertRaisesRegex(CaptureError, "拒絕覆寫"):
                        self.call_record()
                self.assertEqual(frozen.read_bytes(), b"concurrent frozen original")
                self.assertEqual((self.sidecars() / "recording.partial.mp4").read_bytes(), MP4)

    def test_manifest_failure_keeps_both_original_staging_and_promoted_media(self):
        with patch("sanguo.capture_scrcpy.subprocess.run", side_effect=self.response), \
                patch("sanguo.capture_scrcpy.save_manifest", side_effect=CaptureError("manifest unavailable")):
            with self.assertRaises(CaptureError):
                self.call_record()
        self.assertEqual(self.output.read_bytes(), MP4)
        self.assertEqual((self.sidecars() / "recording.partial.mp4").read_bytes(), MP4)

    def test_invalid_duration_or_missing_serial_stops_before_device_interaction(self):
        for value in (0, 3601, True, 1.5):
            with self.subTest(seconds=value), self.assertRaises(CaptureError):
                self.call_record(seconds=value)
        self.adb.serial = None
        with self.assertRaisesRegex(CaptureError, "--serial"):
            self.call_record()
        self.adb.metadata.assert_not_called()
        self.assertFalse(self.output.parent.exists())
        self.assertEqual(seconds_argument("1"), 1)
        self.assertEqual(seconds_argument("3600"), 3600)
        for value in ("0", "3601", "abc"):
            with self.subTest(value=value), self.assertRaises(argparse.ArgumentTypeError):
                seconds_argument(value)

    def test_missing_binary_stops_before_metadata_or_child_process(self):
        self.scrcpy.unlink()
        with patch("sanguo.capture_scrcpy.subprocess.run") as run:
            with self.assertRaisesRegex(CaptureError, "--scrcpy"):
                self.call_record()
        self.adb.metadata.assert_not_called()
        run.assert_not_called()

    def test_cli_failure_prints_only_safe_error_and_sidecar_location(self):
        def fail(command, **kwargs):
            result = self.response(command, **kwargs)
            return result if command[-1] == "--version" else subprocess.CompletedProcess(command, 9)

        with patch("sanguo.capture_scrcpy.ADB", return_value=self.adb), \
                patch("sanguo.capture_scrcpy.subprocess.run", side_effect=fail), \
                contextlib.redirect_stderr(io.StringIO()) as stderr, \
                contextlib.redirect_stdout(io.StringIO()) as stdout:
            status = main([
                "--scrcpy", str(self.scrcpy), "--adb", str(self.adb_path), "--serial", SERIAL,
                "--package", PACKAGE, "--output", str(self.output), "--seconds", "600",
            ])
        self.assertEqual(status, 2)
        self.assertEqual(stdout.getvalue(), "")
        payload = json.loads(stderr.getvalue())
        self.assertEqual(payload["status"], "error")
        self.assertIn("exit 9", payload["message"])
        self.assertNotIn(SERIAL, stderr.getvalue())
        self.assertNotIn("synthetic raw diagnostics", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
