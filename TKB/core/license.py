# -*- coding: utf-8 -*-
"""Mã máy và kích hoạt bản quyền online (hoangthiencm.id.vn) + offline dự phòng (Ed25519)."""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
import ssl
import subprocess
import sys
import urllib.error
import urllib.request
import winreg
from datetime import datetime, timezone
from pathlib import Path

try:
    import certifi  # type: ignore
except ImportError:
    certifi = None

CREATE_NO_WINDOW = 0x08000000
_SECRET = b"TLHT-HoangThien-SuPham-4.0"
_LAST_MESSAGE = ""
_LAST_STATE = ""

LICENSE_ONLINE_URL = "https://hoangthiencm.id.vn/api/license.php"
APP_ID = "xeptk_ht"
APP_NAME = "XepTK_HT"
_USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) TroLyHoangThien/2.0 (XepTK_HT/1.0)"

# Khóa công khai Ed25519 (chỉ dùng để xác minh mã offline — Private Key chỉ nằm trên web/admin)
OFFLINE_CODE_PREFIX = "TLHT1"
_OFFLINE_PUBLIC_KEY_HEX = "187d6716dfe707a23352acf84c098f08b0ecce191c618f6997af9e4d774e01b2"
_BASE62_ALPHABET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
_BASE62_INDEX = {ch: idx for idx, ch in enumerate(_BASE62_ALPHABET)}


def license_message() -> str:
    return _LAST_MESSAGE


def license_state() -> str:
    return _LAST_STATE


def _note(text: str, state: str = "") -> None:
    global _LAST_MESSAGE, _LAST_STATE
    _LAST_MESSAGE = text
    if state:
        _LAST_STATE = state


def license_home() -> Path:
    override = os.environ.get("TLHT_LICENSE_HOME", "").strip()
    if override:
        return Path(override)
    local = os.environ.get("LOCALAPPDATA", "").strip() or str(Path.home())
    return Path(local) / "TroLyHoangThien"


def license_path() -> Path:
    return license_home() / "license.dat"


def license_log_path() -> Path:
    return license_home() / "license_debug.log"


def _log_debug(entry: str) -> None:
    try:
        folder = license_home()
        folder.mkdir(parents=True, exist_ok=True)
        log_file = license_log_path()
        ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
        line = f"[{ts}] {entry}\n"
        if log_file.is_file() and log_file.stat().st_size > 128 * 1024:
            old = log_file.read_text(encoding="utf-8", errors="replace").splitlines()[-80:]
            log_file.write_text("\n".join(old) + "\n" + line, encoding="utf-8")
        else:
            with log_file.open("a", encoding="utf-8") as fh:
                fh.write(line)
    except OSError:
        pass


# ----------------------------------------------------------------------
# MÃ MÁY (HARDWARE FINGERPRINT — ĐỒNG BỘ HỆ SINH THÁI HOÀNG TẤN THIÊN)
# ----------------------------------------------------------------------
def _machine_guid() -> str:
    access_modes = (
        winreg.KEY_READ | getattr(winreg, "KEY_WOW64_64KEY", 0),
        winreg.KEY_READ,
    )
    for access in access_modes:
        try:
            with winreg.OpenKey(
                winreg.HKEY_LOCAL_MACHINE,
                r"SOFTWARE\Microsoft\Cryptography",
                0,
                access,
            ) as key:
                value, _kind = winreg.QueryValueEx(key, "MachineGuid")
                text = str(value).strip()
                if text:
                    return text
        except OSError:
            continue
    return ""


def _wmic_uuid() -> str:
    flags = CREATE_NO_WINDOW if sys.platform == "win32" else 0
    try:
        completed = subprocess.run(
            ["wmic", "csproduct", "get", "uuid"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=8,
            creationflags=flags,
            check=False,
        )
        lines = [
            line.strip()
            for line in (completed.stdout or "").splitlines()
            if line.strip() and line.strip().lower() != "uuid"
        ]
        if lines:
            return lines[0]
    except (OSError, subprocess.TimeoutExpired):
        pass

    # Fallback cho Windows 11 24H2+ (đã gỡ wmic.exe)
    try:
        completed = subprocess.run(
            [
                "powershell.exe",
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                "(Get-CimInstance -ClassName Win32_ComputerSystemProduct).UUID",
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=8,
            creationflags=flags,
            check=False,
        )
        for line in (completed.stdout or "").splitlines():
            text = line.strip()
            if text:
                return text
    except (OSError, subprocess.TimeoutExpired):
        pass
    return ""


def _raw_machine_token() -> str:
    guid = _machine_guid()
    if guid:
        return "guid:" + guid
    uuid = _wmic_uuid()
    if uuid and uuid.upper() not in {
        "FFFFFFFF-FFFF-FFFF-FFFF-FFFFFFFFFFFF",
        "00000000-0000-0000-0000-000000000000",
    }:
        return "uuid:" + uuid
    name = os.environ.get("COMPUTERNAME", "").strip() or "unknown"
    return "name:" + name


def get_machine_id() -> str:
    """Băm mã phần cứng thành TLHT-XXXX-XXXX-XXXX, cố định trên cùng một máy."""
    cached = getattr(get_machine_id, "_cached", "")
    if cached:
        return cached
    digest = hashlib.sha256(_raw_machine_token().encode("utf-8")).hexdigest().upper()
    body = digest[:12]
    machine_id = "TLHT-" + "-".join(body[i : i + 4] for i in range(0, 12, 4))
    setattr(get_machine_id, "_cached", machine_id)
    return machine_id


# ----------------------------------------------------------------------
# KÍCH HOẠT ONLINE ĐA TẦNG (CHỐNG LỖI SSL / PROXY / FIREWALL)
# ----------------------------------------------------------------------
def _license_url() -> str:
    env = os.environ.get("TLHT_LICENSE_URL", "").strip()
    return env or LICENSE_ONLINE_URL


def _relaxed_ssl_context(use_certifi: bool) -> ssl.SSLContext | None:
    if use_certifi:
        if certifi is None:
            return None
        cafile = certifi.where()
        if not cafile or not Path(cafile).is_file():
            return None
        ctx = ssl.create_default_context(cafile=cafile)
    else:
        ctx = ssl.create_default_context()
    strict_flag = getattr(ssl, "VERIFY_X509_STRICT", 0)
    if strict_flag:
        ctx.verify_flags &= ~strict_flag
    return ctx


def _urllib_post(
    url: str,
    body: bytes,
    ctx: ssl.SSLContext | None,
    bypass_proxy: bool = False,
    timeout: int = 12,
) -> tuple[bool, int, str, str]:
    request = urllib.request.Request(
        url,
        data=body,
        headers={
            "Content-Type": "application/json; charset=utf-8",
            "Accept": "application/json",
            "User-Agent": _USER_AGENT,
        },
        method="POST",
    )
    handlers: list[urllib.request.BaseHandler] = []
    if bypass_proxy:
        handlers.append(urllib.request.ProxyHandler({}))
    if ctx is not None:
        handlers.append(urllib.request.HTTPSHandler(context=ctx))
    opener = urllib.request.build_opener(*handlers)
    try:
        with opener.open(request, timeout=timeout) as response:
            status = int(getattr(response, "status", 200) or 200)
            raw = response.read().decode("utf-8", errors="replace")
            return True, status, raw, ""
    except urllib.error.HTTPError as exc:
        try:
            raw = exc.read().decode("utf-8", errors="replace")
        except Exception:
            raw = ""
        if raw.lstrip().startswith("{"):
            return True, int(exc.code), raw, f"HTTP {exc.code}"
        return False, int(exc.code), raw, f"HTTP {exc.code}: {exc.reason}"
    except (OSError, urllib.error.URLError, TimeoutError, ssl.SSLError) as exc:
        return False, 0, "", str(exc)


def _powershell_post(url: str, body: bytes, timeout: int = 18) -> tuple[bool, int, str, str]:
    if sys.platform != "win32":
        return False, 0, "", "PowerShell fallback chỉ hỗ trợ Windows."
    flags = CREATE_NO_WINDOW
    ps_script = (
        "[Net.ServicePointManager]::SecurityProtocol = "
        "[Net.SecurityProtocolType]::Tls12 -bor [Net.SecurityProtocolType]::Tls13; "
        "$url = $env:TLHT_PS_URL; "
        "$body = $env:TLHT_PS_BODY; "
        "$hdr = @{ 'Accept' = 'application/json'; 'User-Agent' = $env:TLHT_PS_UA }; "
        "try { "
        "  $resp = Invoke-WebRequest -Uri $url -Method Post -ContentType 'application/json; charset=utf-8' "
        "    -Headers $hdr -Body ([System.Text.Encoding]::UTF8.GetBytes($body)) -TimeoutSec 14 -UseBasicParsing; "
        "  [Console]::OutputEncoding = [System.Text.Encoding]::UTF8; "
        "  Write-Output $resp.Content; "
        "  exit 0; "
        "} catch { "
        "  $r = $_.Exception.Response; "
        "  if ($r -ne $null) { "
        "    try { "
        "      $sr = New-Object System.IO.StreamReader($r.GetResponseStream(), [System.Text.Encoding]::UTF8); "
        "      $txt = $sr.ReadToEnd(); $sr.Close(); "
        "      if ($txt.Trim().StartsWith('{')) { [Console]::OutputEncoding = [System.Text.Encoding]::UTF8; Write-Output $txt; exit 0; } "
        "    } catch {} "
        "  } "
        "  [Console]::Error.WriteLine($_.Exception.Message); "
        "  exit 1; "
        "}"
    )
    env = os.environ.copy()
    env["TLHT_PS_URL"] = url
    env["TLHT_PS_BODY"] = body.decode("utf-8", errors="replace")
    env["TLHT_PS_UA"] = _USER_AGENT
    try:
        completed = subprocess.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", ps_script],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            env=env,
            creationflags=flags,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, 0, "", f"PowerShell error: {exc}"
    out = (completed.stdout or "").strip()
    err = (completed.stderr or "").strip()
    if completed.returncode == 0 and out:
        return True, 200, out, ""
    return False, 0, out, err or f"PowerShell exit {completed.returncode}"


def _post_license_resilient(url: str, body: bytes) -> tuple[bool, str, str]:
    errors: list[str] = []
    attempts: list[tuple[str, ssl.SSLContext | None, bool]] = []

    ctx_certifi = _relaxed_ssl_context(use_certifi=True)
    ctx_win = _relaxed_ssl_context(use_certifi=False)

    if ctx_certifi is not None:
        attempts.append(("urllib+certifi", ctx_certifi, False))
    if ctx_win is not None:
        attempts.append(("urllib+winstore", ctx_win, False))
    if ctx_certifi is not None:
        attempts.append(("urllib+certifi+noproxy", ctx_certifi, True))
    elif ctx_win is not None:
        attempts.append(("urllib+winstore+noproxy", ctx_win, True))

    for label, ctx, bypass_proxy in attempts:
        ok, status, text, err = _urllib_post(url, body, ctx=ctx, bypass_proxy=bypass_proxy)
        if ok:
            _log_debug(f"Online OK via {label} (HTTP {status})")
            return True, text, ""
        errors.append(f"{label}: {err}")
        _log_debug(f"Online attempt failed ({label}): {err}")

    ok_ps, status_ps, text_ps, err_ps = _powershell_post(url, body)
    if ok_ps:
        _log_debug(f"Online OK via powershell-winhttp (HTTP {status_ps})")
        return True, text_ps, ""
    if err_ps:
        errors.append(f"winhttp: {err_ps}")
        _log_debug(f"Online attempt failed (winhttp): {err_ps}")

    summary = errors[0] if errors else "Không kết nối được máy chủ."
    return False, "", summary


def verify_license_online_detail(email: str, device_id: str) -> tuple[str, str]:
    url = _license_url()
    clean_email = email.strip().lower()
    clean_device = device_id.strip().upper()
    body = json.dumps(
        {
            "action": "verify",
            "email": clean_email,
            "device_id": clean_device,
            "app_id": APP_ID,
            "app_name": APP_NAME,
        },
        ensure_ascii=False,
    ).encode("utf-8")

    ok, raw, err_detail = _post_license_resilient(url, body)
    if not ok:
        msg = (
            f"Không kết nối được hoangthiencm.id.vn ({err_detail}).\n"
            "Thầy/cô có thể dùng khung Kích hoạt Offline bên dưới."
        )
        _note(msg, "network_error")
        return "network_error", msg

    text = raw.strip()
    if not text:
        msg = "hoangthiencm.id.vn không trả nội dung. Thầy/cô có thể thử lại hoặc kích hoạt Offline."
        _note(msg, "network_error")
        return "network_error", msg

    try:
        payload = json.loads(text)
    except json.JSONDecodeError:
        _log_debug(f"Non-JSON response from server: {text[:180]!r}")
        msg = "Phản hồi từ hoangthiencm.id.vn không đúng định dạng JSON (có thể bị tường lửa/mạng chặn). Hãy dùng Kích hoạt Offline."
        _note(msg, "network_error")
        return "network_error", msg

    if not isinstance(payload, dict):
        msg = "Phản hồi kích hoạt online không đúng định dạng."
        _note(msg, "network_error")
        return "network_error", msg

    status = str(payload.get("status") or "").strip().lower()
    message = str(payload.get("message") or payload.get("error") or "").strip()
    record_email = str(payload.get("email") or clean_email).strip().lower()
    record_device = str(payload.get("device_id") or payload.get("device") or clean_device).strip().upper()

    if record_email != clean_email or record_device != clean_device:
        msg = "Máy chủ trả về Email hoặc Mã máy khác với máy này."
        _note(msg, "mismatch")
        return "mismatch", msg

    if status == "active" or (payload.get("ok") is True and status in {"", "active"}):
        msg = message or "Đã kích hoạt online trên hoangthiencm.id.vn."
        _note(msg, "active")
        return "active", msg

    msg = (
        message
        or "Tác giả đã ghi nhận. Thầy/cô liên hệ thầy Thiên qua số ĐT/Zalo: 0984410912. Chờ thầy Thiên duyệt"
    )
    _note(msg, "pending")
    return "pending", msg


def verify_license_online(email: str, device_id: str) -> bool:
    state, _msg = verify_license_online_detail(email, device_id)
    return state == "active"


# ----------------------------------------------------------------------
# KÍCH HOẠT OFFLINE BẰNG CHỮ KÝ ED25519 (RFC 8032 — PURE PYTHON)
# ----------------------------------------------------------------------
_ED_P = (1 << 255) - 19
_ED_L = (1 << 252) + 27742317777372353535851937790883648493
_ED_D = (-121665 * pow(121666, _ED_P - 2, _ED_P)) % _ED_P
_ED_I = pow(2, (_ED_P - 1) // 4, _ED_P)


def _ed_xrecover(y: int) -> int:
    xx = (y * y - 1) * pow(_ED_D * y * y + 1, _ED_P - 2, _ED_P) % _ED_P
    x = pow(xx, (_ED_P + 3) // 8, _ED_P)
    if (x * x - xx) % _ED_P != 0:
        x = (x * _ED_I) % _ED_P
    if x % 2 != 0:
        x = _ED_P - x
    return x


_ED_BY = (4 * pow(5, _ED_P - 2, _ED_P)) % _ED_P
_ED_BX = _ed_xrecover(_ED_BY)
_ED_B = (_ED_BX, _ED_BY, 1, (_ED_BX * _ED_BY) % _ED_P)


def _ed_add(p1: tuple[int, int, int, int], p2: tuple[int, int, int, int]) -> tuple[int, int, int, int]:
    x1, y1, z1, t1 = p1
    x2, y2, z2, t2 = p2
    a = ((y1 - x1) * (y2 - x2)) % _ED_P
    b = ((y1 + x1) * (y2 + x2)) % _ED_P
    c = (t1 * 2 * _ED_D * t2) % _ED_P
    d = (z1 * 2 * z2) % _ED_P
    e = (b - a) % _ED_P
    f = (d - c) % _ED_P
    g = (d + c) % _ED_P
    h = (b + a) % _ED_P
    return ((e * f) % _ED_P, (g * h) % _ED_P, (f * g) % _ED_P, (e * h) % _ED_P)


def _ed_mul(pt: tuple[int, int, int, int], scalar: int) -> tuple[int, int, int, int]:
    q = (0, 1, 1, 0)
    while scalar > 0:
        if scalar & 1:
            q = _ed_add(q, pt)
        pt = _ed_add(pt, pt)
        scalar >>= 1
    return q


def _ed_encode_point(pt: tuple[int, int, int, int]) -> bytes:
    x, y, z, _t = pt
    zi = pow(z, _ED_P - 2, _ED_P)
    x = (x * zi) % _ED_P
    y = (y * zi) % _ED_P
    return (y | ((x & 1) << 255)).to_bytes(32, "little")


def _ed_decode_point(raw: bytes) -> tuple[int, int, int, int] | None:
    if len(raw) != 32:
        return None
    y = int.from_bytes(raw, "little")
    sign = (y >> 255) & 1
    y &= (1 << 255) - 1
    if y >= _ED_P:
        return None
    u = (y * y - 1) % _ED_P
    v = (_ED_D * y * y + 1) % _ED_P
    v3 = pow(v, 3, _ED_P)
    v7 = pow(v, 7, _ED_P)
    x = (u * v3 * pow(u * v7, (_ED_P - 5) // 8, _ED_P)) % _ED_P
    vx2 = (v * x * x) % _ED_P
    if vx2 == u:
        pass
    elif vx2 == (-u) % _ED_P:
        x = (x * _ED_I) % _ED_P
    else:
        return None
    if x == 0 and sign:
        return None
    if (x & 1) != sign:
        x = _ED_P - x
    return (x, y, 1, (x * y) % _ED_P)


def _ed25519_verify(public_key: bytes, message: bytes, signature: bytes) -> bool:
    if len(public_key) != 32 or len(signature) != 64:
        return False
    r_bytes = signature[:32]
    s_val = int.from_bytes(signature[32:], "little")
    if s_val >= _ED_L:
        return False
    a_pt = _ed_decode_point(public_key)
    r_pt = _ed_decode_point(r_bytes)
    if a_pt is None or r_pt is None:
        return False
    k = int.from_bytes(hashlib.sha512(r_bytes + public_key + message).digest(), "little") % _ED_L
    lhs = _ed_mul(_ED_B, s_val)
    rhs = _ed_add(r_pt, _ed_mul(a_pt, k))
    return _ed_encode_point(lhs) == _ed_encode_point(rhs)


def _base62_decode_64bytes(text: str) -> bytes | None:
    if not text:
        return None
    val = 0
    for ch in text:
        digit = _BASE62_INDEX.get(ch)
        if digit is None:
            return None
        val = val * 62 + digit
    if val >= (1 << 512):
        return None
    return val.to_bytes(64, "big")


def offline_signing_message(email: str, device_id: str) -> bytes:
    clean_email = email.strip().lower()
    clean_device = device_id.strip().upper()
    return f"TLHT-OFFLINE-V1|{clean_email}|{clean_device}".encode("utf-8")


def normalize_offline_code(code: str) -> str:
    return re.sub(r"[\s\-]+", "", (code or "").strip())


def verify_offline_code(email: str, device_id: str, code: str) -> tuple[bool, str]:
    clean_email = email.strip().lower()
    clean_device = device_id.strip().upper()
    clean_code = normalize_offline_code(code)

    if not clean_email or "@" not in clean_email:
        msg = "Vui lòng nhập đúng Email đăng ký trước khi kiểm tra mã Offline."
        _note(msg, "offline_invalid")
        return False, msg
    if not clean_code:
        msg = "Vui lòng dán Mã kích hoạt Offline do thầy Thiên cấp."
        _note(msg, "offline_invalid")
        return False, msg
    if not clean_code.startswith(OFFLINE_CODE_PREFIX):
        msg = f"Mã Offline không đúng định dạng (phải bắt đầu bằng {OFFLINE_CODE_PREFIX})."
        _note(msg, "offline_invalid")
        return False, msg

    body = clean_code[len(OFFLINE_CODE_PREFIX) :]
    sig = _base62_decode_64bytes(body)
    if sig is None:
        msg = "Mã Offline chứa ký tự không hợp lệ hoặc bị thiếu ký tự. Hãy copy lại đầy đủ."
        _note(msg, "offline_invalid")
        return False, msg

    pub = bytes.fromhex(_OFFLINE_PUBLIC_KEY_HEX)
    msg_bytes = offline_signing_message(clean_email, clean_device)
    if not _ed25519_verify(pub, msg_bytes, sig):
        msg = "Mã Offline không khớp với Email hoặc Mã máy này. Kiểm tra lại Email (không thừa khoảng trắng) hoặc xin mã mới."
        _note(msg, "offline_invalid")
        return False, msg

    msg = "Mã kích hoạt Offline hợp lệ!"
    _note(msg, "active")
    return True, msg


# ----------------------------------------------------------------------
# LƯU & ĐỌC BẢN QUYỀN CỤC BỘ (ONLINE + OFFLINE)
# ----------------------------------------------------------------------
def _sign(payload: dict) -> str:
    body = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hmac.new(_SECRET, body.encode("utf-8"), hashlib.sha256).hexdigest()


def save_activation(email: str, mode: str = "online", offline_code: str = "") -> tuple[bool, str]:
    clean_mode = (mode or "online").strip().lower()
    if clean_mode not in {"online", "offline"}:
        msg = "Chế độ kích hoạt không hợp lệ."
        _note(msg, "save_error")
        return False, msg

    payload: dict[str, str] = {
        "email": email.strip(),
        "device_id": get_machine_id(),
        "mode": clean_mode,
        "activated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
    }
    if clean_mode == "offline":
        clean_code = normalize_offline_code(offline_code)
        ok_off, msg_off = verify_offline_code(email, payload["device_id"], clean_code)
        if not ok_off:
            return False, msg_off
        payload["offline_code"] = clean_code

    record = {"payload": payload, "sig": _sign(payload)}
    try:
        folder = license_home()
        folder.mkdir(parents=True, exist_ok=True)
        license_path().write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    except OSError as exc:
        _log_debug(f"Failed to write license.dat: {exc}")
        msg = (
            f"Đã xác thực nhưng không lưu được file bản quyền tại {license_path()}: {exc}.\n"
            "Hãy tắt tạm chống ghi thư mục (Controlled Folder Access) hoặc chạy lại không cần Admin."
        )
        _note(msg, "save_error")
        return False, msg

    msg = "Đã lưu bản quyền."
    _note(msg, "active")
    return True, msg


def current_license() -> dict | None:
    path = license_path()
    if not path.is_file():
        return None
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    payload = record.get("payload") if isinstance(record, dict) else None
    signature = record.get("sig") if isinstance(record, dict) else ""
    if not isinstance(payload, dict) or not isinstance(signature, str):
        return None
    if not hmac.compare_digest(signature, _sign(payload)):
        return None
    machine_id = get_machine_id()
    if str(payload.get("device_id") or "").upper() != machine_id:
        return None
    mode = str(payload.get("mode") or "").strip().lower()
    email = str(payload.get("email") or "").strip()
    if not email or mode not in {"online", "offline"}:
        return None
    if mode == "offline":
        code = str(payload.get("offline_code") or "").strip()
        ok_off, _ = verify_offline_code(email, machine_id, code)
        if not ok_off:
            return None
    return payload


def is_licensed() -> tuple[bool, str]:
    payload = current_license()
    if not payload:
        return False, ""
    return True, str(payload.get("email") or "")
