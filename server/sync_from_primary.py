"""
Đồng bộ định kỳ cấu hình ngưỡng AUTO, trạng thái thiết bị, lịch sử cảm biến
và nhật ký lệnh từ Primary Server sang Local Backup Server (SQLite).

Cách chạy:
  - Đồng bộ 1 lần ngay lập tức:
      python sync_from_primary.py --once
  - Đồng bộ định kỳ chạy nền (mặc định 60 giây):
      python sync_from_primary.py --interval 60
"""

import argparse
import ipaddress
import json
import os
import signal
import socket
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Tuple

from dotenv import load_dotenv

import database as db

_SERVER_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(_SERVER_DIR, ".env"))
load_dotenv(os.path.join(_SERVER_DIR, ".env.backup"), override=False)

VN_TZ = timezone(timedelta(hours=7))
_STOP_REQUESTED = False


def _now_str() -> str:
    return datetime.now(VN_TZ).strftime("%Y-%m-%d %H:%M:%S")


def _log(msg: str) -> None:
    print(f"[{_now_str()}] [SYNC] {msg}", flush=True)


def _should_bypass_proxy(url: str) -> bool:
    host = (urllib.parse.urlparse(url).hostname or "").strip().lower()
    if host in ("localhost", "127.0.0.1", "::1"):
        return True
    try:
        ip = ipaddress.ip_address(host)
        return ip.is_private or ip.is_loopback or ip.is_link_local
    except ValueError:
        return False


def fetch_json(url: str, timeout: float = 5.0) -> Dict[str, Any]:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "SmartGarden-BackupSync/1.0",
            "Accept": "application/json",
        },
    )
    if _should_bypass_proxy(url):
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return json.loads(raw)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read().decode("utf-8", errors="replace")
        return json.loads(raw)


def is_local_active(local_url: str, device_id: str, timeout: float = 2.0) -> Tuple[bool, Optional[Dict[str, Any]]]:
    """
    Kiểm tra xem Local Backup Server hiện có đang ACTIVE (đã nhận ESP32 kết nối) hay không.
    Nếu máy local đang phục vụ ESP32 thì tạm dừng ghi đè device_state từ server chính.
    """
    try:
        health = fetch_json(f"{local_url.rstrip('/')}/api/health", timeout=timeout)
        connected = health.get("esp32_connected") or []
        if device_id in connected or len(connected) > 0:
            return True, health
        return False, health
    except Exception:
        # Local server chưa khởi chạy -> an toàn để đồng bộ trước vào SQLite
        return False, None


def is_self_target(remote_health: Dict[str, Any], local_node_name: str) -> bool:
    """
    Ngăn vòng lặp tự đồng bộ khi PRIMARY_PUBLIC_URL (https://iot.mlem.food)
    đang được trỏ về chính Local Backup Server này.
    """
    role = str(remote_health.get("role", "")).strip().lower()
    if role == "backup-local":
        return True
    remote_node = str(remote_health.get("node_name", "")).strip()
    if local_node_name and remote_node and remote_node == local_node_name:
        return True
    return False


def resolve_primary_url(
    candidate_urls: List[str],
    local_node_name: str,
    lan_timeout: float = 3.0,
    public_timeout: float = 6.0,
) -> Tuple[Optional[str], Optional[Dict[str, Any]], List[str]]:
    errors: List[str] = []
    for idx, raw_url in enumerate(candidate_urls):
        url = raw_url.strip().rstrip("/")
        if not url:
            continue
        timeout = lan_timeout if idx == 0 and url.startswith("http://") else public_timeout
        try:
            health = fetch_json(f"{url}/api/health", timeout=timeout)
        except Exception as exc:
            errors.append(f"{url}: {exc}")
            continue

        if health.get("status") != "ok":
            errors.append(f"{url}: status={health.get('status')}")
            continue

        if is_self_target(health, local_node_name):
            errors.append(f"{url}: skipped (trỏ vào chính node local '{local_node_name}')")
            continue

        return url, health, errors

    return None, None, errors


def sync_once(
    candidate_urls: List[str],
    local_url: str,
    device_id: str,
    local_node_name: str,
    hours: int = 168,
    history_limit: int = 500,
    logs_limit: int = 100,
    quiet: bool = False,
) -> Dict[str, Any]:
    active_local, _ = is_local_active(local_url, device_id)
    if active_local:
        msg = "Máy local đang ACTIVE (có ESP32 kết nối) -> tạm dừng đồng bộ để giữ dữ liệu live."
        if not quiet:
            _log(msg)
        return {"ok": True, "skipped": True, "reason": "local_active", "message": msg}

    primary_url, _, errors = resolve_primary_url(candidate_urls, local_node_name)
    if not primary_url:
        detail = "; ".join(errors) if errors else "Không có URL server chính nào được cấu hình"
        if not quiet:
            _log(f"Không tìm thấy server chính khả dụng ({detail}).")
        return {"ok": False, "skipped": False, "reason": "primary_unreachable", "message": detail}

    q_dev = urllib.parse.quote(device_id, safe="")
    clamped_hours = max(1, min(168, int(hours)))
    clamped_hist = max(10, min(500, int(history_limit)))
    clamped_logs = max(1, min(100, int(logs_limit)))

    try:
        status_data = fetch_json(f"{primary_url}/api/status?device_id={q_dev}", timeout=6.0)
        hist_resp = fetch_json(
            f"{primary_url}/api/history?device_id={q_dev}&hours={clamped_hours}&limit={clamped_hist}",
            timeout=8.0,
        )
        logs_resp = fetch_json(
            f"{primary_url}/api/logs?device_id={q_dev}&limit={clamped_logs}",
            timeout=8.0,
        )
    except Exception as exc:
        msg = f"Lỗi khi tải dữ liệu từ {primary_url}: {exc}"
        if not quiet:
            _log(msg)
        return {"ok": False, "skipped": False, "reason": "fetch_error", "message": msg}

    history_items = hist_resp.get("items") or []
    log_items = logs_resp.get("items") or []

    # Kiểm tra lại lần cuối ngay trước khi ghi SQLite (tránh race condition lúc ESP32 vừa nối vào local)
    active_again, _ = is_local_active(local_url, device_id)
    if active_again:
        msg = "ESP32 vừa kết nối vào máy local trong lúc tải dữ liệu -> hủy ghi đè."
        if not quiet:
            _log(msg)
        return {"ok": True, "skipped": True, "reason": "local_became_active", "message": msg}

    merged = db.merge_synced_snapshot(
        device_id=device_id,
        status_data=status_data,
        history_items=history_items,
        log_items=log_items,
        preserve_offline=True,
    )

    th = status_data.get("thresholds") or {}
    if not quiet:
        _log(
            f"Đồng bộ OK từ {primary_url} | mode={status_data.get('mode')} "
            f"| thresholds=soil({th.get('soil_dry_pct')}-{th.get('soil_wet_pct')}%) "
            f"temp({th.get('temp_low_c')}-{th.get('temp_high_c')}C) "
            f"| +history={merged['history_added']} | +logs={merged['logs_added']}"
        )

    return {
        "ok": True,
        "skipped": False,
        "source_url": primary_url,
        "merged": merged,
        "mode": status_data.get("mode"),
        "thresholds": th,
    }


def _handle_stop(signum: int, _frame: Any) -> None:
    global _STOP_REQUESTED
    _STOP_REQUESTED = True


def build_candidate_urls(primary_override: Optional[str] = None) -> List[str]:
    if primary_override:
        return [u.strip() for u in primary_override.split(",") if u.strip()]
    urls: List[str] = []
    lan_url = os.getenv("PRIMARY_LAN_URL", "http://192.168.1.146:8910").strip()
    pub_url = os.getenv("PRIMARY_PUBLIC_URL", os.getenv("PUBLIC_DOMAIN", "https://iot.mlem.food")).strip()
    if lan_url:
        urls.append(lan_url)
    if pub_url and pub_url not in urls:
        urls.append(pub_url)
    return urls


def main() -> int:
    parser = argparse.ArgumentParser(description="Smart Garden Primary -> Local Backup SQLite Sync")
    parser.add_argument("--once", action="store_true", help="Đồng bộ 1 lần rồi thoát")
    parser.add_argument(
        "--allow-offline",
        action="store_true",
        help="Với --once: vẫn trả exit code 0 nếu server chính đang offline",
    )
    parser.add_argument(
        "--interval",
        type=int,
        default=int(os.getenv("SYNC_INTERVAL_SEC", "60")),
        help="Chu kỳ đồng bộ (giây) khi chạy nền",
    )
    parser.add_argument("--primary-url", type=str, default=None, help="URL server chính (tùy chọn)")
    parser.add_argument(
        "--local-url",
        type=str,
        default=f"http://127.0.0.1:{os.getenv('SERVER_PORT', '8910')}",
        help="URL local backup server để kiểm tra trạng thái Active",
    )
    parser.add_argument(
        "--device-id",
        type=str,
        default=os.getenv("DEVICE_ID", "garden_01"),
        help="Device ID cần đồng bộ",
    )
    parser.add_argument("--hours", type=int, default=168, help="Số giờ lịch sử cảm biến cần đồng bộ (1-168)")
    parser.add_argument("--history-limit", type=int, default=500, help="Số điểm lịch sử tối đa (10-500)")
    parser.add_argument("--logs-limit", type=int, default=100, help="Số dòng nhật ký lệnh tối đa (1-100)")
    args = parser.parse_args()

    local_node_name = os.getenv("SERVER_NODE_NAME", socket.gethostname())
    candidates = build_candidate_urls(args.primary_url)

    if args.once:
        res = sync_once(
            candidate_urls=candidates,
            local_url=args.local_url,
            device_id=args.device_id,
            local_node_name=local_node_name,
            hours=args.hours,
            history_limit=args.history_limit,
            logs_limit=args.logs_limit,
        )
        if res["ok"] or args.allow_offline:
            return 0
        return 1

    signal.signal(signal.SIGINT, _handle_stop)
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, _handle_stop)

    interval = max(10, int(args.interval))
    _log(
        f"Khởi chạy đồng bộ định kỳ mỗi {interval}s | device={args.device_id} "
        f"| candidates={candidates} | local_node={local_node_name}"
    )

    while not _STOP_REQUESTED:
        sync_once(
            candidate_urls=candidates,
            local_url=args.local_url,
            device_id=args.device_id,
            local_node_name=local_node_name,
            hours=args.hours,
            history_limit=args.history_limit,
            logs_limit=args.logs_limit,
        )
        for _ in range(interval):
            if _STOP_REQUESTED:
                break
            time.sleep(1)

    _log("Đã dừng tiến trình đồng bộ.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
