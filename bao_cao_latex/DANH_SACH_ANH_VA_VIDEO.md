# Danh sách Ảnh Minh Họa & Video Demo (Chuẩn tên file và Mô tả thay thế)

Tài liệu này tổng hợp **toàn bộ 17 tệp hình ảnh** (gồm logo, sơ đồ kỹ thuật đã hoàn thiện và ảnh minh họa mẫu chờ thay bằng ảnh chụp thật) cùng **4 vị trí gắn link Video Google Drive** trong báo cáo LaTeX.

Quy ước đặt tên chuẩn (đồng bộ theo mẫu `D:\2026.1\LTVXLDLL\bao_cao_latex`):
```text
images/fig_<so_chuong>_<so_thu_tu>_<mo_ta_khong_dau>.png
```

> **Lưu ý khi thay ảnh thật:** Bạn chỉ cần chụp ảnh/màn hình theo đúng mô tả bên dưới, lưu dưới định dạng `.png` (hoặc giữ nguyên tên file `.png` trong thư mục `images/`) và ghi đè lên file hiện có, sau đó chạy lại `.\build_pdf.ps1` (hoặc Recompile trên Overleaf). **Không cần sửa mã LaTeX.**

---

## Phần 1. Nhóm ảnh ĐÃ HOÀN THIỆN SẴN (8 ảnh — Giữ nguyên dùng luôn)

Các ảnh dưới đây là logo trường, sơ đồ kỹ thuật và biểu đồ thực nghiệm đã được tạo sắc nét (300 DPI), có thể giữ nguyên khi nộp báo cáo:

| STT | Tên file trong `images/` | Vị trí trong báo cáo | Nội dung đã tạo sẵn |
| :-: | :--- | :--- | :--- |
| 1 | `logo_hust.jpg` | Trang bìa (`00_cover.tex`) | Logo chính thức Đại học Bách khoa Hà Nội. |
| 2 | `fig_2_1_kien_truc_tong_the.png` | Chương 2 — Hình 2.1 | Sơ đồ kiến trúc tổng thể 4 tầng của hệ thống Vườn Thông Minh IoT. |
| 3 | `fig_2_2_luong_du_lieu_va_dieu_khien.png` | Chương 2 — Hình 2.2 | Biểu đồ tuần tự (Sequence Diagram) 2 luồng: Telemetry 2s & Điều khiển từ xa / Gemini Deep Link. |
| 4 | `fig_2_3_may_trang_thai_wifi_va_auto.png` | Chương 2 — Hình 2.3 | Lưu đồ hoạt động Firmware ESP32: Flash NVS, Captive Portal `SmartGarden_Setup` và vòng lặp `AUTO` Hysteresis + bảo vệ bơm 30s. |
| 5 | `fig_3_1_so_do_dau_noi_phan_cung.png` | Chương 3 — Hình 3.1 | Sơ đồ đấu nối phần cứng chính xác 38-pin ESP32 NodeMCU-32S, Relay 4 kênh, 2 OLED I2C, DHT11, Soil ADC1, 2 LED, bơm/quạt 5V & nguồn tổ ong S-25-5 (lấy từ `firmware/SoDo_DauNoi_ESP32_SmartGarden.png`). |
| 6 | `fig_4_1_mo_hinh_csdl_sqlite.png` | Chương 4 — Hình 4.1 | Sơ đồ 3 bảng cơ sở dữ liệu SQLite (`device_state`, `sensor_logs`, `command_logs`) kèm kiểu dữ liệu và liên kết logic. |
| 7 | `fig_5_1_kien_truc_tich_hop_gemini.png` | Chương 5 — Hình 5.1 | Sơ đồ 2 phương thức tích hợp trợ lý ảo Gemini (Verified Android App Links HTTPS `https://iot.mlem.food/control?...` & Gemini 2.5 Flash Function Calling). |
| 8 | `fig_6_1_bieu_do_thuc_nghiem_hysteresis.png` | Chương 6 — Hình 6.1 | Biểu đồ thực nghiệm đáp ứng điều khiển tự động theo vùng trễ Hysteresis của độ ẩm đất (35%–65%) và nhiệt độ (29°C–32°C). |

---

## Phần 2. Nhóm ảnh CẦN THAY BẰNG ẢNH CHỤP THẬT (9 ảnh — Đã có ảnh mẫu minh họa sẵn)

Hiện tại mỗi file dưới đây đã được tạo sẵn một **ảnh minh họa mẫu** (hiển thị bố cục gợi ý + tên file cần thay) để PDF biên dịch ra đẹp ngay lập tức. Khi hoàn thiện chụp ảnh thật, bạn ghi đè đúng tên file tương ứng:

| STT | Tên file cần ghi đè trong `images/` | Vị trí trong báo cáo | Mô tả chi tiết ảnh thật cần chụp / quay màn hình |
| :-: | :--- | :--- | :--- |
| 1 | `fig_3_2_mo_hinh_phan_cung_thuc_te.png` | Chương 3 — Hình 3.2 | **Ảnh chụp toàn cảnh mô hình phần cứng thực tế** (góc nghiêng 30–45°, đủ sáng): thấy rõ ESP32 NodeMCU-32S, DHT11, cảm biến độ ẩm đất cắm chậu cây, Relay 4 kênh, nguồn tổ ong S-25-5 (5V-5A), bơm mini, quạt tản nhiệt, 2 LED quang hợp và 2 màn hình OLED đang sáng. |
| 2 | `fig_3_3_hien_thi_hai_man_hinh_oled.png` | Chương 3 — Hình 3.3 | **Ảnh chụp cận cảnh 2 màn hình OLED 0.96" 128×64** đặt cạnh nhau: OLED #1 hiển thị `SMART GARDEN [NET]`, `Temp`, `Hum`, `Soil` + thanh progress bar; OLED #2 hiển thị `MODE: AUTO ONLINE`, `PUMP`, `FAN`, `LED` và `iot.mlem.food`. |
| 3 | `fig_3_4_captive_portal_cau_hinh_wifi.png` | Chương 3 — Hình 3.4 | **Ảnh chụp màn hình điện thoại mở Captive Portal** (`http://192.168.4.1`) khi kết nối vào Wi-Fi `SmartGarden_Setup`: thấy rõ danh sách Wi-Fi đã quét kèm dBm, ô nhập SSID/Password và nút *"Lưu vào Flash & Khởi động lại"*. |
| 4 | `fig_4_2_trien_khai_server_cloudflare.png` | Chương 4 — Hình 4.2 | **Ảnh chụp cửa sổ Terminal chạy Backend FastAPI** (`run_server.ps1`, Uvicorn cổng `8910`, log chấp nhận WebSocket `/ws/esp32`, `/ws/client`) kết hợp ảnh trình duyệt gọi `https://iot.mlem.food/api/health` (hoặc `/docs`) trả về `"status": "ok"`. |
| 5 | `fig_4_3_giao_dien_web_dashboard.png` | Chương 4 — Hình 4.3 | **Ảnh chụp toàn màn hình Web Dashboard** tại `https://iot.mlem.food` khi ESP32 đang `ONLINE`: thấy rõ 3 thẻ cảm biến, 3 cụm điều khiển (Bơm / Tưới 5s, Quạt, LED), biểu đồ Chart.js có dữ liệu thực, bảng ngưỡng `AUTO` và nhật ký lệnh. |
| 6 | `fig_5_2_giao_dien_app_dieu_khien.png` | Chương 5 — Hình 5.2 | **Ảnh chụp màn hình App Android Flutter (Tab "Điều khiển")**: thấy rõ chip `ESP32 ON` màu xanh, trạng thái `● Server: Đã kết nối`, nút chuyển `AUTO`/`MANUAL`, 3 ô cảm biến và 3 thẻ điều khiển thiết bị (kèm nút *"Tưới 5s"*). |
| 7 | `fig_5_3_giao_dien_app_gemini_va_cai_dat.png` | Chương 5 — Hình 5.3 | **Ảnh chụp màn hình App Android Flutter (Tab "Gemini & Cài đặt")**: thấy rõ danh sách Verified Android App Link `https://iot.mlem.food/control?...` (có nút Play/Copy), 4 ô cấu hình ngưỡng `AUTO` và ô địa chỉ Server `https://iot.mlem.food`. |
| 8 | `fig_5_4_demo_dieu_khien_giong_noi_gemini.png` | Chương 5 — Hình 5.4 | **Ảnh ghép 2 màn hình demo giọng nói Gemini**: bên trái là màn hình Gemini tự kích hoạt `open_url` với `https://iot.mlem.food/control?device=pump&state=on&duration=5` (hoặc màn hình xác minh *Mở theo mặc định* `iot.mlem.food`); bên phải là màn hình App hiển thị SnackBar xanh *"Gemini → Bật Máy bơm (5s) thành công!"*. |
| 9 | `fig_6_2_ket_qua_serial_va_log_kiem_thu.png` | Chương 6 — Hình 6.2 | **Ảnh chụp Arduino Serial Monitor (115200 baud)** của ESP32 khi kết nối thành công Wi-Fi, mở WebSocket SSL tới `iot.mlem.food`, nhận gói `config`/`command` từ Server và gửi phản hồi `ack` (có thể ghép thêm bảng Nhật ký lệnh trên Web). |

---

## Phần 3. Danh sách Video Demo cần điền link Google Drive (4 video)

Toàn bộ 4 khung gắn link video được đặt sẵn trong tệp [`chapters/06_kiem_thu_va_danh_gia.tex`](./chapters/06_kiem_thu_va_danh_gia.tex) tại **Mục 6.5 — Video minh họa vận hành thực tế (Google Drive)**. Hãy tải video lên Google Drive, bật quyền chia sẻ *"Bất kỳ ai có đường liên kết đều có thể xem"* rồi dán link thay vào 4 chỗ sau:

| STT | Tiêu đề Video trong báo cáo | Chuỗi placeholder cần tìm & thay thế | Nội dung quay gợi ý |
| :-: | :--- | :--- | :--- |
| 1 | Video 1: Tổng quan mô hình phần cứng & chế độ `AUTO` | `DIEN_LINK_VIDEO_1_PHAN_CUNG_AUTO` | Quay cận cảnh phần cứng; rút cảm biến độ ẩm đất cho bơm tự chạy/tắt, hơ ấm DHT11 cho quạt tự chạy/tắt. |
| 2 | Video 2: Cấu hình Wi-Fi Captive Portal & 2 màn OLED | `DIEN_LINK_VIDEO_2_CAPTIVE_PORTAL_OLED` | Quay ESP32 phát Wi-Fi `SmartGarden_Setup`, điện thoại mở `192.168.4.1` lưu Wi-Fi, ESP32 tự reboot và lên 2 màn OLED. |
| 3 | Video 3: Điều khiển thời gian thực Web & App Flutter | `DIEN_LINK_VIDEO_3_WEB_APP_REALTIME` | Quay đồng thời mô hình thật + màn hình Web `iot.mlem.food` + điện thoại Android khi bấm Tưới 5s, bật Quạt/LED, đổi ngưỡng. |
| 4 | Video 4: Điều khiển giọng nói tiếng Việt qua Gemini | `DIEN_LINK_VIDEO_4_GEMINI_VOICE` | Quay cảnh nói *"Tưới cây"* / *"Bật đèn quang hợp"* trên điện thoại, Gemini mở Deep Link và thiết bị thật bật/tắt ngay lập tức. |
