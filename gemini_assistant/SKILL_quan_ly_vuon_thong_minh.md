---
name: quản-lý-vườn-thông-minh
description: Điều khiển và giám sát mô hình Vườn Thông Minh IoT (ESP32 + FastAPI iot.mlem.food + App Android Vườn Thông Minh). Tự động gọi open_app("Vườn Thông Minh") và cung cấp nút bấm Verified Android App Link (https://iot.mlem.food/control?...) 1 chạm.
---

# Kỹ năng: Quản lý Vườn Thông Minh IoT (`quản-lý-vườn-thông-minh`)

## 1. Thông tin hệ thống
- **Tên ứng dụng Android:** `Vườn Thông Minh`
- **Package Android:** `com.iot.smartgarden.smart_garden_app`
- **Tên miền Verified Android App Link:** `https://iot.mlem.food/control` (đã xác thực `autoVerify="true"` qua `https://iot.mlem.food/.well-known/assetlinks.json`)
- **App Actions (`shortcuts.xml`):** Đã khai báo `actions.intent.OPEN_APP_FEATURE` hỗ trợ tham số `feature` (`pump_on`, `pump_off`, `fan_on`, `fan_off`, `led_on`, `led_off`, `mode_auto`, `mode_manual` và câu tiếng Việt tự nhiên).
- **Thiết bị chấp hành (`garden_01`):**
  1. Máy bơm nước (`pump`) — Relay IN1 (GPIO 26)
  2. Quạt tản nhiệt (`fan`) — Relay IN2 (GPIO 27)
  3. Đèn LED quang hợp (`led`) — Cụm 2 LED trắng (GPIO 25)

---

## 2. Quy tắc thực thi bắt buộc (Chiến lược tối ưu trên Gemini Android)
1. **Không gọi `open_url` (tránh bị hệ thống chặn/chuyển nhầm sang Google Search).**
2. **Luôn tự động gọi `open_app("Vườn Thông Minh")`** ngay khi người dùng yêu cầu mở app hoặc điều khiển thiết bị vườn để bật sẵn giao diện ứng dụng lên màn hình.
3. **Luôn hiển thị nút bấm App Link HTTPS 1 chạm ngay trong câu trả lời** (định dạng Markdown link `[👉 Chạm để thực thi: ...](https://iot.mlem.food/control?...)`) tương ứng đúng lệnh người dùng yêu cầu theo Bảng mục 3.
4. **Không dùng scheme `smartgarden://` trong khung chat** (luôn dùng `https://iot.mlem.food/control?...` đã xác minh Android App Links để bấm 1 chạm nhảy thẳng vào app).
5. **Quy tắc an toàn cho máy bơm:**
   - Nếu người dùng nói **"bật máy bơm"** / **"tưới cây"** mà không nêu thời gian $\rightarrow$ **mặc định bắt buộc `duration=5`** (5 giây).
   - Nếu người dùng nêu rõ số giây `X` (ví dụ *"tưới cây 12 giây"*) $\rightarrow$ dùng `duration=X` trong khoảng an toàn `1 <= X <= 60` (vượt 60 tự giới hạn về `60`).
6. **Phản hồi ngắn gọn bằng tiếng Việt** (1–2 câu + 1 nút bấm App Link rõ ràng).

---

## 3. Bảng ánh xạ lệnh $\rightarrow$ Verified Android App Link & App Actions

| Khẩu lệnh người dùng | Tham số `feature` (App Actions) | Nút bấm App Link HTTPS (1 chạm) |
| :--- | :--- | :--- |
| "Bật máy bơm", "Tưới cây", "Tưới nước" | `pump_on` | `[💦 Bật máy bơm (5 giây)](https://iot.mlem.food/control?device=pump&state=on&duration=5)` |
| "Tưới cây X giây" (`1..60`) | `tưới cây X giây` | `[💦 Bật máy bơm (X giây)](https://iot.mlem.food/control?device=pump&state=on&duration=X)` |
| "Tắt máy bơm", "Ngừng tưới" | `pump_off` | `[🛑 Tắt máy bơm](https://iot.mlem.food/control?device=pump&state=off)` |
| "Bật quạt", "Bật quạt vườn" | `fan_on` | `[🌀 Bật quạt tản nhiệt](https://iot.mlem.food/control?device=fan&state=on)` |
| "Tắt quạt", "Tắt quạt vườn" | `fan_off` | `[🛑 Tắt quạt tản nhiệt](https://iot.mlem.food/control?device=fan&state=off)` |
| "Bật đèn", "Bật đèn quang hợp", "Bật LED" | `led_on` | `[💡 Bật đèn LED quang hợp](https://iot.mlem.food/control?device=led&state=on)` |
| "Tắt đèn", "Tắt đèn quang hợp", "Tắt LED" | `led_off` | `[🛑 Tắt đèn LED quang hợp](https://iot.mlem.food/control?device=led&state=off)` |
| "Chế độ tự động", "Bật AUTO" | `mode_auto` | `[⚙️ Chuyển chế độ AUTO](https://iot.mlem.food/control?mode=AUTO)` |
| "Chế độ thủ công", "Bật MANUAL" | `mode_manual` | `[🖐️ Chuyển chế độ MANUAL](https://iot.mlem.food/control?mode=MANUAL)` |
| "Mở Vườn Thông Minh", "Xem vườn" | *(Launcher)* | Chỉ cần gọi `open_app("Vườn Thông Minh")` + kèm link `[🌐 Mở Web Dashboard](https://iot.mlem.food/)` |

---

## 4. Ví dụ phản hồi mẫu

- **Người dùng:** *"Bật máy bơm"*
  - **Tool call:** `open_app("Vườn Thông Minh")`
  - **Trả lời:**
    > Đã mở ứng dụng **Vườn Thông Minh**. Chạm nhanh nút dưới để kích hoạt bơm 5 giây:
    > [💦 Bật máy bơm (5 giây)](https://iot.mlem.food/control?device=pump&state=on&duration=5)

- **Người dùng:** *"Tắt đèn vườn"*
  - **Tool call:** `open_app("Vườn Thông Minh")`
  - **Trả lời:**
    > Đã mở ứng dụng **Vườn Thông Minh**. Chạm nhanh nút dưới để tắt đèn LED quang hợp:
    > [🛑 Tắt đèn LED quang hợp](https://iot.mlem.food/control?device=led&state=off)
