"""Local, silent scrcpy recording; saving a stream is not battle verification."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

from .capture import (
    ADB, CaptureError, make_manifest, output_paths, save_manifest, timestamp,
    validate_mp4,
)


MAX_SECONDS = 3600
FINISH_GRACE_SECONDS = 60
VERSION_PATTERN = re.compile(r"(?m)^scrcpy\s+([0-9][A-Za-z0-9.+_-]{0,63})(?:\s|$)")


def file_sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def executable_path(value, option):
    path = Path(value).expanduser().resolve()
    if not path.is_file():
        raise CaptureError(f"{option} 必須是已存在的執行檔絕對或相對路徑。")
    return path


def run_logged(command, *, environment, directory, stdout_path, stderr_path, result_path, timeout):
    """Keep diagnostics local: they may include serials, titles or local paths."""
    receipt = {
        "started_at": timestamp(), "finished_at": None, "timeout_seconds": timeout,
        "status": None, "returncode": None,
    }
    failure = cause = None
    with stdout_path.open("xb") as stdout, stderr_path.open("xb") as stderr:
        try:
            result = subprocess.run(
                command, stdout=stdout, stderr=stderr, env=environment,
                cwd=str(directory), timeout=timeout, check=False, shell=False,
                creationflags=(getattr(subprocess, "CREATE_NO_WINDOW", 0)
                               if os.name == "nt" else 0),
            )
        except subprocess.TimeoutExpired as exc:
            receipt["status"] = "timeout"
            failure = CaptureError("scrcpy 超過本輪等待上限，已終止此輪子程序。")
            cause = exc
        except OSError as exc:
            receipt["status"] = "launch_failed"
            failure = CaptureError("無法執行指定的 scrcpy。")
            cause = exc
        except KeyboardInterrupt as exc:
            receipt["status"] = "interrupted"
            failure = CaptureError("本輪 scrcpy 由操作者中斷。")
            cause = exc
        else:
            receipt["returncode"] = result.returncode
            receipt["status"] = "completed" if result.returncode == 0 else "failed"
            if result.returncode:
                failure = CaptureError(f"scrcpy 操作失敗（exit {result.returncode}）。")
    receipt["finished_at"] = timestamp()
    try:
        with result_path.open("x", encoding="utf-8", newline="\n") as stream:
            json.dump(receipt, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
    except OSError as exc:
        raise CaptureError("scrcpy 執行結果收據寫入失敗；請保留片段及日誌。") from exc
    if failure is not None:
        raise failure from cause


def sidecar_file(path, parent):
    return {
        "file": path.relative_to(parent).as_posix(),
        "bytes": path.stat().st_size,
        "sha256": file_sha256(path),
    }


def record(adb, scrcpy, package, output, seconds=600, **scope):
    """Record to a new staging directory, then copy exclusively to the target.

    A failed recording is never retried or discarded. The staging directory and
    diagnostics remain local, including when a final file cannot be promoted.
    """
    if type(seconds) is not int or not 1 <= seconds <= MAX_SECONDS:
        raise CaptureError(f"錄影秒數必須介於 1 到 {MAX_SECONDS}。")
    path, manifest_path = output_paths(output, ".mp4")
    if not adb.serial:
        raise CaptureError("此操作必須明確指定 --serial。")
    scrcpy_path = executable_path(scrcpy, "--scrcpy")
    adb_path = executable_path(adb.executable, "--adb")
    binary_hash = file_sha256(scrcpy_path)
    metadata = adb.metadata(package)
    environment = os.environ.copy()
    environment["ADB"] = str(adb_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    run_directory = Path(tempfile.mkdtemp(prefix=path.name + ".scrcpy-", dir=path.parent))
    staged = run_directory / "recording.partial.mp4"
    version_stdout = run_directory / "version.stdout.log"
    version_stderr = run_directory / "version.stderr.log"
    version_result = run_directory / "version.result.json"
    record_stdout = run_directory / "record.stdout.log"
    record_stderr = run_directory / "record.stderr.log"
    record_result = run_directory / "record.result.json"
    command_path = run_directory / "command.local.json"
    version_command = [str(scrcpy_path), "--version"]
    flags = [
        "--serial", adb.serial, "--no-control", "--no-window", "--no-playback",
        "--no-audio", "--record=" + str(staged), "--time-limit=" + str(seconds),
    ]
    command = [str(scrcpy_path), *flags]
    try:
        # Exact arguments stay in a local-only sidecar; the publicable manifest
        # uses the existing device hash instead of exposing the raw serial.
        with command_path.open("x", encoding="utf-8", newline="\n") as stream:
            json.dump({
                "created_at": timestamp(), "version_argv": version_command,
                "record_argv": command, "child_environment_overrides": {"ADB": str(adb_path)},
                "device_metadata": metadata, "operator_scope": scope,
                "requested_output": str(path), "staging_output": str(staged),
                "requested_seconds": seconds, "record_timeout_seconds": seconds + FINISH_GRACE_SECONDS,
                "privacy": "原始命令可能含裝置識別與本機路徑，僅保留本機；不要提交 Git。",
            }, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
        run_logged(version_command, environment=environment, directory=scrcpy_path.parent,
                   stdout_path=version_stdout, stderr_path=version_stderr,
                   result_path=version_result, timeout=20)
        version_text = "\n".join(
            log.read_bytes()[:65536].decode("utf-8", errors="replace")
            for log in (version_stdout, version_stderr)
        )
        version_match = VERSION_PATTERN.search(version_text)
        if not version_match:
            raise CaptureError("未能從 scrcpy --version 識別工具版本，未開始錄影。")
        started_at = timestamp()
        run_logged(command, environment=environment, directory=scrcpy_path.parent,
                   stdout_path=record_stdout, stderr_path=record_stderr,
                   result_path=record_result, timeout=seconds + FINISH_GRACE_SECONDS)
        validate_mp4(staged)
        # Recheck a manifest created during capture; xb below also closes the
        # media race. Neither path may be silently replaced.
        output_paths(path, ".mp4")
        with path.open("xb") as target, staged.open("rb") as source:
            shutil.copyfileobj(source, target)
        manifest = make_manifest(path, "recording", started_at, metadata, **scope)
        redacted_flags = flags.copy()
        redacted_flags[1] = "<device.device_ref>"
        manifest["capture_backend"] = {
            "name": "scrcpy", "version": version_match.group(1),
            "executable": {"name": scrcpy_path.name, "sha256": binary_hash},
            "arguments_redacted": redacted_flags,
            "requested_seconds": seconds,
            "record_timeout_seconds": seconds + FINISH_GRACE_SECONDS,
            "started_at_method": "host_clock_before_scrcpy_launch_not_first_frame",
            "source_method": "Android display video stream encoded on device, muxed by local scrcpy client",
            "control_enabled": False, "audio_enabled": False, "local_playback_enabled": False,
            "raw_command_sidecar": sidecar_file(command_path, path.parent),
            "local_diagnostics": [sidecar_file(log, path.parent) for log in
                                  (version_stdout, version_stderr, version_result,
                                   record_stdout, record_stderr, record_result)],
            "staging_file": staged.relative_to(path.parent).as_posix(),
            "staging_cleanup": "成功寫入 manifest 後嘗試刪除暫存副本；失敗時保留。",
        }
        manifest["media_validation"] = {
            "method": "mp4_ftyp_header_only", "requested_seconds": seconds,
            "actual_duration_seconds": None, "audio_tracks_verified": False,
        }
        manifest["notes"].extend([
            "scrcpy 無聲錄製整個裝置顯示串流，不限於 --package 指定的應用程式。",
            "套件 release 來自 ADB 套件 metadata；未讀取遊戲 UI 熱更新版本。",
            "工具 exit 0 與 MP4 標頭通過不證明實際時長、完整解碼或完整開戰至結局。",
            "原始命令與診斷 sidecar 可能含識別資訊，僅保留本機並另行審核。",
            "執行檔雜湊僅記錄本輪使用的 bytes，不單獨證明整個 portable 套件的官方來源。",
        ])
        save_manifest(manifest_path, manifest)
    except (CaptureError, OSError, KeyboardInterrupt) as exc:
        if isinstance(exc, CaptureError):
            reason = str(exc)
        elif isinstance(exc, KeyboardInterrupt):
            reason = "本輪錄影由操作者中斷。"
        else:
            reason = "本輪本機檔案操作失敗；既有檔案不會被覆寫。"
        raise CaptureError(
            f"{reason} 未自動重試；片段（若有）、命令與日誌保留於 {run_directory}"
        ) from exc
    try:
        staged.unlink()
    except OSError:
        pass  # Final media and manifest are saved; retaining this duplicate is safe.
    return {
        "media": str(path), "manifest": str(manifest_path), "sha256": manifest["sha256"],
        "local_sidecars": str(run_directory), "staging_copy_retained": staged.exists(),
    }


def seconds_argument(value):
    try:
        number = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("秒數必須為整數。") from exc
    if not 1 <= number <= MAX_SECONDS:
        raise argparse.ArgumentTypeError(f"秒數必須介於 1 到 {MAX_SECONDS}。")
    return number


def parser():
    result = argparse.ArgumentParser(description="以 scrcpy 無聲錄製本地長片段；停用控制、不建立正式遊戲證據。")
    result.add_argument("--scrcpy", required=True, help="已安裝 scrcpy 執行檔的明確路徑。")
    result.add_argument("--adb", required=True, help="已安裝 SDK adb 執行檔的明確路徑。")
    result.add_argument("--serial", required=True, help="現場確認的目標裝置；不要公開原始 serial。")
    result.add_argument("--package", required=True, help="用於查詢套件版本；不限制錄影畫面來源。")
    result.add_argument("--output", required=True, help="新的 .mp4 路徑；媒體與 manifest 均拒絕覆寫。")
    result.add_argument("--seconds", type=seconds_argument, default=600, help="1–3600 秒，預設 600。")
    result.add_argument("--channel", help="已確認的渠道；未知時不填。")
    result.add_argument("--server", help="伺服器名稱／代號；勿填帳號或角色識別。")
    result.add_argument("--mode", help="採集模式；未知時不填。")
    return result


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        result = record(
            ADB(args.adb, args.serial), args.scrcpy, args.package, args.output,
            seconds=args.seconds, channel=args.channel, server=args.server, mode=args.mode,
        )
    except (CaptureError, OSError) as exc:
        message = str(exc) if isinstance(exc, CaptureError) else "本地檔案操作失敗；請檢查權限與磁碟空間。"
        print(json.dumps({"status": "error", "message": message}, ensure_ascii=False), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
