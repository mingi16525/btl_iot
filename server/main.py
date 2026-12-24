import asyncio
import base64
import hashlib
import hmac
import html as html_lib
import json
import os
import socket
import time
from typing import Any, Dict, List, Literal, Optional, Set
from urllib.parse import parse_qs, urlencode

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query, Request, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

import database as db

_SERVER_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(_SERVER_DIR, ".env"))
load_dotenv(os.path.join(_SERVER_DIR, ".env.backup"), override=False)

SERVER_HOST = os.getenv("SERVER_HOST", "0.0.0.0")
SERVER_PORT = int(os.getenv("SERVER_PORT", "8910"))
SERVER_ROLE = os.getenv("SERVER_ROLE", "primary")
SERVER_NODE_NAME = os.getenv("SERVER_NODE_NAME", socket.gethostname())
DEFAULT_DEVICE_ID = os.getenv("DEVICE_ID", "garden_01")
DEVICE_TOKEN = os.getenv("DEVICE_TOKEN", "smartgarden_secret_2026")
PUBLIC_DOMAIN = os.getenv("PUBLIC_DOMAIN", "https://iot.mlem.food")
SENSOR_LOG_INTERVAL_SEC = int(os.getenv("SENSOR_LOG_INTERVAL_SEC", "10"))
ANDROID_APP_PACKAGE = os.getenv("ANDROID_APP_PACKAGE", "com.iot.smartgarden.smart_garden_app")
ANDROID_APP_SHA256 = os.getenv(
    "ANDROID_APP_SHA256",
    "39:D5:0C:44:78:8F:8C:FF:D9:DF:9B:9F:69:24:7B:20:93:56:5D:4E:78:7F:97:69:FD:68:FC:F1:08:E3:75:55,"
    "AD:17:9F:61:5A:59:91:98:C6:78:AB:58:05:7D:FF:E6:F3:24:8D:58:79:73:13:78:62:53:96:60:87:95:E8:D8,"
    "50:92:E1:0B:01:E9:4A:88:9F:EA:2C:EA:50:2C:0D:24:D8:46:4B:07:E8:6E:2A:53:49:CC:3D:F6:5D:A6:DD:8C,"
    "22:09:FD:FC:BB:41:26:AB:04:A4:CA:A4:68:B4:04:6C:1A:21:56:5A:86:85:C2:1D:EC:94:41:5D:3B:8F:40:65,"
    "57:B4:29:B8:55:02:68:DE:A4:5C:45:A6:A7:29:82:2B:E9:38:D7:5F:0A:BF:FB:2F:2D:F9:47:F2:5A:25:19:05",
)
SMART_HOME_CLIENT_ID = os.getenv("SMART_HOME_CLIENT_ID", "smartgarden-google-home")
SMART_HOME_CLIENT_SECRET = os.getenv("SMART_HOME_CLIENT_SECRET", "smartgarden_oauth_secret_2026")
SMART_HOME_TOKEN_SECRET = os.getenv("SMART_HOME_TOKEN_SECRET", "smartgarden_token_hmac_2026")
SMART_HOME_PUMP_DURATION_SEC = int(os.getenv("SMART_HOME_PUMP_DURATION_SEC", "5"))

app = FastAPI(
    title="Smart Garden IoT Server",
    version="1.0.0",
    description="Server điều khiển & giám sát Vườn Thông Minh ESP32 (Web + Mobile App + Gemini Deep Link)",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
os.makedirs(STATIC_DIR, exist_ok=True)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


# ==================== QUẢN LÝ KẾT NỐI WEBSOCKET ====================
class ConnectionHub:
    def __init__(self) -> None:
        self.esp32_sockets: Dict[str, WebSocket] = {}
        self.client_sockets: Set[WebSocket] = set()
        self.last_history_saved: Dict[str, float] = {}
        self.pump_timer_task: Optional[asyncio.Task] = None

    async def connect_esp32(self, device_id: str, ws: WebSocket) -> None:
        await ws.accept()
        old_ws = self.esp32_sockets.get(device_id)
        if old_ws and old_ws is not ws:
            try:
                await old_ws.close()
            except Exception:
                pass
        self.esp32_sockets[device_id] = ws
        state = db.set_device_online(device_id, True)
        # Đẩy cấu hình hiện tại xuống ESP32 ngay khi vừa kết nối
        await self.send_to_esp32(
            device_id,
            {
                "type": "config",
                "mode": state["mode"],
                "thresholds": state["thresholds"],
                "relays": state["relays"],
            },
        )
        await self.broadcast_clients({"type": "state", "data": state})

    async def disconnect_esp32(self, device_id: str, ws: WebSocket) -> None:
        if self.esp32_sockets.get(device_id) is ws:
            del self.esp32_sockets[device_id]
            state = db.set_device_online(device_id, False)
            await self.broadcast_clients({"type": "state", "data": state})

    async def connect_client(self, ws: WebSocket) -> None:
        await ws.accept()
        self.client_sockets.add(ws)
        state = db.get_device_state(DEFAULT_DEVICE_ID)
        logs = db.get_command_logs(DEFAULT_DEVICE_ID, limit=15)
        await ws.send_json({"type": "init", "data": state, "logs": logs})

    def disconnect_client(self, ws: WebSocket) -> None:
        self.client_sockets.discard(ws)

    async def send_to_esp32(self, device_id: str, message: Dict[str, Any]) -> bool:
        ws = self.esp32_sockets.get(device_id)
        if not ws:
            return False
        try:
            await ws.send_json(message)
            return True
        except Exception:
            await self.disconnect_esp32(device_id, ws)
            return False

    async def broadcast_clients(self, message: Dict[str, Any]) -> None:
        dead: List[WebSocket] = []
        for ws in list(self.client_sockets):
            try:
                await ws.send_json(message)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.client_sockets.discard(ws)


hub = ConnectionHub()


@app.on_event("startup")
async def on_startup() -> None:
    db.init_db(DEFAULT_DEVICE_ID)
    # Khi server mới bật, reset trạng thái online về False cho tới khi ESP32 kết nối lại
    db.set_device_online(DEFAULT_DEVICE_ID, False)


# ==================== PYDANTIC MODELS ====================
class ControlRequest(BaseModel):
    device_id: str = Field(default=DEFAULT_DEVICE_ID)
    pump: Optional[bool] = None
    fan: Optional[bool] = None
    led: Optional[bool] = None
    mode: Optional[Literal["AUTO", "MANUAL"]] = None
    duration_s: Optional[int] = Field(default=None, ge=1, le=60)
    source: str = Field(default="web")


class ConfigRequest(BaseModel):
    device_id: str = Field(default=DEFAULT_DEVICE_ID)
    mode: Optional[Literal["AUTO", "MANUAL"]] = None
    soil_dry_pct: Optional[int] = Field(default=None, ge=5, le=95)
    soil_wet_pct: Optional[int] = Field(default=None, ge=10, le=100)
    temp_high_c: Optional[float] = Field(default=None, ge=15.0, le=60.0)
    temp_low_c: Optional[float] = Field(default=None, ge=10.0, le=55.0)
    source: str = Field(default="web")


# ==================== HELPER TỰ TẮT BƠM THEO HẸN GIỜ ====================
async def _auto_off_pump(device_id: str, delay_sec: int) -> None:
    try:
        await asyncio.sleep(delay_sec)
        state = db.update_relays_and_mode(device_id, pump=False)
        sent = await hub.send_to_esp32(
            device_id,
            {
                "type": "command",
                "cmd_id": f"auto_off_{int(time.time())}",
                "source": "server_timer",
                "action": "set_device",
                "payload": {"pump": False},
            },
        )
        log = db.add_command_log(
            device_id,
            "server_timer",
            "auto_off_pump",
            {"pump": False, "after_s": delay_sec},
            "sent" if sent else "offline_saved",
        )
        await hub.broadcast_clients({"type": "state", "data": state, "log": log})
    except asyncio.CancelledError:
        pass


# ==================== WEB & REST ENDPOINTS ====================
APK_PATH = os.path.abspath(
    os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "..",
        "mobile_app",
        "build",
        "app",
        "outputs",
        "flutter-apk",
        "app-release.apk",
    )
)


@app.get("/")
async def serve_dashboard() -> FileResponse:
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))


@app.get("/.well-known/assetlinks.json")
async def android_asset_links() -> JSONResponse:
    """Digital Asset Links de Android xac thuc App Link cho https://iot.mlem.food/control."""
    fingerprints = [fp.strip().upper() for fp in ANDROID_APP_SHA256.split(",") if fp.strip()]
    payload = [
        {
            "relation": [
                "delegate_permission/common.handle_all_urls",
                "delegate_permission/common.get_login_creds",
            ],
            "target": {
                "namespace": "android_app",
                "package_name": ANDROID_APP_PACKAGE,
                "sha256_cert_fingerprints": fingerprints,
            },
        }
    ]
    return JSONResponse(
        content=payload,
        headers={"Cache-Control": "public, max-age=300"},
    )


@app.get("/control", response_class=HTMLResponse)
async def app_link_control_fallback() -> HTMLResponse:
    """
    Trang du phong cho Android App Link (https://iot.mlem.food/control?...).
    Khi Android da xac thuc App Link, he dieu hanh se mo thang App Flutter.
    Neu mo bang trinh duyet thuong, trang nay chi chuyen huong sang smartgarden://control
    hoac intent:// (khong thuc thi lenh truc tiep tren GET de tranh prefetch/crawler kich hoat).
    """
    html = f"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Mở ứng dụng Vườn Thông Minh IoT</title>
  <style>
    body {{
      margin: 0; padding: 24px; min-height: 100vh;
      display: flex; align-items: center; justify-content: center;
      background: #0f172a; color: #e2e8f0;
      font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
    }}
    .card {{
      width: 100%; max-width: 420px; background: #1e293b;
      border: 1px solid #334155; border-radius: 16px; padding: 24px;
      text-align: center; box-sizing: border-box;
    }}
    h1 {{ font-size: 20px; margin: 0 0 8px; color: #34d399; }}
    p {{ font-size: 14px; color: #94a3b8; line-height: 1.5; margin: 0 0 18px; }}
    .cmd {{
      background: #0f172a; border: 1px solid #334155; border-radius: 10px;
      padding: 10px 12px; font-family: monospace; font-size: 12px;
      color: #38bdf8; word-break: break-all; margin-bottom: 18px;
    }}
    .btn {{
      display: block; width: 100%; box-sizing: border-box;
      padding: 12px 16px; border-radius: 10px; text-decoration: none;
      font-weight: 700; font-size: 15px; margin-bottom: 10px;
    }}
    .btn-primary {{ background: #10b981; color: #ffffff; }}
    .btn-secondary {{ background: #334155; color: #e2e8f0; font-weight: 600; font-size: 13px; }}
    .links {{ margin-top: 12px; font-size: 13px; }}
    .links a {{ color: #38bdf8; text-decoration: none; margin: 0 8px; }}
  </style>
</head>
<body>
  <div class="card">
    <h1>🌿 Vườn Thông Minh IoT</h1>
    <p>Đang mở ứng dụng Android để thực thi lệnh điều khiển...</p>
    <div id="cmd-preview" class="cmd"></div>
    <a id="btn-intent" class="btn btn-primary" href="#">Mở bằng App Vườn Thông Minh</a>
    <a id="btn-scheme" class="btn btn-secondary" href="#">Mở dự phòng (smartgarden://)</a>
    <div class="links">
      <a href="/download/apk">📲 Tải App (.apk)</a> ·
      <a href="/">🌐 Mở Web Dashboard</a>
    </div>
  </div>
  <script>
    (function () {{
      var qs = window.location.search || "";
      var schemeUrl = "smartgarden://control" + qs;
      var intentUrl =
        "intent://control" + qs +
        "#Intent;scheme=smartgarden;package={ANDROID_APP_PACKAGE};end";
      document.getElementById("cmd-preview").textContent = schemeUrl;
      document.getElementById("btn-intent").href = intentUrl;
      document.getElementById("btn-scheme").href = schemeUrl;
      if (qs.length > 1) {{
        window.location.replace(schemeUrl);
      }}
    }})();
  </script>
</body>
</html>"""
    return HTMLResponse(content=html)


@app.get("/download/apk")
async def download_apk() -> FileResponse:
    if not os.path.exists(APK_PATH):
        raise HTTPException(
            status_code=404,
            detail="Chưa có file APK. Vui lòng chạy 'flutter build apk --release' trước.",
        )
    return FileResponse(
        APK_PATH,
        media_type="application/vnd.android.package-archive",
        filename="VuonThongMinh_IoT.apk",
    )


@app.get("/api/health")
async def health_check() -> Dict[str, Any]:
    return {
        "status": "ok",
        "service": "Smart Garden IoT Server",
        "role": SERVER_ROLE,
        "node_name": SERVER_NODE_NAME,
        "port": SERVER_PORT,
        "public_domain": PUBLIC_DOMAIN,
        "esp32_connected": list(hub.esp32_sockets.keys()),
        "clients_connected": len(hub.client_sockets),
    }


@app.get("/api/status")
async def api_status(device_id: str = Query(default=DEFAULT_DEVICE_ID)) -> Dict[str, Any]:
    return db.get_device_state(device_id)


@app.get("/api/history")
async def api_history(
    device_id: str = Query(default=DEFAULT_DEVICE_ID),
    hours: int = Query(default=24, ge=1, le=168),
    limit: int = Query(default=120, ge=10, le=500),
) -> Dict[str, Any]:
    return {
        "device_id": device_id,
        "hours": hours,
        "items": db.get_sensor_history(device_id, hours=hours, limit=limit),
    }


@app.get("/api/logs")
async def api_logs(
    device_id: str = Query(default=DEFAULT_DEVICE_ID),
    limit: int = Query(default=30, ge=1, le=100),
) -> Dict[str, Any]:
    return {
        "device_id": device_id,
        "items": db.get_command_logs(device_id, limit=limit),
    }


@app.post("/api/control")
async def api_control(req: ControlRequest) -> Dict[str, Any]:
    payload: Dict[str, Any] = {}
    if req.pump is not None:
        payload["pump"] = req.pump
    if req.fan is not None:
        payload["fan"] = req.fan
    if req.led is not None:
        payload["led"] = req.led
    if req.mode is not None:
        payload["mode"] = req.mode
    if req.duration_s is not None:
        payload["duration_s"] = req.duration_s

    if not payload:
        raise HTTPException(status_code=400, detail="Không có tham số điều khiển nào được gửi.")

    # Nếu người dùng bật/tắt thủ công 1 thiết bị khi đang ở AUTO, tự chuyển sang MANUAL trừ khi có chỉ định khác
    effective_mode = req.mode
    if effective_mode is None and any(k in payload for k in ("pump", "fan", "led")):
        effective_mode = "MANUAL"
        payload["mode"] = "MANUAL"

    state = db.update_relays_and_mode(
        req.device_id,
        pump=req.pump,
        fan=req.fan,
        led=req.led,
        mode=effective_mode,
    )

    cmd_msg = {
        "type": "command",
        "cmd_id": f"cmd_{int(time.time() * 1000)}",
        "source": req.source,
        "action": "set_device",
        "payload": payload,
    }
    sent = await hub.send_to_esp32(req.device_id, cmd_msg)

    # Hẹn giờ tắt bơm trên server (dự phòng an toàn) nếu có duration_s và pump=True
    if req.pump is True and req.duration_s:
        if hub.pump_timer_task and not hub.pump_timer_task.done():
            hub.pump_timer_task.cancel()
        hub.pump_timer_task = asyncio.create_task(_auto_off_pump(req.device_id, req.duration_s))
    elif req.pump is False and hub.pump_timer_task and not hub.pump_timer_task.done():
        hub.pump_timer_task.cancel()

    log = db.add_command_log(
        req.device_id,
        req.source,
        "control",
        payload,
        "sent_to_esp32" if sent else "saved_esp32_offline",
    )
    await hub.broadcast_clients({"type": "state", "data": state, "log": log})

    return {
        "ok": True,
        "delivered_to_esp32": sent,
        "state": state,
        "log": log,
    }


@app.post("/api/config")
async def api_config(req: ConfigRequest) -> Dict[str, Any]:
    state = db.update_config(
        req.device_id,
        mode=req.mode,
        soil_dry_pct=req.soil_dry_pct,
        soil_wet_pct=req.soil_wet_pct,
        temp_high_c=req.temp_high_c,
        temp_low_c=req.temp_low_c,
    )

    cfg_msg = {
        "type": "config",
        "mode": state["mode"],
        "thresholds": state["thresholds"],
    }
    sent = await hub.send_to_esp32(req.device_id, cfg_msg)
    log = db.add_command_log(
        req.device_id,
        req.source,
        "update_config",
        cfg_msg,
        "sent_to_esp32" if sent else "saved_esp32_offline",
    )
    await hub.broadcast_clients({"type": "state", "data": state, "log": log})

    return {
        "ok": True,
        "delivered_to_esp32": sent,
        "state": state,
    }


# ==================== WEBSOCKET CHO ESP32 ====================
@app.websocket("/ws/esp32")
async def ws_esp32(
    ws: WebSocket,
    device_id: str = Query(default=DEFAULT_DEVICE_ID),
    token: str = Query(default=""),
) -> None:
    if DEVICE_TOKEN and token != DEVICE_TOKEN:
        await ws.close(code=1008, reason="Invalid device token")
        return

    await hub.connect_esp32(device_id, ws)
    try:
        while True:
            raw = await ws.receive_text()
            try:
                msg = json.loads(raw)
            except json.JSONDecodeError:
                continue

            msg_type = msg.get("type", "telemetry")
            if msg_type == "telemetry":
                now_ts = time.time()
                last_saved = hub.last_history_saved.get(device_id, 0.0)
                should_save = (now_ts - last_saved) >= SENSOR_LOG_INTERVAL_SEC
                if should_save:
                    hub.last_history_saved[device_id] = now_ts

                relays = msg.get("relays", {})
                state = db.update_telemetry(
                    device_id=device_id,
                    temp=float(msg.get("temp", 0.0)),
                    hum=float(msg.get("hum", 0.0)),
                    soil_raw=int(msg.get("soil_raw", 0)),
                    soil_pct=int(msg.get("soil_pct", 0)),
                    pump=bool(relays.get("pump", False)),
                    fan=bool(relays.get("fan", False)),
                    led=bool(relays.get("led", False)),
                    mode=str(msg.get("mode", "AUTO")),
                    save_history=should_save,
                )
                await hub.broadcast_clients(
                    {
                        "type": "telemetry",
                        "data": state,
                        "saved_history": should_save,
                    }
                )
            elif msg_type == "ack":
                await hub.broadcast_clients({"type": "ack", "data": msg})
    except WebSocketDisconnect:
        await hub.disconnect_esp32(device_id, ws)
    except Exception:
        await hub.disconnect_esp32(device_id, ws)


# ==================== GOOGLE SMART HOME (CLOUD-TO-CLOUD CHO GEMINI) ====================
def _b64u_encode(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def _b64u_decode(text: str) -> bytes:
    pad = "=" * (-len(text) % 4)
    return base64.urlsafe_b64decode((text + pad).encode("ascii"))


def _sign_smarthome_token(kind: str, sub: str, ttl_sec: int) -> str:
    payload = {"k": kind, "s": sub, "exp": int(time.time()) + ttl_sec}
    encoded = _b64u_encode(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    sig = hmac.new(
        SMART_HOME_TOKEN_SECRET.encode("utf-8"),
        encoded.encode("ascii"),
        hashlib.sha256,
    ).digest()
    return f"{encoded}.{_b64u_encode(sig)}"


def _verify_smarthome_token(token: str, expected_kind: str) -> Optional[Dict[str, Any]]:
    try:
        encoded, sig_b64 = token.strip().split(".", 1)
        expected_sig = hmac.new(
            SMART_HOME_TOKEN_SECRET.encode("utf-8"),
            encoded.encode("ascii"),
            hashlib.sha256,
        ).digest()
        if not hmac.compare_digest(_b64u_encode(expected_sig), sig_b64):
            return None
        payload = json.loads(_b64u_decode(encoded).decode("utf-8"))
        if payload.get("k") != expected_kind:
            return None
        if int(payload.get("exp", 0)) < int(time.time()):
            return None
        return payload
    except Exception:
        return None


def _is_allowed_google_redirect(uri: str) -> bool:
    return uri.startswith("https://oauth-redirect.googleusercontent.com/r/") or uri.startswith(
        "https://oauth-redirect-sandbox.googleusercontent.com/r/"
    ) or uri.startswith(f"{PUBLIC_DOMAIN.rstrip('/')}/")


def _smarthome_device_id(suffix: str) -> str:
    return f"{DEFAULT_DEVICE_ID}_{suffix}"


def _build_smarthome_sync_devices() -> List[Dict[str, Any]]:
    device_info = {
        "manufacturer": "HUST SoICT Smart Garden IoT",
        "model": "ESP32-SmartGarden-v1",
        "hwVersion": "1.0",
        "swVersion": "1.0.2",
    }
    return [
        {
            "id": _smarthome_device_id("led"),
            "type": "action.devices.types.LIGHT",
            "traits": ["action.devices.traits.OnOff"],
            "name": {
                "defaultNames": ["Đèn LED quang hợp"],
                "name": "Đèn vườn",
                "nicknames": ["Đèn vườn", "Đèn quang hợp", "Đèn LED vườn", "Garden Light"],
            },
            "willReportState": False,
            "roomHint": "Vườn thông minh",
            "deviceInfo": device_info,
        },
        {
            "id": _smarthome_device_id("fan"),
            "type": "action.devices.types.FAN",
            "traits": ["action.devices.traits.OnOff"],
            "name": {
                "defaultNames": ["Quạt tản nhiệt vườn"],
                "name": "Quạt vườn",
                "nicknames": ["Quạt vườn", "Quạt tản nhiệt", "Garden Fan"],
            },
            "willReportState": False,
            "roomHint": "Vườn thông minh",
            "deviceInfo": device_info,
        },
        {
            "id": _smarthome_device_id("pump"),
            "type": "action.devices.types.SWITCH",
            "traits": ["action.devices.traits.OnOff"],
            "name": {
                "defaultNames": ["Máy bơm nước vườn"],
                "name": "Máy bơm",
                "nicknames": ["Máy bơm", "Máy bơm vườn", "Bơm nước", "Tưới cây", "Garden Pump"],
            },
            "willReportState": False,
            "roomHint": "Vườn thông minh",
            "deviceInfo": device_info,
        },
        {
            "id": _smarthome_device_id("auto"),
            "type": "action.devices.types.SWITCH",
            "traits": ["action.devices.traits.OnOff"],
            "name": {
                "defaultNames": ["Chế độ tự động vườn"],
                "name": "Chế độ tự động",
                "nicknames": ["Chế độ tự động", "Tự động vườn", "Garden Auto"],
            },
            "willReportState": False,
            "roomHint": "Vườn thông minh",
            "deviceInfo": device_info,
        },
        {
            "id": _smarthome_device_id("sensor"),
            "type": "action.devices.types.SENSOR",
            "traits": [
                "action.devices.traits.TemperatureControl",
                "action.devices.traits.HumiditySetting",
            ],
            "attributes": {
                "temperatureRange": {"minThresholdCelsius": 0, "maxThresholdCelsius": 60},
                "temperatureUnitForUX": "C",
                "queryOnlyTemperatureControl": True,
                "queryOnlyHumiditySetting": True,
            },
            "name": {
                "defaultNames": ["Cảm biến Vườn Thông Minh"],
                "name": "Cảm biến vườn",
                "nicknames": ["Cảm biến vườn", "Vườn thông minh", "Garden Sensor"],
            },
            "willReportState": False,
            "roomHint": "Vườn thông minh",
            "deviceInfo": device_info,
        },
    ]


@app.get("/smarthome/oauth/authorize", response_class=HTMLResponse)
async def smarthome_oauth_authorize_get(
    client_id: str = Query(default=""),
    redirect_uri: str = Query(default=""),
    state: str = Query(default=""),
    response_type: str = Query(default="code"),
) -> HTMLResponse:
    client_id = client_id.strip()
    redirect_uri = redirect_uri.strip()
    if client_id != SMART_HOME_CLIENT_ID:
        raise HTTPException(status_code=400, detail="client_id không hợp lệ.")
    if not _is_allowed_google_redirect(redirect_uri):
        raise HTTPException(status_code=400, detail="redirect_uri không được phép.")
    if response_type != "code":
        raise HTTPException(status_code=400, detail="Chỉ hỗ trợ response_type=code.")

    esc_cid = html_lib.escape(client_id, quote=True)
    esc_redir = html_lib.escape(redirect_uri, quote=True)
    esc_state = html_lib.escape(state, quote=True)
    page = f"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Liên kết Vườn Thông Minh với Google Home</title>
  <style>
    body {{
      margin: 0; padding: 24px; min-height: 100vh;
      display: flex; align-items: center; justify-content: center;
      background: #0f172a; color: #e2e8f0;
      font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
    }}
    .card {{
      width: 100%; max-width: 420px; background: #1e293b;
      border: 1px solid #334155; border-radius: 16px; padding: 24px;
      box-sizing: border-box;
    }}
    h1 {{ font-size: 20px; margin: 0 0 8px; color: #34d399; text-align: center; }}
    p {{ font-size: 14px; color: #94a3b8; line-height: 1.5; text-align: center; }}
    ul {{ font-size: 14px; color: #cbd5e1; padding-left: 20px; line-height: 1.8; }}
    button {{
      width: 100%; padding: 14px; border: none; border-radius: 10px;
      background: #10b981; color: #ffffff; font-weight: 700; font-size: 15px;
      cursor: pointer; margin-top: 12px;
    }}
  </style>
</head>
<body>
  <div class="card">
    <h1>🌿 Vườn Thông Minh IoT</h1>
    <p>Cho phép <strong>Google Home &amp; Gemini</strong> điều khiển các thiết bị trong vườn của bạn:</p>
    <ul>
      <li>💡 Đèn vườn (Đèn LED quang hợp)</li>
      <li>🌀 Quạt vườn (Quạt tản nhiệt)</li>
      <li>💦 Máy bơm (Tưới cây tự động {SMART_HOME_PUMP_DURATION_SEC}s)</li>
      <li>⚙️ Chế độ tự động (AUTO / MANUAL)</li>
      <li>🌡️ Cảm biến vườn (Nhiệt độ &amp; Độ ẩm)</li>
    </ul>
    <form method="POST" action="/smarthome/oauth/authorize">
      <input type="hidden" name="client_id" value="{esc_cid}" />
      <input type="hidden" name="redirect_uri" value="{esc_redir}" />
      <input type="hidden" name="state" value="{esc_state}" />
      <button type="submit">✅ Xác nhận liên kết Google Home</button>
    </form>
  </div>
</body>
</html>"""
    return HTMLResponse(content=page)


@app.post("/smarthome/oauth/authorize")
async def smarthome_oauth_authorize_post(request: Request) -> RedirectResponse:
    raw_body = (await request.body()).decode("utf-8", errors="ignore")
    form = {k: v[0] for k, v in parse_qs(raw_body, keep_blank_values=True).items()}
    client_id = form.get("client_id", "").strip()
    redirect_uri = form.get("redirect_uri", "").strip()
    state = form.get("state", "")

    if client_id != SMART_HOME_CLIENT_ID:
        raise HTTPException(status_code=400, detail="client_id không hợp lệ.")
    if not _is_allowed_google_redirect(redirect_uri):
        raise HTTPException(status_code=400, detail="redirect_uri không được phép.")

    auth_code = _sign_smarthome_token("code", "smartgarden_user_01", ttl_sec=600)
    sep = "&" if "?" in redirect_uri else "?"
    target = f"{redirect_uri}{sep}{urlencode({'code': auth_code, 'state': state})}"
    return RedirectResponse(url=target, status_code=302)


@app.post("/smarthome/oauth/token")
async def smarthome_oauth_token(request: Request) -> JSONResponse:
    content_type = (request.headers.get("content-type") or "").lower()
    raw_body = (await request.body()).decode("utf-8", errors="ignore")
    if "application/json" in content_type:
        try:
            params: Dict[str, Any] = json.loads(raw_body or "{}")
        except Exception:
            params = {}
    else:
        params = {k: v[0] for k, v in parse_qs(raw_body, keep_blank_values=True).items()}

    client_id = str(params.get("client_id", "")).strip()
    client_secret = str(params.get("client_secret", "")).strip()

    # Hỗ trợ cả HTTP Basic Auth (OAuth2 chuẩn Google)
    auth_header = request.headers.get("authorization", "")
    if auth_header.lower().startswith("basic ") and (not client_id or not client_secret):
        try:
            decoded = base64.b64decode(auth_header.split(" ", 1)[1].strip()).decode("utf-8")
            basic_id, basic_secret = decoded.split(":", 1)
            client_id = client_id or basic_id.strip()
            client_secret = client_secret or basic_secret.strip()
        except Exception:
            pass

    if client_id != SMART_HOME_CLIENT_ID or client_secret != SMART_HOME_CLIENT_SECRET:
        return JSONResponse(status_code=400, content={"error": "invalid_client"})

    grant_type = str(params.get("grant_type", ""))
    if grant_type == "authorization_code":
        code = str(params.get("code", ""))
        verified = _verify_smarthome_token(code, "code")
        if not verified:
            return JSONResponse(status_code=400, content={"error": "invalid_grant"})
        sub = str(verified.get("s", "smartgarden_user_01"))
        access_token = _sign_smarthome_token("access", sub, ttl_sec=3600)
        refresh_token = _sign_smarthome_token("refresh", sub, ttl_sec=31536000)
        return JSONResponse(
            content={
                "token_type": "Bearer",
                "access_token": access_token,
                "refresh_token": refresh_token,
                "expires_in": 3600,
            }
        )

    if grant_type == "refresh_token":
        refresh_token = str(params.get("refresh_token", ""))
        verified = _verify_smarthome_token(refresh_token, "refresh")
        if not verified:
            return JSONResponse(status_code=400, content={"error": "invalid_grant"})
        sub = str(verified.get("s", "smartgarden_user_01"))
        access_token = _sign_smarthome_token("access", sub, ttl_sec=3600)
        return JSONResponse(
            content={
                "token_type": "Bearer",
                "access_token": access_token,
                "expires_in": 3600,
            }
        )

    return JSONResponse(status_code=400, content={"error": "unsupported_grant_type"})


@app.post("/smarthome/fulfillment")
async def smarthome_fulfillment(request: Request) -> JSONResponse:
    auth_header = request.headers.get("authorization", "")
    if not auth_header.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Thiếu Bearer token.")
    token = auth_header.split(" ", 1)[1].strip()
    verified = _verify_smarthome_token(token, "access")
    if not verified:
        raise HTTPException(status_code=401, detail="Access token không hợp lệ hoặc đã hết hạn.")

    body = await request.json()
    request_id = str(body.get("requestId", ""))
    inputs = body.get("inputs") or []
    if not inputs:
        return JSONResponse(content={"requestId": request_id, "payload": {}})

    intent = inputs[0].get("intent", "")
    user_id = str(verified.get("s", "smartgarden_user_01"))

    if intent == "action.devices.SYNC":
        return JSONResponse(
            content={
                "requestId": request_id,
                "payload": {
                    "agentUserId": user_id,
                    "devices": _build_smarthome_sync_devices(),
                },
            }
        )

    if intent == "action.devices.QUERY":
        state = db.get_device_state(DEFAULT_DEVICE_ID)
        relays = state.get("relays", {})
        mode = state.get("mode", "AUTO")
        req_devices = (inputs[0].get("payload") or {}).get("devices") or []
        devices_out: Dict[str, Any] = {}
        for dev in req_devices:
            dev_id = str(dev.get("id", ""))
            if dev_id == _smarthome_device_id("led"):
                devices_out[dev_id] = {"online": True, "status": "SUCCESS", "on": bool(relays.get("led"))}
            elif dev_id == _smarthome_device_id("fan"):
                devices_out[dev_id] = {"online": True, "status": "SUCCESS", "on": bool(relays.get("fan"))}
            elif dev_id == _smarthome_device_id("pump"):
                devices_out[dev_id] = {"online": True, "status": "SUCCESS", "on": bool(relays.get("pump"))}
            elif dev_id == _smarthome_device_id("auto"):
                devices_out[dev_id] = {"online": True, "status": "SUCCESS", "on": mode == "AUTO"}
            elif dev_id == _smarthome_device_id("sensor"):
                devices_out[dev_id] = {
                    "online": True,
                    "status": "SUCCESS",
                    "temperatureAmbientCelsius": round(float(state.get("temp", 0.0)), 1),
                    "humidityAmbientPercent": int(round(float(state.get("hum", 0.0)))),
                }
            else:
                devices_out[dev_id] = {"online": False, "status": "ERROR", "errorCode": "deviceNotFound"}
        return JSONResponse(content={"requestId": request_id, "payload": {"devices": devices_out}})

    if intent == "action.devices.EXECUTE":
        commands = (inputs[0].get("payload") or {}).get("commands") or []
        results: List[Dict[str, Any]] = []
        for cmd in commands:
            target_ids = [str(d.get("id", "")) for d in (cmd.get("devices") or [])]
            executions = cmd.get("execution") or []
            for exe in executions:
                exe_cmd = exe.get("command", "")
                exe_params = exe.get("params") or {}
                if exe_cmd != "action.devices.commands.OnOff":
                    results.append(
                        {
                            "ids": target_ids,
                            "status": "ERROR",
                            "errorCode": "functionNotSupported",
                        }
                    )
                    continue

                on_val = bool(exe_params.get("on", False))
                req_kwargs: Dict[str, Any] = {
                    "device_id": DEFAULT_DEVICE_ID,
                    "source": "google_home_gemini",
                }
                ok_ids: List[str] = []
                unknown_ids: List[str] = []
                for dev_id in target_ids:
                    if dev_id == _smarthome_device_id("led"):
                        req_kwargs["led"] = on_val
                        ok_ids.append(dev_id)
                    elif dev_id == _smarthome_device_id("fan"):
                        req_kwargs["fan"] = on_val
                        ok_ids.append(dev_id)
                    elif dev_id == _smarthome_device_id("pump"):
                        req_kwargs["pump"] = on_val
                        if on_val and SMART_HOME_PUMP_DURATION_SEC > 0:
                            req_kwargs["duration_s"] = SMART_HOME_PUMP_DURATION_SEC
                        ok_ids.append(dev_id)
                    elif dev_id == _smarthome_device_id("auto"):
                        req_kwargs["mode"] = "AUTO" if on_val else "MANUAL"
                        ok_ids.append(dev_id)
                    else:
                        unknown_ids.append(dev_id)

                if ok_ids:
                    await api_control(ControlRequest(**req_kwargs))
                    results.append(
                        {
                            "ids": ok_ids,
                            "status": "SUCCESS",
                            "states": {"on": on_val, "online": True},
                        }
                    )
                if unknown_ids:
                    results.append(
                        {
                            "ids": unknown_ids,
                            "status": "ERROR",
                            "errorCode": "deviceNotFound",
                        }
                    )
        return JSONResponse(content={"requestId": request_id, "payload": {"commands": results}})

    if intent == "action.devices.DISCONNECT":
        return JSONResponse(content={})

    return JSONResponse(content={"requestId": request_id, "payload": {}})


# ==================== WEBSOCKET CHO WEB & MOBILE APP ====================
@app.websocket("/ws/client")
async def ws_client(ws: WebSocket) -> None:
    await hub.connect_client(ws)
    try:
        while True:
            # Giữ kết nối sống (client có thể gửi ping)
            text = await ws.receive_text()
            if text == "ping":
                await ws.send_text("pong")
    except WebSocketDisconnect:
        hub.disconnect_client(ws)
    except Exception:
        hub.disconnect_client(ws)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host=SERVER_HOST, port=SERVER_PORT, reload=False)
