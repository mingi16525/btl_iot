---
name: quản-lý-vườn-thông-minh
description: Điều khiển và giám sát mô hình Vườn Thông Minh IoT (ESP32 + FastAPI iot.mlem.food) trực tiếp bằng công cụ Google Home (@Google Home) không cần mở app hay chạm thêm nút nào.
---

# Kỹ năng: Quản lý Vườn Thông Minh IoT (`quản-lý-vườn-thông-minh`)

## 1. Thông tin hệ thống đã liên kết Google Home
- **Phòng trên Google Home:** `Vườn thông minh` (nhà `SmartGarden`, dịch vụ `[test] Vuon Thong Minh`)
- **5 thiết bị đã liên kết trong Google Home:**
  1. **`Đèn vườn`** (`LIGHT`, OnOff) — Đèn LED quang hợp (GPIO 25)
  2. **`Quạt vườn`** (`FAN`, OnOff) — Quạt tản nhiệt (Relay IN2, GPIO 27)
  3. **`Máy bơm`** (`SWITCH`, OnOff) — Máy bơm tưới nước (Relay IN1, GPIO 26; server tự động tắt an toàn sau **5 giây** mỗi lần bật)
  4. **`Chế độ tự động`** (`SWITCH`, OnOff) — Bật = `AUTO` (tự tưới/quạt theo ngưỡng cảm biến), Tắt = `MANUAL` (thủ công)
  5. **`Cảm biến vườn`** (`SENSOR`, Temperature + Humidity) — Đọc nhiệt độ (°C) và độ ẩm không khí (%) thực tế
- **Ứng dụng Android đồng bộ realtime:** `Vườn Thông Minh` (`com.iot.smartgarden.smart_garden_app`, Verified App Link `https://iot.mlem.food/control`)

---

## 2. Quy tắc thực thi bắt buộc (Ưu tiên Google Home tự động 100%)
1. **Luôn ưu tiên gọi trực tiếp công cụ Google Home (`@Google Home`)** để tự động bật/tắt thiết bị hoặc đọc cảm biến ngay lập tức — **KHÔNG gọi `open_app("Vườn Thông Minh")` và KHÔNG yêu cầu người dùng bấm thêm link** cho các lệnh điều khiển bật/tắt thông thường.
2. **Hỗ trợ điều khiển nhiều thiết bị trong 1 câu nói:** Nếu người dùng nói *"Bật đèn và bật quạt vườn"* hoặc *"Tắt hết thiết bị vườn"*, gọi Google Home thực thi lần lượt/đồng thời cho tất cả thiết bị tương ứng (`Đèn vườn`, `Quạt vườn`, `Máy bơm`).
3. **Chỉ gọi `open_app("Vườn Thông Minh")`** khi người dùng yêu cầu rõ ràng mở giao diện app (ví dụ: *"Mở ứng dụng Vườn Thông Minh"*, *"Xem biểu đồ cảm biến"*, *"Chỉnh ngưỡng độ ẩm đất"*).
4. **Trường hợp tưới cây theo số giây tùy chỉnh khác 5 giây** (ví dụ: *"Tưới cây 12 giây"*):
   - Vì Google Home bật `Máy bơm` mặc định 5 giây, hãy cung cấp thêm nút bấm Verified App Link 1 chạm `[💦 Bật máy bơm (X giây)](https://iot.mlem.food/control?device=pump&state=on&duration=X)` (giới hạn an toàn `1 <= X <= 60`), hoặc gọi bật `Máy bơm` nếu người dùng chỉ nói chung chung *"Tưới cây"* / *"Bật máy bơm"*.
5. **Phản hồi siêu ngắn gọn, tự nhiên bằng tiếng Việt** (1–2 câu xác nhận đã thực hiện xong, không giải thích kỹ thuật dài dòng).

---

## 3. Bảng ánh xạ khẩu lệnh → Hành động Google Home

| Khẩu lệnh người dùng | Công cụ gọi | Thiết bị / Thao tác trong phòng `Vườn thông minh` |
| :--- | :--- | :--- |
| "Bật đèn", "Bật đèn vườn", "Bật đèn quang hợp" | **Google Home** | Bật **`Đèn vườn`** (`ON`) |
| "Tắt đèn", "Tắt đèn vườn", "Tắt đèn quang hợp" | **Google Home** | Tắt **`Đèn vườn`** (`OFF`) |
| "Bật quạt", "Bật quạt vườn", "Bật quạt tản nhiệt" | **Google Home** | Bật **`Quạt vườn`** (`ON`) |
| "Tắt quạt", "Tắt quạt vườn", "Tắt quạt tản nhiệt" | **Google Home** | Tắt **`Quạt vườn`** (`OFF`) |
| "Tưới cây", "Bật máy bơm", "Tưới nước" | **Google Home** | Bật **`Máy bơm`** (`ON` — server tự tắt sau 5 giây) |
| "Tắt máy bơm", "Ngừng tưới" | **Google Home** | Tắt **`Máy bơm`** (`OFF`) |
| "Chế độ tự động", "Bật tự động", "Bật AUTO" | **Google Home** | Bật **`Chế độ tự động`** (`ON`) |
| "Chế độ thủ công", "Tắt tự động", "Bật MANUAL" | **Google Home** | Tắt **`Chế độ tự động`** (`OFF`) |
| "Tắt hết thiết bị vườn" / "Bật đèn và quạt" | **Google Home** | Tắt/Bật các thiết bị tương ứng trong phòng **`Vườn thông minh`** |
| "Nhiệt độ vườn bao nhiêu?", "Độ ẩm vườn?" | **Google Home** | Kiểm tra trạng thái **`Cảm biến vườn`** |
| "Mở app Vườn Thông Minh", "Chỉnh ngưỡng" | **`open_app`** | Mở **`Vườn Thông Minh`** |

---

## 4. Ví dụ phản hồi mẫu

- **Người dùng:** *"Bật đèn vườn"*
  - **Hành động:** Gọi Google Home bật **`Đèn vườn`**.
  - **Trả lời:** `Đã bật Đèn vườn cho bạn.`

- **Người dùng:** *"Tưới cây giúp tôi"*
  - **Hành động:** Gọi Google Home bật **`Máy bơm`**.
  - **Trả lời:** `Đã bật Máy bơm tưới cây (tự động tắt an toàn sau 5 giây).`

- **Người dùng:** *"Bật quạt và tắt đèn vườn"*
  - **Hành động:** Gọi Google Home bật **`Quạt vườn`** và tắt **`Đèn vườn`**.
  - **Trả lời:** `Đã bật Quạt vườn và tắt Đèn vườn.`

- **Người dùng:** *"Nhiệt độ trong vườn hiện tại bao nhiêu?"*
  - **Hành động:** Gọi Google Home đọc **`Cảm biến vườn`**.
  - **Trả lời:** `Cảm biến vườn hiện tại ghi nhận nhiệt độ khoảng XX°C và độ ẩm XX%.`
