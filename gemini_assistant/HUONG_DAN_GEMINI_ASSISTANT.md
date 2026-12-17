# Cấu hình Gemini Assistant cho Smart Garden IoT

Thư mục này chứa các file cấu hình để kết nối **Trợ lý ảo Gemini** với hệ thống **Vườn Thông Minh IoT** (`https://iot.mlem.food` và App Android `com.iot.smartgarden.smart_garden_app`).

## 1. Danh sách file cấu hình
- **`gemini_assistant_config.json`**: File cấu hình tổng hợp gồm `system_instruction`, `tools` (`functionDeclarations` chuẩn Gemini API Function Calling), `endpoint_bindings` (ánh xạ sang REST API của `server/main.py`) và `android_voice_routines` (danh sách câu lệnh giọng nói kèm **Verified Android App Link HTTPS** `https://iot.mlem.food/control?...` và Deep Link dự phòng `smartgarden://control?...`).
- **`openapi_gemini.yaml`**: Đặc tả OpenAPI 3.0.3 cho server `https://iot.mlem.food` (dùng khi import Tool/Action vào các nền tảng hỗ trợ OpenAPI).

---

## 2. Cách 1 (Khuyên dùng) — Verified Android App Links HTTPS cho Gemini (`open_url`)

Ứng dụng Gemini trên Android thường chặn tự động mở custom scheme (`smartgarden://...`), nhưng **cho phép `open_url` mở thẳng URL `https://...` đã xác thực (Android App Links)**.

Server `https://iot.mlem.food` đã cung cấp sẵn:
- **`https://iot.mlem.food/.well-known/assetlinks.json`** — Tệp xác thực Digital Asset Links khớp package `com.iot.smartgarden.smart_garden_app` và SHA-256 của khóa ký APK.
- **`https://iot.mlem.food/control?...`** — Trang chuyển hướng dự phòng sang `smartgarden://control?...` / `intent://` khi mở trên trình duyệt thường.

### Bảng ánh xạ URL cho Skill `quản-lý-vườn-thông-minh` / Gemini Routine

| Hành động | Khẩu lệnh gợi ý | Verified Android App Link (HTTPS) |
| :--- | :--- | :--- |
| Tưới cây 5 giây | `"Bật máy bơm"` / `"Tưới cây"` | `https://iot.mlem.food/control?device=pump&state=on&duration=5` |
| Tắt máy bơm | `"Tắt máy bơm"` / `"Ngừng tưới"` | `https://iot.mlem.food/control?device=pump&state=off` |
| Bật quạt | `"Bật quạt vườn"` / `"Bật quạt"` | `https://iot.mlem.food/control?device=fan&state=on` |
| Tắt quạt | `"Tắt quạt vườn"` / `"Tắt quạt"` | `https://iot.mlem.food/control?device=fan&state=off` |
| Bật đèn LED | `"Bật đèn vườn"` / `"Bật đèn"` | `https://iot.mlem.food/control?device=led&state=on` |
| Tắt đèn LED | `"Tắt đèn vườn"` / `"Tắt đèn"` | `https://iot.mlem.food/control?device=led&state=off` |
| Chế độ tự động | `"Chế độ tự động"` | `https://iot.mlem.food/control?mode=AUTO` |
| Chế độ thủ công | `"Chế độ thủ công"` | `https://iot.mlem.food/control?mode=MANUAL` |

### Các bước kích hoạt & kiểm tra trên điện thoại Android

1. **Khởi động Server `iot.mlem.food`** và kiểm tra `https://iot.mlem.food/.well-known/assetlinks.json` trả về JSON hợp lệ (HTTP 200).
2. **Cài bản APK mới** (`VuonThongMinh_IoT.apk` từ `/download/apk` hoặc `share/VuonThongMinh_IoT.apk`) khi điện thoại có kết nối Internet để Android tự xác thực `autoVerify="true"`.
3. **Kiểm tra trạng thái xác thực trên điện thoại:**
   - Vào **Cài đặt** → **Ứng dụng** → **Vườn Thông Minh** → **Mở theo mặc định (Open by default)** → xác nhận `iot.mlem.food` đã được tick chọn.
   - Hoặc kiểm tra nhanh qua ADB:
     ```powershell
     adb shell pm get-app-links com.iot.smartgarden.smart_garden_app
     adb shell am start -a android.intent.action.VIEW -d "https://iot.mlem.food/control?device=pump&state=on&duration=5"
     ```
4. **Cập nhật Skill `quản-lý-vườn-thông-minh` trên Gemini:** Yêu cầu Gemini cập nhật toàn bộ bảng ánh xạ trong skill sang các đường dẫn `https://iot.mlem.food/control?...` ở bảng trên để gọi `open_url` tự động mở app.

---

## 3. Cách 2 — Dùng với Gemini API / Google AI Studio (Function Calling)

Khi tích hợp trợ lý AI bằng Python/JS với `google-genai` SDK hoặc Google AI Studio:
1. Nạp `system_instruction` và `tools` từ `gemini_assistant_config.json`.
2. Khi Gemini trả về `function_call` (`get_garden_status`, `control_garden_device`, `update_garden_thresholds`, `get_garden_history`), tra cứu `endpoint_bindings[name]` để gọi thẳng HTTP tới `https://iot.mlem.food`.
