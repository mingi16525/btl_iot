# Hướng dẫn kết nối Vườn Thông Minh IoT vào Google Home & Gemini (Cloud-to-cloud)

Hướng dẫn này giúp bạn gọi **Gemini ở bất kỳ màn hình nào bên ngoài** và nói tự nhiên (*"Bật đèn vườn"*, *"Tắt đèn vườn"*, *"Bật quạt vườn"*, *"Bật máy bơm"*, *"Nhiệt độ cảm biến vườn bao nhiêu?"*) để **Gemini tự động điều khiển ESP32 thật thông qua Extension Google Home**, đồng thời App Flutter & Web Dashboard tự cập nhật trạng thái theo thời gian thực.

---

## 1. Thông số cấu hình đã mở sẵn trên Server `https://iot.mlem.food`

| Tham số trên Google Home Developer Console | Giá trị copy-paste |
| :--- | :--- |
| **Cloud fulfillment URL** | `https://iot.mlem.food/smarthome/fulfillment` |
| **OAuth Client ID** | `smartgarden-google-home` |
| **OAuth Client Secret** | `smartgarden_oauth_secret_2026` |
| **Authorization URL** | `https://iot.mlem.food/smarthome/oauth/authorize` |
| **Token URL** | `https://iot.mlem.food/smarthome/oauth/token` |

*(Các tham số này được cấu hình trong `server/.env`; khi bật **Máy bơm**, server tự động áp dụng hẹn giờ an toàn tắt sau **5 giây** theo `SMART_HOME_PUMP_DURATION_SEC=5`.)*

---

## 2. Bước 1 — Tạo Project Cloud-to-cloud trên Google Home Developer Console (chỉ mất ~3 phút)

1. Mở **[Google Home Developer Console](https://console.home.google.com/)** bằng **đúng tài khoản Gmail** đang đăng nhập trên điện thoại (`giangpc1652005@gmail.com`).
2. Nhấn **Create a project** → đặt tên (ví dụ `Smart Garden IoT`) → **Create project**.
3. Trong mục **Cloud-to-cloud**, nhấn **Add cloud-to-cloud integration** (hoặc **Develop → Cloud-to-cloud → Create integration**).
4. Điền thông tin ở phần **Setup & Configuration**:
   - **Integration name:** `Vuon Thong Minh`
   - **Device type:** chọn **Light**, **Fan**, **Switch**, **Sensor**
   - **App branding / Icon:** tải tạm logo bất kỳ (hoặc `mobile_app/android/app/src/main/res/mipmap-xxxhdpi/ic_launcher.png`)
   - **Cloud fulfillment URL:** `https://iot.mlem.food/smarthome/fulfillment`
5. Điền phần **Account linking (OAuth 2.0)**:
   - **OAuth Client ID:** `smartgarden-google-home`
   - **OAuth Client Secret:** `smartgarden_oauth_secret_2026`
   - **Authorization URL:** `https://iot.mlem.food/smarthome/oauth/authorize`
   - **Token URL:** `https://iot.mlem.food/smarthome/oauth/token`
   - Nhấn **Save** → **Test** (chuyển trạng thái sang **Ready for testing / Draft Test** — không cần gửi Google duyệt Production!).

---

## 3. Bước 2 — Liên kết vào ứng dụng Google Home trên điện thoại

1. Mở ứng dụng **Google Home** trên điện thoại Android (đăng nhập cùng Gmail trên).
2. Nhấn dấu **`+` (Thêm)** → **Thiết bị (Devices)** → **Hoạt động với Google (Works with Google Home)**.
3. Tìm mục **`[test] Vuon Thong Minh`** → chạm vào.
4. Trình duyệt mở trang **🌿 Vườn Thông Minh IoT** → nhấn **✅ Xác nhận liên kết Google Home**.
5. Ngay lập tức 5 thiết bị xuất hiện trong Google Home:
   - 💡 **Đèn vườn** (`garden_01_led`)
   - 🌀 **Quạt vườn** (`garden_01_fan`)
   - 💦 **Máy bơm** (`garden_01_pump` — tự tắt sau 5 giây)
   - ⚙️ **Chế độ tự động** (`garden_01_auto`)
   - 🌡️ **Cảm biến vườn** (`garden_01_sensor`)
6. Gán cả 5 thiết bị vào phòng **"Vườn thông minh"**.

---

## 4. Bước 3 — Bật Extension Google Home trong Gemini & Ra lệnh giọng nói

1. Mở ứng dụng **Gemini** → Ảnh đại diện → **Ứng dụng / Các ứng dụng đã kết nối (Apps / Extensions)** → bật **Google Home**.
2. Từ bất kỳ màn hình nào, gọi Gemini và nói:
   - **"Bật đèn vườn"** / **"Tắt đèn vườn"**
   - **"Bật quạt vườn"** / **"Tắt quạt vườn"**
   - **"Bật máy bơm"** *(tự bơm 5 giây rồi tắt)*
   - **"Bật chế độ tự động"** / **"Tắt chế độ tự động"**
   - **"Nhiệt độ cảm biến vườn là bao nhiêu?"**
3. Gemini sẽ **tự động thực thi ngay không cần chạm thêm nút nào**, ESP32 nhận lệnh tức thì và App Flutter cập nhật trạng thái realtime!
