# Hướng dẫn đẩy App `.aab` lên Google Play Console (Internal Testing) & Kích hoạt Gemini / App Actions

Tài liệu hướng dẫn từng bước đưa ứng dụng **Vườn Thông Minh IoT** (`com.iot.smartgarden.smart_garden_app`) lên **Google Play Console — Thử nghiệm nội bộ (Internal Testing)** để hệ thống Google tự động lập chỉ mục **`shortcuts.xml` (Google Assistant App Actions)**, đồng thời giữ nguyên xác thực **Android App Links (`https://iot.mlem.food/control?...`)** khi dùng với trợ lý ảo **Gemini**.

---

## 1. File đã chuẩn bị sẵn trong dự án

| Thành phần | Đường dẫn | Ghi chú |
| :--- | :--- | :--- |
| **Gói phát hành `.aab`** | `share/VuonThongMinh_IoT.aab` | Dung lượng ~48,1 MB, đã ký bằng Upload Keystore riêng (`jar verified`). |
| **Khóa ký Upload Keystore** | `mobile_app/android/upload-keystore.jks` | **Bắt buộc sao lưu riêng** (đã bị `.gitignore` chặn đẩy lên GitHub). Mất file này sẽ không cập nhật được bản mới lên Play Console. |
| **Cấu hình khóa cục bộ** | `mobile_app/android/key.properties` | Chứa alias `upload` và đường dẫn keystore (đã được `.gitignore`). |
| **File Skill Gemini chính** | `gemini_assistant/SKILL_quan_ly_vuon_thong_minh.md` | Cấu hình Skill `quản-lý-vườn-thông-minh` gọi `open_app("Vườn Thông Minh")` + nút bấm App Link 1 chạm. |

> **Upload Key SHA-256 hiện tại:**
> `57:B4:29:B8:55:02:68:DE:A4:5C:45:A6:A7:29:82:2B:E9:38:D7:5F:0A:BF:FB:2F:2D:F9:47:F2:5A:25:19:05`

---

## 2. Bước 1 — Tạo ứng dụng và tải `.aab` lên Google Play Console (Internal Testing)

1. Đăng nhập **[Google Play Console](https://play.google.com/console/)** (tài khoản nhà phát triển Google Play).
2. Nếu chưa tạo ứng dụng:
   - Nhấn **Tạo ứng dụng (Create app)**.
   - **Tên ứng dụng:** `Vườn Thông Minh`
   - **Ngôn ngữ mặc định:** Tiếng Việt (`vi-VN`)
   - **Loại:** Ứng dụng (App) — Miễn phí (Free) $\rightarrow$ Xác nhận chính sách và nhấn **Tạo ứng dụng**.
3. Ở thanh menu bên trái, vào **Thử nghiệm và phát hành (Test and release)** $\rightarrow$ **Thử nghiệm (Testing)** $\rightarrow$ **Thử nghiệm nội bộ (Internal testing)**.
4. Nhấn **Tạo bản phát hành mới (Create new release)**:
   - Tại mục **Ký ứng dụng bằng Google Play (Play App Signing)**, chọn **Tiếp tục (Continue)** để Google quản lý khóa ký phân phối.
   - Tại mục **Gói ứng dụng (App bundles)**, kéo thả file **`share/VuonThongMinh_IoT.aab`**.
   - Đợi tải lên hoàn tất (hiển thị gói `com.iot.smartgarden.smart_garden_app`, phiên bản `1.0.0 (1)`).
   - Điền **Tên bản phát hành:** `1.0.0 (1)` và ghi chú ngắn (ví dụ: `Bản thử nghiệm nội bộ tích hợp App Actions & App Links`).
   - Nhấn **Tiếp theo (Next)** $\rightarrow$ **Lưu (Save)** $\rightarrow$ **Bắt đầu triển khai thử nghiệm nội bộ (Start rollout to Internal testing)**.
   *(Bản Internal Testing thường sẵn sàng chỉ sau **2–5 phút**, không cần chờ duyệt nhiều ngày như Production!)*

---

## 3. Bước 2 — Thêm tài khoản Tester và cài đặt từ Google Play Store

1. Trong trang **Thử nghiệm nội bộ (Internal testing)**, chuyển sang tab **Người thử nghiệm (Testers)**.
2. Tạo danh sách email mới (ví dụ: `Nhom IoT`), thêm **địa chỉ Gmail đang đăng nhập trên điện thoại Android** của bạn và các thành viên nhóm $\rightarrow$ nhấn **Lưu thay đổi (Save changes)**.
3. Cuộn xuống mục **Cách người thử nghiệm tham gia thử nghiệm (How testers join your test)** $\rightarrow$ nhấn **Sao chép đường liên kết (Copy link)** (dạng `https://play.google.com/apps/internaltest/...`).
4. **Trên điện thoại Android:**
   - **Gỡ bản APK sideload cũ** (nếu trước đó đã cài file `.apk` thủ công) để tránh xung đột chữ ký với Play Store.
   - Mở đường liên kết tham gia thử nghiệm trên Chrome $\rightarrow$ bấm **Chấp nhận lời mời (Accept invite)** $\rightarrow$ bấm **Tải xuống trên Google Play (Download it on Google Play)** $\rightarrow$ **Cài đặt**.

---

## 4. Bước 3 — Đồng bộ khóa Play App Signing SHA-256 lên Server `iot.mlem.food`

> **Tại sao bước này quan trọng?**
> Khi phát hành từ Play Store, Google sẽ ký lại APK bằng **Play App Signing key** riêng (khác với khóa debug và khóa upload). Bạn cần thêm mã SHA-256 của khóa này vào `/.well-known/assetlinks.json` để Android tự xác thực `iot.mlem.food`.

1. Trong **Google Play Console**, vào **Thử nghiệm và phát hành (Test and release)** $\rightarrow$ **Thiết lập (Setup)** $\rightarrow$ **Ký ứng dụng (App signing)**.
2. Tại mục **Chứng chỉ khóa ký ứng dụng (App signing key certificate)**, copy chuỗi **`SHA-256 certificate fingerprint`** (dạng `AA:BB:CC:...`).
3. SSH vào máy chủ Ubuntu `192.168.1.146` và nối thêm mã SHA-256 vừa copy (ngăn cách bởi dấu phẩy `,`) vào dòng `ANDROID_APP_SHA256` trong `~/smart_garden/server/.env`:
   ```bash
   ssh iotser@192.168.1.146
   nano ~/smart_garden/server/.env
   ```
   Ví dụ nội dung dòng `ANDROID_APP_SHA256`:
   ```env
   ANDROID_APP_SHA256=39:D5:0C:44:78:8F:8C:FF:D9:DF:9B:9F:69:24:7B:20:93:56:5D:4E:78:7F:97:69:FD:68:FC:F1:08:E3:75:55,57:B4:29:B8:55:02:68:DE:A4:5C:45:A6:A7:29:82:2B:E9:38:D7:5F:0A:BF:FB:2F:2D:F9:47:F2:5A:25:19:05,<DAN_MA_SHA256_PLAY_APP_SIGNING_VAO_DAY>
   ```
4. Lưu file (`Ctrl+O`, `Enter`, `Ctrl+X`) rồi khởi động lại dịch vụ:
   ```bash
   sudo systemctl restart smart-garden
   ```
5. Kiểm tra lại trên trình duyệt: mở **`https://iot.mlem.food/.well-known/assetlinks.json`** và xác nhận đã có đủ các mã SHA-256 mới.

---

## 5. Bước 4 — Kiểm tra App Actions (`shortcuts.xml`), App Links và Gemini trên điện thoại

### 5.1. Kiểm tra Lối tắt Google Assistant (App Actions)
1. Sau khi cài bản từ Play Store Internal Testing (đợi vài phút để Google đồng bộ chỉ mục):
   - Vào **Ứng dụng Google** $\rightarrow$ Ảnh đại diện $\rightarrow$ **Cài đặt (Settings)** $\rightarrow$ **Trợ lý Google (Google Assistant)** $\rightarrow$ **Lối tắt (Shortcuts)**.
   - Kiểm tra mục **Vườn Thông Minh**: sẽ xuất hiện các lối tắt đã khai báo trong `shortcuts.xml` (*Tưới cây 5 giây*, *Tắt máy bơm*, *Bật quạt vườn*, *Bật đèn quang hợp*, *Chế độ tự động*).
2. Hoặc nói trực tiếp: **"Hey Google, mở Tưới cây 5 giây trên Vườn Thông Minh"** (hoặc chạm dấu `+` bên cạnh lối tắt trong phần Shortcuts để gán câu nói ngắn như **"Tưới cây"**).

### 5.2. Kiểm tra Xác minh Android App Links (`iot.mlem.food`)
1. Trên điện thoại, **nhấn giữ biểu tượng Vườn Thông Minh** $\rightarrow$ **`ⓘ` (Thông tin ứng dụng)** $\rightarrow$ **Mở theo mặc định (Open by default)**.
2. Bật **Mở các liên kết được hỗ trợ** $\rightarrow$ kiểm tra **`iot.mlem.food`** đã được xác minh / tick chọn.

### 5.3. Cập nhật Skill trên Gemini
1. Mở file **`gemini_assistant/SKILL_quan_ly_vuon_thong_minh.md`**.
2. Dán toàn bộ nội dung vào Skill **`quản-lý-vườn-thông-minh`** trên Gemini.
3. Gọi Gemini nói **"Bật máy bơm"** $\rightarrow$ Gemini tự mở sẵn ứng dụng **Vườn Thông Minh** kèm nút bấm 1 chạm `[💦 Bật máy bơm (5 giây)](https://iot.mlem.food/control?device=pump&state=on&duration=5)`.

### 5.4. Lệnh kiểm tra nhanh qua USB (ADB — tùy chọn)
```powershell
# Kiểm tra App Actions (MainActivity.kt -> MethodChannel -> Flutter)
adb shell am start -n com.iot.smartgarden.smart_garden_app/.MainActivity --es feature pump_on

# Kiểm tra Verified Android App Link
adb shell pm get-app-links com.iot.smartgarden.smart_garden_app
adb shell am start -a android.intent.action.VIEW -d "https://iot.mlem.food/control?device=pump&state=on&duration=5"
```

---

## 6. Cách build bản cập nhật `.aab` mới cho các lần sau

Mỗi khi sửa code Flutter và muốn upload bản mới lên Google Play Console:

1. Mở `mobile_app/pubspec.yaml`, **tăng số sau dấu `+` (`versionCode`) lên 1** (bắt buộc vì Google Play không cho upload trùng `versionCode`):
   ```yaml
   version: 1.0.1+2
   ```
2. Chạy lệnh build `.aab`:
   ```powershell
   cd D:\2026.1\IoT\BTL\BTL_IoT\mobile_app
   flutter analyze
   flutter test
   flutter build appbundle --release
   Copy-Item build\app\outputs\bundle\release\app-release.aab ..\share\VuonThongMinh_IoT.aab -Force
   ```
3. Upload lại file `share/VuonThongMinh_IoT.aab` vào bản phát hành mới trên Internal Testing.

---

## 7. Xử lý nhanh sự cố thường gặp

| Sự cố | Nguyên nhân | Cách khắc phục |
| :--- | :--- | :--- |
| Play Console báo **"Version code 1 has already been used"** | Chưa tăng số build sau dấu `+` trong `pubspec.yaml` | Đổi `version: 1.0.0+1` thành `1.0.1+2` rồi build lại `.aab`. |
| Cài bản từ Play Store báo xung đột / không cài được | Đang còn bản `.apk` ký bằng khóa `debug` trên điện thoại | Gỡ cài đặt hẳn bản cũ trên điện thoại rồi cài lại từ link Internal Testing. |
| Bấm link `https://iot.mlem.food/control?...` mở ra Chrome thay vì App | Chưa thêm **Play App Signing SHA-256** vào server | Thực hiện lại **Bước 3** ở trên và kiểm tra **Mở theo mặc định** trên điện thoại. |
| Chưa thấy lối tắt Vườn Thông Minh trong Google Assistant Shortcuts | Hệ thống Google cần vài phút lập chỉ mục sau khi cài từ Play Store | Đợi 5–15 phút, đảm bảo dùng cùng Gmail đã đăng ký Tester, hoặc test trực tiếp bằng nhấn giữ icon app / lệnh `adb --es feature pump_on`. |
