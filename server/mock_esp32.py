"""
Script giả lập ESP32 kết nối tới Smart Garden Server (cổng 8910) qua WebSocket.
Dùng để test toàn bộ Server, Web Dashboard (iot.mlem.food) và App điện thoại
khi chưa cắm mạch phần cứng thật.
"""
import asyncio
import json
import os
import random
import time

import websockets
from dotenv import load_dotenv

load_dotenv()

WS_URL = os.getenv(
    "MOCK_WS_URL",
    f"ws://127.0.0.1:{os.getenv('SERVER_PORT', '8910')}/ws/esp32"
    f"?device_id={os.getenv('DEVICE_ID', 'garden_01')}"
    f"&token={os.getenv('DEVICE_TOKEN', 'smartgarden_secret_2026')}",
)


async def run_mock_esp32() -> None:
    temp = 28.5
    hum = 65.0
    soil_pct = 45
    relays = {"pump": False, "fan": False, "led": False}
    mode = "AUTO"
    thresholds = {"soil_dry_pct": 35, "soil_wet_pct": 65, "temp_high_c": 32.0, "temp_low_c": 29.0}
    start_time = time.time()

    while True:
        try:
            print(f"[MockESP32] Dang ket noi toi {WS_URL} ...")
            async with websockets.connect(WS_URL) as ws:
                print("[MockESP32] Ket noi WebSocket thanh cong!")

                async def receiver() -> None:
                    nonlocal mode, thresholds, relays
                    async for raw in ws:
                        msg = json.loads(raw)
                        print(f"[MockESP32] <- Nhan lenh tu Server: {msg}")
                        if msg.get("type") == "command":
                            p = msg.get("payload", {})
                            if "mode" in p:
                                mode = p["mode"]
                            for k in ("pump", "fan", "led"):
                                if k in p:
                                    relays[k] = bool(p[k])
                            await ws.send(json.dumps({"type": "ack", "cmd_id": msg.get("cmd_id"), "ok": True}))
                        elif msg.get("type") == "config":
                            if "mode" in msg:
                                mode = msg["mode"]
                            if "thresholds" in msg:
                                thresholds.update(msg["thresholds"])

                async def sender() -> None:
                    nonlocal temp, hum, soil_pct, relays
                    while True:
                        # Mô phỏng biến thiên môi trường tự nhiên
                        if relays["pump"]:
                            soil_pct = min(100, soil_pct + 6)
                        else:
                            soil_pct = max(10, soil_pct - random.choice([0, 1, 1]))

                        if relays["fan"]:
                            temp = max(24.0, round(temp - 0.4, 1))
                        else:
                            temp = min(38.0, round(temp + random.uniform(-0.2, 0.4), 1))

                        hum = max(40.0, min(95.0, round(hum + random.uniform(-0.8, 0.8), 1)))

                        # Logic AUTO tại chỗ (giống firmware ESP32 thật)
                        if mode == "AUTO":
                            if soil_pct < thresholds["soil_dry_pct"]:
                                relays["pump"] = True
                            elif soil_pct >= thresholds["soil_wet_pct"]:
                                relays["pump"] = False

                            if temp > thresholds["temp_high_c"]:
                                relays["fan"] = True
                            elif temp <= thresholds["temp_low_c"]:
                                relays["fan"] = False

                        soil_raw = int(4095 - (soil_pct / 100.0) * 2600)
                        telemetry = {
                            "type": "telemetry",
                            "device_id": "garden_01",
                            "temp": temp,
                            "hum": hum,
                            "soil_raw": soil_raw,
                            "soil_pct": soil_pct,
                            "relays": relays,
                            "mode": mode,
                            "uptime_s": int(time.time() - start_time),
                        }
                        await ws.send(json.dumps(telemetry))
                        print(
                            f"[MockESP32] -> Temp={temp}C Hum={hum}% Soil={soil_pct}% "
                            f"| Mode={mode} | Pump={relays['pump']} Fan={relays['fan']} LED={relays['led']}"
                        )
                        await asyncio.sleep(2)

                await asyncio.gather(receiver(), sender())
        except Exception as e:
            print(f"[MockESP32] Mat ket noi ({e}), thu lai sau 3 giay...")
            await asyncio.sleep(3)


if __name__ == "__main__":
    asyncio.run(run_mock_esp32())
