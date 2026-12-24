# 🌿 Smart Garden IoT — Bài Tập Lớn IoT Ứng Dụng

Hệ thống **Vườn Thông Minh IoT** hoàn chỉnh gồm phần cứng **ESP32 NodeMCU-32S**, **Server FastAPI + Web Dashboard** (chạy cổng riêng `8910` qua Cloudflare Tunnel `https://iot.mlem.food`), **tích hợp Google Smart Home Cloud-to-cloud cho Trợ lý ảo Gemini** và **Ứng dụng Android Flutter** hỗ trợ **Verified Android App Links** & **Google Shortcuts**.

## Cấu trúc thư mục

- **`firmware/`**:
  - `smart_garden_esp32.ino` — Firmware ESP32 (DHT11, cảm biến ẩm đất ADC1, 2 màn OLED 128×64 SSD1306 trên 2 bus I2C độc lập, Relay 4 kênh cho Bơm & Quạt, cụm 2 LED quang hợp, chế độ `AUTO/MANUAL`, Wi-Fi Scan + Captive Portal `SmartGarden_Setup` + lưu Flash NVS).
  - `SoDo_DauNoi_ESP32_SmartGarden.png` — Sơ đồ đấu nối phần cứng chi tiết.
  - `README_WIRING.md` — Bảng nối chân & danh sách thư viện Arduino.
  - `upload_esp32.ps1` — Script 1-click biên dịch, nạp code và mở Serial Monitor.
- **`server/`**:
  - `main.py` & `database.py` — Backend FastAPI + WebSocket (`/ws/esp32`, `/ws/client`) + SQLite DB trên cổng `8910`, tích hợp **Google Smart Home Cloud-to-cloud** (`/smarthome/oauth/authorize`, `/smarthome/oauth/token`, `/smarthome/fulfillment` cho `SYNC`/`QUERY`/`EXECUTE`/`DISCONNECT`), Digital Asset Links (`/.well-known/assetlinks.json`) và trang chuyển hướng `/control`.
  - `static/index.html` — Web Dashboard realtime (hiển thị cảm biến, điều khiển thiết bị, biểu đồ Chart.js, cài đặt ngưỡng `AUTO`, tải APK).
  - `mock_esp32.py` — Script giả lập ESP32 để kiểm thử Web & App.
  - `run_server.ps1`, `cloudflare_iot_mlem_food.yml`, `HUONG_DAN_CHAY_SERVER_192.168.1.146.md` — Khởi chạy nhanh & triển khai Ubuntu + Cloudflare Tunnel.
- **`mobile_app/`**:
  - Ứng dụng Flutter Android (`com.iot.smartgarden.smart_garden_app`, v1.0.2+3) kết nối realtime tới `https://iot.mlem.food`, hỗ trợ **Verified Android App Links** (`https://iot.mlem.food/control?...`), Deep Link `smartgarden://control?...`, 8 lối tắt động `androidx.core:core-google-shortcuts` và cấu hình ký phát hành Google Play Console (`.aab`/`.apk`).
- **`gemini_assistant/`**:
  - `HUONG_DAN_GOOGLE_HOME_GEMINI.md` — Hướng dẫn liên kết **Google Home Cloud-to-cloud** để gọi Gemini từ bên ngoài tự động bật/tắt 5 thiết bị vườn.
  - `SKILL_quan_ly_vuon_thong_minh.md` — Cấu hình Skill `quản-lý-vườn-thông-minh` trên Gemini (ưu tiên công cụ `@Google Home`).
  - `HUONG_DAN_GEMINI_ASSISTANT.md`, `HUONG_DAN_PLAY_CONSOLE_INTERNAL_TESTING.md`, `gemini_assistant_config.json`, `openapi_gemini.yaml` — Tài liệu tích hợp Gemini, Play Console Internal Testing và đặc tả Function Calling / OpenAPI 3.0.3.
- **`share/`**:
  - `VuonThongMinh_IoT.aab` & `VuonThongMinh_IoT.apk` — Bộ cài phát hành đã ký bằng khóa upload release.
- **`bao_cao_latex/`**:
  - Mã nguồn báo cáo LaTeX hoàn chỉnh (`main.tex`, `chapters/`, `images/`, `build_pdf.ps1`) và bản xuất `main.pdf`.
