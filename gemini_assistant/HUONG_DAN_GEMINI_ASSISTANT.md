# Cấu hình Gemini Assistant cho Smart Garden IoT

Thư mục này chứa bộ tài liệu và cấu hình kết nối **Trợ lý ảo Gemini** với hệ thống **Vườn Thông Minh IoT** (`https://iot.mlem.food` và App Android `com.iot.smartgarden.smart_garden_app`).

## 1. Danh sách file cấu hình & hướng dẫn
- **`HUONG_DAN_GOOGLE_HOME_GEMINI.md`** *(Khuyên dùng)*: Hướng dẫn kết nối **Google Smart Home (Cloud-to-cloud)** giữa server `https://iot.mlem.food` và ứng dụng **Google Home** để gọi **Gemini từ bất kỳ màn hình nào** tự động bật/tắt thiết bị ESP32 mà không cần mở app hay chạm thêm nút nào.
- **`SKILL_quan_ly_vuon_thong_minh.md`**: Nội dung Skill `quản-lý-vườn-thông-minh` trên Gemini (ưu tiên gọi công cụ `@Google Home` cho 5 thiết bị vườn, dùng App Link làm phương án dự phòng khi cần tưới theo số giây tùy chỉnh).
- **`HUONG_DAN_PLAY_CONSOLE_INTERNAL_TESTING.md`**: Hướng dẫn đẩy `.aab` lên Google Play Console Internal Testing và xác minh Digital Asset Links (`/.well-known/assetlinks.json`).
- **`gemini_assistant_config.json`** & **`openapi_gemini.yaml`**: Bộ đặc tả `system_instruction`, `functionDeclarations` chuẩn Gemini API Function Calling và OpenAPI 3.0.3 cho `https://iot.mlem.food`.

---

## 2. Cách 1 (Khuyên dùng — Tự động 100%) — Google Smart Home Cloud-to-cloud + Extension Google Home trên Gemini

Trên Android 16, ứng dụng Gemini không cho phép app bên thứ ba tự bấm UI hay gọi `open_url` ra domain tùy chỉnh, nhưng **hỗ trợ sẵn Extension Google Home**. Server `https://iot.mlem.food` đã mở sẵn bộ endpoint chuẩn Google Smart Home:
- **OAuth 2.0 Authorization URL:** `https://iot.mlem.food/smarthome/oauth/authorize`
- **OAuth 2.0 Token URL:** `https://iot.mlem.food/smarthome/oauth/token`
- **Cloud Fulfillment URL:** `https://iot.mlem.food/smarthome/fulfillment` (`SYNC`, `QUERY`, `EXECUTE`, `DISCONNECT`)

Sau khi liên kết dịch vụ `[test] Vuon Thong Minh` trong ứng dụng Google Home (chi tiết từng bước tại `HUONG_DAN_GOOGLE_HOME_GEMINI.md`), 5 thiết bị xuất hiện trong phòng **Vườn thông minh**:

| Thiết bị trên Google Home | Loại (`type`) | Khẩu lệnh tiếng Việt với Gemini |
| :--- | :--- | :--- |
| **`Đèn vườn`** (`garden_01_led`) | `LIGHT` (`OnOff`) | *"Bật đèn vườn"*, *"Tắt đèn vườn"* |
| **`Quạt vườn`** (`garden_01_fan`) | `FAN` (`OnOff`) | *"Bật quạt vườn"*, *"Tắt quạt vườn"* |
| **`Máy bơm`** (`garden_01_pump`) | `SWITCH` (`OnOff`) | *"Tưới cây"*, *"Bật máy bơm"* *(tự tắt sau 5s)*, *"Tắt máy bơm"* |
| **`Chế độ tự động`** (`garden_01_auto`) | `SWITCH` (`OnOff`) | *"Bật chế độ tự động"*, *"Tắt chế độ tự động"* |
| **`Cảm biến vườn`** (`garden_01_sensor`) | `SENSOR` (`Temp` + `Humidity`) | *"Nhiệt độ / Độ ẩm cảm biến vườn bao nhiêu?"* |

Khi Gemini thực thi lệnh qua Google Home, server `iot.mlem.food` gửi lệnh ngay xuống ESP32 (`source = "google_home_gemini"`) và đồng bộ trạng thái thời gian thực tới App Flutter & Web Dashboard qua WebSocket.

---

## 3. Cách 2 (Bổ trợ & Tùy biến số giây) — Verified Android App Links HTTPS & Google Shortcuts

Server `https://iot.mlem.food` cung cấp đồng thời:
- **`https://iot.mlem.food/.well-known/assetlinks.json`** — Tệp Digital Asset Links chứa đầy đủ mã SHA-256 của Google Play App Signing (`AD:17:...`, `50:92:...`, `22:09:...`), Upload Keystore (`57:B4:...`) và Debug Key (`39:D5:...`), đã xác minh `iot.mlem.food: verified` trên Android 16 và Google Play Console.
- **`https://iot.mlem.food/control?...`** — Trang chuyển hướng dự phòng sang `smartgarden://control?...` / `intent://`.
- **8 lối tắt động `androidx.core:core-google-shortcuts`** trong `MainActivity.kt` (`actions.intent.OPEN_APP_FEATURE`).

### Bảng ánh xạ URL (dùng khi cần tưới theo số giây tùy chỉnh hoặc mở từ trình duyệt/shortcut)

| Hành động | Verified Android App Link (HTTPS) |
| :--- | :--- |
| Tưới cây `X` giây (`1..60`) | `https://iot.mlem.food/control?device=pump&state=on&duration=5` |
| Tắt máy bơm | `https://iot.mlem.food/control?device=pump&state=off` |
| Bật / Tắt quạt | `https://iot.mlem.food/control?device=fan&state=on` / `off` |
| Bật / Tắt đèn LED | `https://iot.mlem.food/control?device=led&state=on` / `off` |
| Chế độ `AUTO` / `MANUAL` | `https://iot.mlem.food/control?mode=AUTO` / `MANUAL` |

---

## 4. Cách 3 — Dùng với Gemini API / Google AI Studio (Function Calling)

Khi tích hợp trợ lý AI bằng Python/JS với `google-genai` SDK hoặc Google AI Studio:
1. Nạp `system_instruction` và `tools` từ `gemini_assistant_config.json` (hoặc import `openapi_gemini.yaml`).
2. Khi Gemini trả về `function_call` (`get_garden_status`, `control_garden_device`, `update_garden_thresholds`, `get_garden_history`), tra cứu `endpoint_bindings[name]` để gọi thẳng HTTP tới `https://iot.mlem.food`.
