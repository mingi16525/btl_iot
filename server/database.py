import json
import os
import sqlite3
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "smart_garden.db")

VN_TZ = timezone(timedelta(hours=7))


def now_iso() -> str:
    return datetime.now(VN_TZ).strftime("%Y-%m-%d %H:%M:%S")


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, timeout=5.0, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA busy_timeout=5000;")
    return conn


def init_db(default_device_id: str = "garden_01") -> None:
    conn = get_conn()
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS device_state (
            device_id TEXT PRIMARY KEY,
            temp REAL DEFAULT 0.0,
            hum REAL DEFAULT 0.0,
            soil_raw INTEGER DEFAULT 0,
            soil_pct INTEGER DEFAULT 0,
            pump INTEGER DEFAULT 0,
            fan INTEGER DEFAULT 0,
            led INTEGER DEFAULT 0,
            mode TEXT DEFAULT 'AUTO',
            soil_dry_pct INTEGER DEFAULT 35,
            soil_wet_pct INTEGER DEFAULT 65,
            temp_high_c REAL DEFAULT 32.0,
            temp_low_c REAL DEFAULT 29.0,
            online INTEGER DEFAULT 0,
            last_seen TEXT DEFAULT ''
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS sensor_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            device_id TEXT NOT NULL,
            temp REAL NOT NULL,
            hum REAL NOT NULL,
            soil_raw INTEGER NOT NULL,
            soil_pct INTEGER NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS command_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            device_id TEXT NOT NULL,
            source TEXT NOT NULL,
            action TEXT NOT NULL,
            payload_json TEXT NOT NULL,
            status TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )

    cur.execute(
        "CREATE INDEX IF NOT EXISTS idx_sensor_logs_dev_time ON sensor_logs(device_id, created_at)"
    )
    cur.execute(
        "CREATE INDEX IF NOT EXISTS idx_command_logs_dev_time ON command_logs(device_id, created_at)"
    )

    # Đảm bảo tồn tại bản ghi mặc định cho thiết bị chính
    cur.execute(
        """
        INSERT OR IGNORE INTO device_state (device_id, online, last_seen)
        VALUES (?, 0, '')
        """,
        (default_device_id,),
    )

    conn.commit()
    conn.close()


def get_device_state(device_id: str = "garden_01") -> Dict[str, Any]:
    conn = get_conn()
    row = conn.execute(
        "SELECT * FROM device_state WHERE device_id = ?", (device_id,)
    ).fetchone()
    conn.close()

    if not row:
        init_db(device_id)
        return get_device_state(device_id)

    return {
        "device_id": row["device_id"],
        "temp": round(float(row["temp"]), 1),
        "hum": round(float(row["hum"]), 1),
        "soil_raw": int(row["soil_raw"]),
        "soil_pct": int(row["soil_pct"]),
        "relays": {
            "pump": bool(row["pump"]),
            "fan": bool(row["fan"]),
            "led": bool(row["led"]),
        },
        "mode": row["mode"],
        "thresholds": {
            "soil_dry_pct": int(row["soil_dry_pct"]),
            "soil_wet_pct": int(row["soil_wet_pct"]),
            "temp_high_c": round(float(row["temp_high_c"]), 1),
            "temp_low_c": round(float(row["temp_low_c"]), 1),
        },
        "online": bool(row["online"]),
        "last_seen": row["last_seen"],
    }


def update_telemetry(
    device_id: str,
    temp: float,
    hum: float,
    soil_raw: int,
    soil_pct: int,
    pump: bool,
    fan: bool,
    led: bool,
    mode: str,
    save_history: bool = False,
) -> Dict[str, Any]:
    ts = now_iso()
    conn = get_conn()
    conn.execute(
        """
        INSERT INTO device_state (device_id, temp, hum, soil_raw, soil_pct, pump, fan, led, mode, online, last_seen)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?)
        ON CONFLICT(device_id) DO UPDATE SET
            temp=excluded.temp,
            hum=excluded.hum,
            soil_raw=excluded.soil_raw,
            soil_pct=excluded.soil_pct,
            pump=excluded.pump,
            fan=excluded.fan,
            led=excluded.led,
            mode=excluded.mode,
            online=1,
            last_seen=excluded.last_seen
        """,
        (
            device_id,
            temp,
            hum,
            soil_raw,
            soil_pct,
            int(pump),
            int(fan),
            int(led),
            mode,
            ts,
        ),
    )

    if save_history:
        conn.execute(
            """
            INSERT INTO sensor_logs (device_id, temp, hum, soil_raw, soil_pct, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (device_id, temp, hum, soil_raw, soil_pct, ts),
        )

    conn.commit()
    conn.close()
    return get_device_state(device_id)


def set_device_online(device_id: str, online: bool) -> Dict[str, Any]:
    ts = now_iso()
    conn = get_conn()
    if online:
        conn.execute(
            "UPDATE device_state SET online = 1, last_seen = ? WHERE device_id = ?",
            (ts, device_id),
        )
    else:
        conn.execute(
            "UPDATE device_state SET online = 0 WHERE device_id = ?",
            (device_id,),
        )
    conn.commit()
    conn.close()
    return get_device_state(device_id)


def update_relays_and_mode(
    device_id: str,
    pump: Optional[bool] = None,
    fan: Optional[bool] = None,
    led: Optional[bool] = None,
    mode: Optional[str] = None,
) -> Dict[str, Any]:
    state = get_device_state(device_id)
    new_pump = state["relays"]["pump"] if pump is None else pump
    new_fan = state["relays"]["fan"] if fan is None else fan
    new_led = state["relays"]["led"] if led is None else led
    new_mode = state["mode"] if mode is None else mode

    conn = get_conn()
    conn.execute(
        """
        UPDATE device_state
        SET pump = ?, fan = ?, led = ?, mode = ?
        WHERE device_id = ?
        """,
        (int(new_pump), int(new_fan), int(new_led), new_mode, device_id),
    )
    conn.commit()
    conn.close()
    return get_device_state(device_id)


def update_config(
    device_id: str,
    mode: Optional[str] = None,
    soil_dry_pct: Optional[int] = None,
    soil_wet_pct: Optional[int] = None,
    temp_high_c: Optional[float] = None,
    temp_low_c: Optional[float] = None,
) -> Dict[str, Any]:
    state = get_device_state(device_id)
    th = state["thresholds"]

    new_mode = mode if mode in ("AUTO", "MANUAL") else state["mode"]
    new_dry = th["soil_dry_pct"] if soil_dry_pct is None else soil_dry_pct
    new_wet = th["soil_wet_pct"] if soil_wet_pct is None else soil_wet_pct
    new_th = th["temp_high_c"] if temp_high_c is None else temp_high_c
    new_tl = th["temp_low_c"] if temp_low_c is None else temp_low_c

    conn = get_conn()
    conn.execute(
        """
        UPDATE device_state
        SET mode = ?, soil_dry_pct = ?, soil_wet_pct = ?, temp_high_c = ?, temp_low_c = ?
        WHERE device_id = ?
        """,
        (new_mode, new_dry, new_wet, new_th, new_tl, device_id),
    )
    conn.commit()
    conn.close()
    return get_device_state(device_id)


def add_command_log(
    device_id: str, source: str, action: str, payload: Dict[str, Any], status: str
) -> Dict[str, Any]:
    ts = now_iso()
    payload_str = json.dumps(payload, ensure_ascii=False)
    conn = get_conn()
    cur = conn.execute(
        """
        INSERT INTO command_logs (device_id, source, action, payload_json, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (device_id, source, action, payload_str, status, ts),
    )
    row_id = cur.lastrowid
    conn.commit()
    conn.close()
    return {
        "id": row_id,
        "device_id": device_id,
        "source": source,
        "action": action,
        "payload": payload,
        "status": status,
        "created_at": ts,
    }


def get_sensor_history(
    device_id: str = "garden_01", hours: int = 24, limit: int = 120
) -> List[Dict[str, Any]]:
    since = (datetime.now(VN_TZ) - timedelta(hours=hours)).strftime("%Y-%m-%d %H:%M:%S")
    conn = get_conn()
    rows = conn.execute(
        """
        SELECT temp, hum, soil_raw, soil_pct, created_at
        FROM sensor_logs
        WHERE device_id = ? AND created_at >= ?
        ORDER BY id DESC
        LIMIT ?
        """,
        (device_id, since, limit),
    ).fetchall()
    conn.close()
    result = [
        {
            "temp": round(float(r["temp"]), 1),
            "hum": round(float(r["hum"]), 1),
            "soil_raw": int(r["soil_raw"]),
            "soil_pct": int(r["soil_pct"]),
            "created_at": r["created_at"],
        }
        for r in reversed(rows)
    ]
    return result


def get_command_logs(device_id: str = "garden_01", limit: int = 30) -> List[Dict[str, Any]]:
    conn = get_conn()
    rows = conn.execute(
        """
        SELECT id, device_id, source, action, payload_json, status, created_at
        FROM command_logs
        WHERE device_id = ?
        ORDER BY id DESC
        LIMIT ?
        """,
        (device_id, limit),
    ).fetchall()
    conn.close()
    return [
        {
            "id": r["id"],
            "device_id": r["device_id"],
            "source": r["source"],
            "action": r["action"],
            "payload": json.loads(r["payload_json"]),
            "status": r["status"],
            "created_at": r["created_at"],
        }
        for r in rows
    ]


def _normalize_payload_json(payload_obj: Any) -> str:
    if isinstance(payload_obj, str):
        try:
            payload_obj = json.loads(payload_obj)
        except Exception:
            return payload_obj
    if payload_obj is None:
        payload_obj = {}
    return json.dumps(payload_obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def merge_synced_snapshot(
    device_id: str,
    status_data: Optional[Dict[str, Any]] = None,
    history_items: Optional[List[Dict[str, Any]]] = None,
    log_items: Optional[List[Dict[str, Any]]] = None,
    preserve_offline: bool = True,
) -> Dict[str, Any]:
    """
    Đồng bộ idempotent trạng thái thiết bị, ngưỡng AUTO, lịch sử cảm biến và nhật ký lệnh
    từ server chính sang SQLite cục bộ mà không nhân đôi bản ghi.
    """
    init_db(device_id)
    conn = get_conn()
    cur = conn.cursor()

    state_updated = False
    if status_data:
        relays = status_data.get("relays") or {}
        thresholds = status_data.get("thresholds") or {}
        online_val = 0 if preserve_offline else int(bool(status_data.get("online", False)))
        cur.execute(
            """
            INSERT INTO device_state (
                device_id, temp, hum, soil_raw, soil_pct,
                pump, fan, led, mode,
                soil_dry_pct, soil_wet_pct, temp_high_c, temp_low_c,
                online, last_seen
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(device_id) DO UPDATE SET
                temp=excluded.temp,
                hum=excluded.hum,
                soil_raw=excluded.soil_raw,
                soil_pct=excluded.soil_pct,
                pump=excluded.pump,
                fan=excluded.fan,
                led=excluded.led,
                mode=excluded.mode,
                soil_dry_pct=excluded.soil_dry_pct,
                soil_wet_pct=excluded.soil_wet_pct,
                temp_high_c=excluded.temp_high_c,
                temp_low_c=excluded.temp_low_c,
                online=excluded.online,
                last_seen=excluded.last_seen
            """,
            (
                device_id,
                float(status_data.get("temp", 0.0)),
                float(status_data.get("hum", 0.0)),
                int(status_data.get("soil_raw", 0)),
                int(status_data.get("soil_pct", 0)),
                int(bool(relays.get("pump", False))),
                int(bool(relays.get("fan", False))),
                int(bool(relays.get("led", False))),
                str(status_data.get("mode", "AUTO")),
                int(thresholds.get("soil_dry_pct", 35)),
                int(thresholds.get("soil_wet_pct", 65)),
                float(thresholds.get("temp_high_c", 32.0)),
                float(thresholds.get("temp_low_c", 29.0)),
                online_val,
                str(status_data.get("last_seen", "")),
            ),
        )
        state_updated = True

    history_added = 0
    if history_items:
        existing_ts = {
            row["created_at"]
            for row in cur.execute(
                "SELECT created_at FROM sensor_logs WHERE device_id = ?",
                (device_id,),
            ).fetchall()
        }
        for item in history_items:
            created_at = str(item.get("created_at", "")).strip()
            if not created_at or created_at in existing_ts:
                continue
            cur.execute(
                """
                INSERT INTO sensor_logs (device_id, temp, hum, soil_raw, soil_pct, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    device_id,
                    float(item.get("temp", 0.0)),
                    float(item.get("hum", 0.0)),
                    int(item.get("soil_raw", 0)),
                    int(item.get("soil_pct", 0)),
                    created_at,
                ),
            )
            existing_ts.add(created_at)
            history_added += 1

    logs_added = 0
    if log_items:
        existing_counts: Dict[tuple, int] = {}
        for row in cur.execute(
            """
            SELECT source, action, payload_json, status, created_at
            FROM command_logs
            WHERE device_id = ?
            """,
            (device_id,),
        ).fetchall():
            sig = (
                row["source"],
                row["action"],
                _normalize_payload_json(row["payload_json"]),
                row["status"],
                row["created_at"],
            )
            existing_counts[sig] = existing_counts.get(sig, 0) + 1

        remote_counts: Dict[tuple, int] = {}
        for item in reversed(log_items):
            source = str(item.get("source", ""))
            action = str(item.get("action", ""))
            payload_obj = item.get("payload")
            if payload_obj is None:
                payload_obj = {}
            payload_norm = _normalize_payload_json(payload_obj)
            payload_store = json.dumps(payload_obj, ensure_ascii=False)
            status = str(item.get("status", ""))
            created_at = str(item.get("created_at", "")).strip()
            if not created_at:
                continue
            sig = (source, action, payload_norm, status, created_at)
            remote_counts[sig] = remote_counts.get(sig, 0) + 1
            if remote_counts[sig] <= existing_counts.get(sig, 0):
                continue
            cur.execute(
                """
                INSERT INTO command_logs (device_id, source, action, payload_json, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (device_id, source, action, payload_store, status, created_at),
            )
            logs_added += 1

    conn.commit()
    conn.close()
    return {
        "state_updated": state_updated,
        "history_added": history_added,
        "logs_added": logs_added,
    }
