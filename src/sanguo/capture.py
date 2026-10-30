"""Local ADB evidence capture. Raw media never becomes a verified game claim."""

import argparse
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import uuid
import zlib


TAIPEI = timezone(timedelta(hours=8), "Asia/Taipei")
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
PACKAGE_PATTERN = re.compile(r"[A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z][A-Za-z0-9_]*)+\Z")


class CaptureError(Exception):
    """An explicit, non-secret-bearing capture failure."""


def timestamp():
    return datetime.now(TAIPEI).isoformat(timespec="seconds")


def device_ref(serial):
    return "sha256:" + hashlib.sha256(serial.encode("utf-8")).hexdigest()[:16]


class ADB:
    def __init__(self, executable, serial=None):
        self.executable = str(executable)
        self.serial = serial

    def run(self, *arguments, timeout=20, selected=True):
        command = [self.executable]
        if selected:
            if not self.serial:
                raise CaptureError("此操作必須明確指定 --serial。")
            command += ["-s", self.serial]
        command.extend(arguments)
        try:
            result = subprocess.run(
                command, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                timeout=timeout, check=False, shell=False,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0,
            )
        except subprocess.TimeoutExpired as exc:
            raise CaptureError("ADB 操作逾時；未自動重試。") from exc
        except OSError as exc:
            raise CaptureError("無法執行指定的 ADB；請檢查 --adb 路徑。") from exc
        if result.returncode:
            # ADB diagnostics can contain serials and local paths; do not echo them.
            raise CaptureError(f"ADB 操作失敗（exit {result.returncode}）；未自動重試。")
        return result.stdout

    def text(self, *arguments, **kwargs):
        return self.run(*arguments, **kwargs).decode("utf-8", errors="replace").strip()

    def devices(self, show_serial=False):
        devices = []
        for line in self.text("devices", selected=False).splitlines():
            fields = line.split()
            if len(fields) >= 2 and fields[1] in {"device", "offline", "unauthorized", "recovery", "sideload"}:
                entry = {"device_ref": device_ref(fields[0]), "state": fields[1]}
                if show_serial:
                    entry["serial"] = fields[0]
                devices.append(entry)
        return devices

    def metadata(self, package):
        if not PACKAGE_PATTERN.fullmatch(package):
            raise CaptureError("--package 必須是 Android 套件名稱。")
        android_release = self.text("shell", "getprop", "ro.build.version.release")
        android_sdk = self.text("shell", "getprop", "ro.build.version.sdk")
        display = self.text("shell", "wm", "size")
        sizes = {}
        for label, width, height in re.findall(r"(Physical|Override) size:\s*(\d+)x(\d+)", display):
            sizes[label.lower()] = {"width": int(width), "height": int(height)}
        package_dump = self.text("shell", "dumpsys", "package", package)
        version_name = re.search(r"\bversionName=([^\r\n]+)", package_dump)
        version_code = re.search(r"\bversionCode=(\d+)", package_dump)
        if not version_name and not version_code:
            raise CaptureError("未讀到指定套件版本；請確認已安裝正確渠道的遊戲。")
        return {
            "device_ref": device_ref(self.serial),
            "android_release": android_release or None,
            "android_sdk": android_sdk or None,
            "display_size": sizes or None,
            "package": package,
            "package_version_name": version_name.group(1).strip() if version_name else None,
            "package_version_code": int(version_code.group(1)) if version_code else None,
            "foreground_package_verified": False,
        }


def validate_png(data):
    """Validate PNG framing, every chunk CRC, IHDR dimensions and stream ending.

    This is container validation, not a visual or full pixel-decode review.
    """
    if not data.startswith(PNG_SIGNATURE):
        raise CaptureError("截圖不是 PNG；未寫入媒體檔。")
    offset = len(PNG_SIGNATURE)
    dimensions = None
    saw_image_data = False
    while offset < len(data):
        if offset + 12 > len(data):
            raise CaptureError("PNG chunk 已截斷；未寫入媒體檔。")
        length = struct.unpack_from(">I", data, offset)[0]
        end = offset + 12 + length
        if end > len(data):
            raise CaptureError("PNG chunk 已截斷；未寫入媒體檔。")
        kind = data[offset + 4:offset + 8]
        payload = data[offset + 8:end - 4]
        expected_crc = struct.unpack_from(">I", data, end - 4)[0]
        if zlib.crc32(kind + payload) & 0xFFFFFFFF != expected_crc:
            raise CaptureError("PNG CRC 不符；未寫入媒體檔。")
        if dimensions is None:
            if kind != b"IHDR" or length != 13:
                raise CaptureError("PNG 缺少合法 IHDR；未寫入媒體檔。")
            width, height = struct.unpack_from(">II", payload)
            if not width or not height:
                raise CaptureError("PNG 尺寸無效；未寫入媒體檔。")
            dimensions = {"width": width, "height": height}
        elif kind == b"IHDR":
            raise CaptureError("PNG 包含重複 IHDR；未寫入媒體檔。")
        if kind == b"IDAT" and payload:
            saw_image_data = True
        if kind == b"IEND":
            if length or end != len(data) or not saw_image_data:
                raise CaptureError("PNG 結尾或影像資料無效；未寫入媒體檔。")
            return dimensions
        offset = end
    raise CaptureError("PNG 缺少 IEND；未寫入媒體檔。")


def validate_mp4(path):
    """Only check the ISO BMFF header; playback/decode must be reviewed separately."""
    with path.open("rb") as stream:
        header = stream.read(32)
    if len(header) < 24 or header[4:8] != b"ftyp":
        raise CaptureError("錄影片段缺少 MP4 ftyp 標頭；未寫入正式輸出。")


def output_paths(output, suffix):
    path = Path(output).expanduser().resolve()
    if path.suffix.lower() != suffix:
        raise CaptureError(f"--output 檔名必須以 {suffix} 結尾。")
    manifest = path.with_name(path.name + ".manifest.json")
    if path.exists() or manifest.exists():
        raise CaptureError("媒體或 manifest 已存在；拒絕覆寫，請使用新檔名。")
    return path, manifest


def make_manifest(path, kind, started_at, metadata, channel=None, server=None, mode=None):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return {
        "schema_version": "1.0",
        "kind": "local_capture",
        "capture_id": "capture:" + uuid.uuid4().hex,
        "media_type": kind,
        "media_file": path.name,
        "bytes": path.stat().st_size,
        "sha256": digest.hexdigest(),
        "started_at": started_at,
        "captured_at": timestamp(),
        "timezone": "Asia/Taipei",
        "device": metadata,
        "scope": {
            "platform": "android",
            "channel": channel,
            "release": metadata["package_version_name"],
            "server": server,
            "mode": mode,
            "server_rules_release": None,
        },
        "review": {
            "status": "raw_unreviewed",
            "account_identifiers_checked": False,
            "visual_completeness_checked": False,
            "full_decode_verified": False,
            "game_mechanics_verified": False,
        },
        "notes": [
            "原始採集不自動加入 sources、claims 或 observations。",
            "套件版本不代表伺服器熱更新配置；渠道、伺服器與模式由操作者填寫。",
            "未驗證畫面前景屬於指定套件；採集前請人工確認，並檢查帳號識別資訊。",
        ],
    }


def save_manifest(path, manifest):
    try:
        with path.open("x", encoding="utf-8", newline="\n") as stream:
            json.dump(manifest, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
    except OSError as exc:
        raise CaptureError("原始媒體已保留，但 manifest 寫入失敗；請保留媒體並檢查輸出目錄。") from exc


def screenshot(adb, package, output, **scope):
    path, manifest_path = output_paths(output, ".png")
    metadata = adb.metadata(package)
    started_at = timestamp()
    data = adb.run("exec-out", "screencap", "-p", timeout=30)
    dimensions = validate_png(data)
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with path.open("xb") as stream:
            stream.write(data)
    except FileExistsError as exc:
        raise CaptureError("媒體已存在；拒絕覆寫。") from exc
    manifest = make_manifest(path, "screenshot", started_at, metadata, **scope)
    manifest["media_validation"] = {"method": "png_structure_and_chunk_crc", "dimensions": dimensions}
    save_manifest(manifest_path, manifest)
    return {"media": str(path), "manifest": str(manifest_path), "sha256": manifest["sha256"]}


def record(adb, package, output, seconds=15, **scope):
    if not isinstance(seconds, int) or not 1 <= seconds <= 180:
        raise CaptureError("錄影秒數必須介於 1 到 180。")
    path, manifest_path = output_paths(output, ".mp4")
    metadata = adb.metadata(package)
    started_at = timestamp()
    remote = "/sdcard/sgyr-capture-" + uuid.uuid4().hex + ".mp4"
    # The path is generated here, not supplied through an Android shell expression.
    with tempfile.TemporaryDirectory(prefix="sgyr-capture-") as temporary:
        downloaded = Path(temporary) / "record.mp4"
        try:
            adb.run("shell", "screenrecord", "--time-limit", str(seconds), remote, timeout=seconds + 30)
            adb.run("pull", remote, str(downloaded), timeout=90)
            validate_mp4(downloaded)
        except (CaptureError, OSError) as exc:
            raise CaptureError(f"錄影或擷取失敗；未自動重試，裝置暫存檔若存在則保留於 {remote}") from exc
        local_created = False
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as target:
                local_created = True
                with downloaded.open("rb") as source:
                    shutil.copyfileobj(source, target)
        except FileExistsError as exc:
            raise CaptureError(f"媒體已存在；拒絕覆寫。裝置暫存檔保留於 {remote}") from exc
        except OSError as exc:
            retained = f"本機部分檔案保留於 {path}，未自動清除。" if local_created else "未完成本機媒體保存。"
            raise CaptureError(f"錄影已取回，但本機保存失敗；裝置原始錄影保留於 {remote}。{retained}") from exc
    # Clean only this successful capture's generated device file.
    removed = True
    try:
        adb.run("shell", "rm", "-f", remote)
    except CaptureError:
        removed = False
    manifest = make_manifest(path, "recording", started_at, metadata, **scope)
    manifest["media_validation"] = {"method": "mp4_ftyp_header_only", "requested_seconds": seconds}
    manifest["device_temporary_file_removed"] = removed
    if not removed:
        manifest["device_temporary_file"] = remote
    save_manifest(manifest_path, manifest)
    return {"media": str(path), "manifest": str(manifest_path), "sha256": manifest["sha256"]}


def seconds_argument(value):
    try:
        number = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("秒數必須為整數。") from exc
    if not 1 <= number <= 180:
        raise argparse.ArgumentTypeError("秒數必須介於 1 到 180。")
    return number


def parser():
    result = argparse.ArgumentParser(description="以明確指定的 ADB 擷取本地原始證據；不操控遊戲、不建立正式 claims。")
    result.add_argument("--adb", required=True, help="ADB 執行檔路徑；可含空白。")
    commands = result.add_subparsers(dest="command", required=True)
    probe = commands.add_parser("probe", help="列出裝置，並可查詢指定套件的版本與畫面尺寸。")
    probe.add_argument("--serial")
    probe.add_argument("--package")
    probe.add_argument("--show-serial", action="store_true", help="只在本機輸出明文 serial；勿將此輸出提交 Git。")
    for name, suffix in (("screenshot", ".png"), ("record", ".mp4")):
        command = commands.add_parser(name)
        command.add_argument("--serial", required=True)
        command.add_argument("--package", required=True)
        command.add_argument("--output", required=True, help=f"新的 {suffix} 路徑，拒絕覆寫。")
        command.add_argument("--channel", help="已確認的遊戲渠道；未指定則保留 null。")
        command.add_argument("--server", help="伺服器名稱／代號，勿填帳號識別資訊。")
        command.add_argument("--mode", help="目前模式；未指定則保留 null。")
        if name == "record":
            command.add_argument("--seconds", type=seconds_argument, default=15, help="1–180 秒，預設 15。")
    return result


def main(argv=None):
    command_parser = parser()
    args = command_parser.parse_args(argv)
    try:
        adb = ADB(args.adb, getattr(args, "serial", None))
        if args.command == "probe":
            result = {"devices": adb.devices(args.show_serial), "checked_at": timestamp(), "timezone": "Asia/Taipei"}
            if bool(args.serial) != bool(args.package):
                raise CaptureError("查詢版本時必須一起指定 --serial 與 --package。")
            if args.serial:
                result["selected"] = adb.metadata(args.package)
        else:
            scope = {name: getattr(args, name) for name in ("channel", "server", "mode")}
            if args.command == "screenshot":
                result = screenshot(adb, args.package, args.output, **scope)
            else:
                result = record(adb, args.package, args.output, seconds=args.seconds, **scope)
    except (CaptureError, OSError) as exc:
        message = str(exc) if isinstance(exc, CaptureError) else "本地檔案操作失敗；請檢查權限與磁碟空間。"
        print(json.dumps({"status": "error", "message": message}, ensure_ascii=False), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
