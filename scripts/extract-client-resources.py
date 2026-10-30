#!/usr/bin/env python3
"""Freeze an allowlisted, byte-preserving XML snapshot from a supplied APK.

No network requests, APK execution, overwrite, or server-rule promotion occurs.
"""

import argparse
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET
import zipfile
import zlib


MEMBERS = (
    "assets/config/CardBaseInfo.xml",
    "assets/config/CardSkill.xml",
    "assets/config/Inscription.xml",
    "assets/config/Rune.xml",
    "assets/config/Strategy.xml",
    "assets/config/RogInfo.xml",
    "assets/fonts/help.xml",
    "assets/fonts/TextStrings.xml",
    "assets/fonts/TextStringsT.xml",
)
TAIPEI = timezone(timedelta(hours=8), "Asia/Taipei")
MAX_MEMBER_BYTES = 32 * 1024 * 1024


class ExtractionError(Exception):
    pass


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def sha256_argument(value):
    if not re.fullmatch(r"[0-9a-fA-F]{64}", value):
        raise argparse.ArgumentTypeError("SHA-256 必須是 64 位十六進位字串。")
    return value.lower()


def public_source_url(value):
    if value != value.strip() or any(ord(character) < 32 for character in value):
        raise ExtractionError("來源 URL 不可包含控制字元或前後空白。")
    try:
        parsed = urlsplit(value)
        hostname = parsed.hostname or ""
        port = parsed.port
    except ValueError as exc:
        raise ExtractionError("來源 URL 格式無效。") from exc
    if (parsed.scheme != "https" or not hostname or parsed.username is not None
            or parsed.password is not None or parsed.query or parsed.fragment):
        raise ExtractionError("來源 URL 必須是無登入資訊、query、fragment 的公開 HTTPS 網址；不得記錄 token。")
    if (value != "https://www.taptap.cn/app/15537"
            and hostname != "longsgame.com" and not hostname.endswith(".longsgame.com")):
        raise ExtractionError("此封存器只接受 longsgame.com 來源或已核實的精確 TapTap 遊戲頁。")
    if port not in (None, 443) or not parsed.path:
        raise ExtractionError("官方來源 URL 必須使用 HTTPS 標準連接埠並包含檔案路徑。")
    return value


def acquired_time(value=None):
    if value is None:
        return datetime.now(TAIPEI).isoformat(timespec="seconds")
    try:
        moment = datetime.fromisoformat(value)
    except ValueError as exc:
        raise ExtractionError("--acquired-at 必須是含 +08:00 的 ISO 8601 時間。") from exc
    if moment.utcoffset() != timedelta(hours=8):
        raise ExtractionError("--acquired-at 必須明確使用 Asia/Taipei 的 +08:00 偏移。")
    return value


def load_members(apk):
    payloads = {}
    records = []
    with zipfile.ZipFile(apk, "r") as archive:
        infos = archive.infolist()
        for member in MEMBERS:
            matches = [info for info in infos if info.filename == member]
            if len(matches) != 1:
                raise ExtractionError(f"APK 必須恰有一份允許的資源：{member}；目前 {len(matches)} 份。")
            info = matches[0]
            if info.is_dir() or info.file_size > MAX_MEMBER_BYTES or info.flag_bits & 1:
                raise ExtractionError(f"資源過大、加密或不是一般檔案：{member}")
            # ZipFile.read verifies the member's stored CRC during decompression.
            data = archive.read(info)
            crc = zlib.crc32(data) & 0xFFFFFFFF
            if crc != info.CRC or len(data) != info.file_size:
                raise ExtractionError(f"ZIP CRC 或資源大小不符：{member}")
            try:
                text = data.decode("utf-8-sig")
                if "<!DOCTYPE" in text.upper() or "<!ENTITY" in text.upper():
                    raise ExtractionError(f"不接受 XML DTD/entity 宣告：{member}")
                root = ET.fromstring(text)
            except (UnicodeError, ET.ParseError) as exc:
                raise ExtractionError(f"資源不是可解析的 UTF-8 XML：{member}") from exc
            payloads[member] = data
            records.append({
                "member": member,
                "bytes": len(data),
                "sha256": hashlib.sha256(data).hexdigest(),
                "zip_crc32": f"{info.CRC:08x}",
                "xml_root": root.tag,
                "xml_parse_verified": True,
            })
    return payloads, records


def matching_existing_file(path, size, digest):
    if not path.is_file() or path.stat().st_size != size or sha256_file(path) != digest:
        raise ExtractionError(f"既有凍結檔內容不同或不是檔案，拒絕覆寫：{path.name}")


def check_manifest(path, expected, requested_time):
    try:
        existing = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ExtractionError("既有 manifest 無法讀取，拒絕覆寫。") from exc
    if not isinstance(existing, dict):
        raise ExtractionError("既有 manifest 格式不符，拒絕覆寫。")
    original_time = existing.get("acquired_at")
    if not isinstance(original_time, str):
        raise ExtractionError("既有 manifest 缺少取得時間，拒絕覆寫。")
    acquired_time(original_time)
    identity = {key: value for key, value in existing.items() if key != "acquired_at"}
    if identity != expected:
        raise ExtractionError("既有 manifest 的來源、版本或資源內容不同，拒絕覆寫。")
    if requested_time is not None and original_time != requested_time:
        raise ExtractionError("指定取得時間與原 manifest 不同；原日期保持不變，拒絕覆寫。")
    return original_time


def extract(args):
    source_url = public_source_url(args.source_url)
    requested_time = acquired_time(args.acquired_at) if args.acquired_at else None
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z][A-Za-z0-9_]*)+", args.package):
        raise ExtractionError("--package 必須是 Android 套件名稱。")
    if not args.release.strip() or not re.fullmatch(r"\d+", args.version_code):
        raise ExtractionError("--release 不可空白，--version-code 必須是十進位整數字串。")
    apk = Path(args.apk).expanduser().resolve()
    output = Path(args.output).expanduser().resolve()
    container_sha = sha256_file(apk)
    if args.expected_sha256 and container_sha != args.expected_sha256:
        raise ExtractionError(f"APK SHA-256 不符合預期；實際值為 {container_sha}，未寫入輸出。")
    payloads, members = load_members(apk)
    if sha256_file(apk) != container_sha:
        raise ExtractionError("APK 在驗證期間異動；未寫入輸出。")
    expected = {
        "schema_version": "1.0",
        "kind": "packaged_client_resource_snapshot",
        "status": "packaged_not_live",
        "timezone": "Asia/Taipei",
        "acquired_at_semantics": "本機建立資源快照的時間；APK 原下載時間未由工具推定。",
        "container": {"format": "apk_zip", "sha256": container_sha,
                      "bytes": apk.stat().st_size, "source_url": source_url},
        "metadata": {"origin": "operator_declared", "package": args.package, "release": args.release,
                     "version_code": args.version_code, "min_sdk": args.min_sdk,
                     "target_sdk": args.target_sdk, "abi": args.abi,
                     "server": None, "server_rules_release": None},
        "members": members,
        "limitations": [
            "僅封存指定 APK 中的允許資源，不宣稱這是最新客戶端或現行伺服器規則。",
            "保留 ZIP member 的原始 bytes；未重新格式化、補值或自動修復 XML。",
            "來源 URL 與 APK 身分由操作者另行核實；本工具不連線下載或解析 AndroidManifest 身分。",
        ],
    }
    manifest_path = output / "manifest.json"
    if manifest_path.is_symlink():
        raise ExtractionError("manifest 不能是符號連結，拒絕寫入。")
    manifest_reused = manifest_path.exists()
    original_time = check_manifest(manifest_path, expected, requested_time) if manifest_reused else None
    targets = {}
    # Complete preflight before creating any directory, member, or manifest.
    for item in members:
        target = output / item["member"]
        if not target.resolve().is_relative_to(output) or target.is_symlink():
            raise ExtractionError("輸出資源不能經由符號連結離開快照根目錄。")
        if target.exists():
            matching_existing_file(target, item["bytes"], item["sha256"])
        targets[item["member"]] = target
    created = 0
    for item in members:
        target = targets[item["member"]]
        if target.exists():
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        try:
            with target.open("xb") as stream:
                stream.write(payloads[item["member"]])
            created += 1
        except FileExistsError:
            matching_existing_file(target, item["bytes"], item["sha256"])
    for item in members:
        matching_existing_file(targets[item["member"]], item["bytes"], item["sha256"])
    if not manifest_reused:
        snapshot = {**expected, "acquired_at": requested_time or acquired_time()}
        output.mkdir(parents=True, exist_ok=True)
        try:
            with manifest_path.open("x", encoding="utf-8", newline="\n") as stream:
                json.dump(snapshot, stream, ensure_ascii=False, indent=2)
                stream.write("\n")
            original_time = snapshot["acquired_at"]
        except FileExistsError:
            original_time = check_manifest(manifest_path, expected, requested_time)
            manifest_reused = True
    return {
        "status": "reused" if manifest_reused and not created else "restored" if manifest_reused else "created",
        "snapshot_status": "packaged_not_live",
        "created_members": created,
        "reused_members": len(members) - created,
        "manifest_reused": manifest_reused,
        "manifest": str(manifest_path),
        "manifest_sha256": sha256_file(manifest_path),
        "container_sha256": container_sha,
        "acquired_at": original_time,
        "timezone": "Asia/Taipei",
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description="從已取得的官方 APK 封存九份原始 XML；不覆寫既有證據。")
    parser.add_argument("--apk", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--source-url", required=True, help="操作者觀測的公開官方 HTTPS URL，不可包含 token。")
    parser.add_argument("--package", required=True)
    parser.add_argument("--release", required=True)
    parser.add_argument("--version-code", required=True)
    parser.add_argument("--expected-sha256", type=sha256_argument)
    parser.add_argument("--acquired-at", help="可選 ISO 8601 +08:00 快照時間；重用時不能改寫原日期。")
    parser.add_argument("--min-sdk")
    parser.add_argument("--target-sdk")
    parser.add_argument("--abi", action="append", default=[], help="操作者核實的 ABI，可重複指定。")
    args = parser.parse_args(argv)
    try:
        result = extract(args)
    except (ExtractionError, OSError, zipfile.BadZipFile, RuntimeError) as exc:
        print(json.dumps({"status": "error", "message": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
