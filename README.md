# 🌿 Smart Garden IoT — Bài Tập Lớn IoT Ứng Dụng

Hệ thống **Vườn Thông Minh IoT** hoàn chỉnh gồm phần cứng **ESP32 NodeMCU-32S**, **Server FastAPI + Web Dashboard** (chạy cổng riêng `8910` qua Cloudflare Tunnel `https://iot.mlem.food`), và **Ứng dụng Android Flutter** tích hợp **Deep Link cho Trợ lý Gemini**.

## Cấu trúc thư mục

- **`firmware/`**:
  - `smart_garden_esp32.ino` — Firmware ESP32 (DHT11, cảm biến ẩm đất ADC1, 2 màn OLED 128×64 SSD1306 trên 2 bus I2C độc lập, Relay 4 kênh cho Bơm & Quạt, cụm 2 LED quang hợp, chế độ `AUTO/MANUAL`, Wi-Fi Scan + Captive Portal `SmartGarden_Setup` + lưu Flash NVS).
  - `SoDo_DauNoi_ESP32_SmartGarden.png` — Sơ đồ đấu nối phần cứng chi tiết.
  - `README_WIRING.md` — Bảng nối chân & danh sách thư viện Arduino.
  - `upload_esp32.ps1` — Script 1-click biên dịch, nạp code và mở Serial Monitor.
- **`server/`**:
  - `main.py` & `database.py` — Backend FastAPI + WebSocket (`/ws/esp32`, `/ws/client`) + SQLite DB trên cổng `8910`.
  - `static/index.html` — Web Dashboard realtime (hiển thị cảm biến, điều khiển thiết bị, biểu đồ Chart.js, cài đặt ngưỡng `AUTO`, tải APK).
  - `mock_esp32.py` — Script giả lập ESP32 để kiểm thử Web & App.
  - `run_server.ps1` & `cloudflare_iot_mlem_food.yml` — Khởi chạy nhanh & cấu hình Cloudflare Tunnel.
- **`mobile_app/`**:
  - Ứng dụng Flutter Android kết nối realtime tới `https://iot.mlem.food`, cấu hình sẵn Deep Link `smartgarden://control?...` và `shortcuts.xml` cho Gemini / Google Assistant Routine.
