import asyncio
import json
import os
import time
from typing import Any, Dict, List, Literal, Optional, Set

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

import database as db

load_dotenv()

SERVER_HOST = os.getenv("SERVER_HOST", "0.0.0.0")
SERVER_PORT = int(os.getenv("SERVER_PORT", "8910"))
DEFAULT_DEVICE_ID = os.getenv("DEVICE_ID", "garden_01")
DEVICE_TOKEN = os.getenv("DEVICE_TOKEN", "smartgarden_secret_2026")
PUBLIC_DOMAIN = os.getenv("PUBLIC_DOMAIN", "https://iot.mlem.food")
SENSOR_LOG_INTERVAL_SEC = int(os.getenv("SENSOR_LOG_INTERVAL_SEC", "10"))
ANDROID_APP_PACKAGE = os.getenv("ANDROID_APP_PACKAGE", "com.iot.smartgarden.smart_garden_app")
ANDROID_APP_SHA256 = os.getenv(
    "ANDROID_APP_SHA256",
    "39:D5:0C:44:78:8F:8C:FF:D9:DF:9B:9F:69:24:7B:20:93:56:5D:4E:78:7F:97:69:FD:68:FC:F1:08:E3:75:55",
)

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
            "relation": ["delegate_permission/common.handle_all_urls"],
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
