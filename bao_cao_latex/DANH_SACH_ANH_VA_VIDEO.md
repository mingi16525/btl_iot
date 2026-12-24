# Danh sách Ảnh Minh Họa & Video Demo (Chuẩn tên file và Mô tả thay thế)

Tài liệu này tổng hợp **toàn bộ 17 tệp hình ảnh** (gồm logo, 8 sơ đồ/biểu đồ kỹ thuật và **9/9 ảnh chụp thực tế đã hoàn thiện 100%**) cùng **1 Video Tổng hợp + 5 Video thành phần** tại Mục 6.5 của báo cáo LaTeX.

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
| 3 | `fig_2_2_luong_du_lieu_va_dieu_khien.png` | Chương 2 — Hình 2.2 | Biểu đồ tuần tự (Sequence Diagram) 2 luồng: Telemetry 2s & Điều khiển từ xa / Gemini + Google Home. |
| 4 | `fig_2_3_may_trang_thai_wifi_va_auto.png` | Chương 2 — Hình 2.3 | Lưu đồ hoạt động Firmware ESP32: Flash NVS, Captive Portal `SmartGarden_Setup` và vòng lặp `AUTO` Hysteresis + bảo vệ bơm 30s. |
| 5 | `fig_3_1_so_do_dau_noi_phan_cung.png` | Chương 3 — Hình 3.1 | Sơ đồ đấu nối phần cứng chính xác 38-pin ESP32 NodeMCU-32S, Relay 4 kênh, 2 OLED I2C, DHT11, Soil ADC1, 2 LED, bơm/quạt 5V & nguồn tổ ong S-25-5 (lấy từ `firmware/SoDo_DauNoi_ESP32_SmartGarden.png`). |
| 6 | `fig_4_1_mo_hinh_csdl_sqlite.png` | Chương 4 — Hình 4.1 | Sơ đồ 3 bảng cơ sở dữ liệu SQLite (`device_state`, `sensor_logs`, `command_logs`) kèm kiểu dữ liệu và liên kết logic. |
| 7 | `fig_5_1_kien_truc_tich_hop_gemini.png` | Chương 5 — Hình 5.1 | Sơ đồ kiến trúc tích hợp trợ lý ảo Gemini qua Google Home Cloud-to-cloud (OAuth 2.0 + `SYNC`/`QUERY`/`EXECUTE` 5 thiết bị). |
| 8 | `fig_6_1_bieu_do_thuc_nghiem_hysteresis.png` | Chương 6 — Hình 6.1 | Biểu đồ chuỗi thời gian dữ liệu cảm biến thực tế trích xuất từ `sensor_logs` trên `iot.mlem.food` (500 mẫu, 10 giây/mẫu, ngày 23/12/2026). |

---

## Phần 2. Nhóm ảnh CHỤP THỰC TẾ (9/9 ảnh — Đã hoàn thiện 100%)

| STT | Tên file trong `images/` | Vị trí | Trạng thái | Nguồn ảnh thực tế / Ghi chú |
| :-: | :--- | :--- | :---: | :--- |
| 1 | `fig_3_2_mo_hinh_phan_cung_thuc_te.png` | Chương 3 — Hình 3.2 | **Đã cập nhật** | Từ `IoT_Video/Image/Anh_Chup_Toan_Bo_Mo_Hinh_So_1.jpg` (xoay ngang, cắt gọn). |
| 2 | `fig_3_3_hien_thi_hai_man_hinh_oled.png` | Chương 3 — Hình 3.3 | **Đã cập nhật** | Từ `IoT_Video/Image/Anh_Chup_Hai_Man_Hinh.jpg` (cắt sát 2 màn OLED). |
| 3 | `fig_3_4_captive_portal_cau_hinh_wifi.png` | Chương 3 — Hình 3.4 | **Đã cập nhật** | Ghép 2 bước từ `Anh_Chup_Set_Up_Wifi_Ban_Dau.png` & `KetNoi_Wifi_Setup_Wifi.mp4`. |
| 4 | `fig_4_2_trien_khai_server_cloudflare.png` | Chương 4 — Hình 4.2 | **Đã cập nhật** | Ghép 2 bước từ `Anh_Chup_Terminal_FastAPI_Server.png` & `Anh_Chup_Cloudflare_API_Health.png`. |
| 5 | `fig_4_3_giao_dien_web_dashboard.png` | Chương 4 — Hình 4.3 | **Đã cập nhật** | Từ `IoT_Video/Image/Anh_Chup_Web_Server.jpg` (bỏ thanh taskbar Windows). |
| 6 | `fig_5_2_giao_dien_app_dieu_khien.png` | Chương 5 — Hình 5.2 | **Đã cập nhật** | Từ `IoT_Video/Image/Anh_Chup_App_Android_Dieu_Khien.jpg` (Tab Điều khiển). |
| 7 | `fig_5_3_giao_dien_app_gemini_va_cai_dat.png` | Chương 5 — Hình 5.3 | **Đã cập nhật** | Từ `IoT_Video/Image/Anh_Chup_App_Android_Gemini_Cai_Dat.jpg` (Tab Gemini & Cài đặt). |
| 8 | `fig_5_4_demo_dieu_khien_giong_noi_gemini.png` | Chương 5 — Hình 5.4 | **Đã cập nhật** | Ghép ảnh `Anh_Chup_Google_Home_5_Thiet_Bi.jpg` & khung hình thực thi giọng nói từ `Thao_Tac_Voi_Gemini.mp4`. |
| 9 | `fig_6_2_ket_qua_serial_va_log_kiem_thu.png` | Chương 6 — Hình 6.2 | **Đã cập nhật** | Từ `IoT_Video/Image/Anh_Chup_Nhat_Ky_Dieu_Khien.png` (bảng Nhật ký điều khiển `web` & `google_home_gemini`). |

---

## Phần 3. Danh sách Video Demo đã gắn link Google Drive (100% hoàn thiện)

Toàn bộ 6 liên kết Google Drive (1 Video Tổng hợp + 5 Video thành phần) đã được điền đầy đủ vào tệp [`chapters/06_kiem_thu_va_danh_gia.tex`](./chapters/06_kiem_thu_va_danh_gia.tex) tại **Mục 6.5 — Video minh họa vận hành thực tế (Google Drive)**:

| STT | Tiêu đề Video trong báo cáo | Liên kết Google Drive | Tệp nguồn trong `IoT_Video/` |
| :-: | :--- | :--- | :--- |
| **0** | **Video Tổng hợp (04:14) — Đủ 5 phần có chuyển cảnh** | https://drive.google.com/file/d/1dYXX2Y5RJci6RJ1LEdVXNBKWOyvWyAYt/view?usp=drive_link | `Demo_Tong_Hop_Vuon_Thong_Minh_IoT.mp4` |
| 1 | Video 1: Cấu hình Wi-Fi Captive Portal (Flash NVS) | https://drive.google.com/file/d/1L_2AG3w27GWv4Uh6UDVhJb6ZeLDr_OQ0/view?usp=drive_link | `KetNoi_Wifi_Setup_Wifi_Clean.mp4` |
| 2 | Video 2: Giám sát & điều khiển thời gian thực qua Web Dashboard | https://drive.google.com/file/d/1cYTowYxRFvhdNNJvcGBsp1Vd_LyxGpsa/view?usp=drive_link | `Thao_Tac_Tren_WebServer.mp4` |
| 3 | Video 3: Đồng bộ hai chiều Cloud-to-cloud Google Home & Web | https://drive.google.com/file/d/1gGksLHO5lVuZjmEf6LEQNDfNbDRZovz4/view?usp=drive_link | `Dong_Bo_Cloud_To_Cloud_Google_Home_WebServer.mp4` |
| 4 | Video 4: Điều khiển giọng nói tiếng Việt qua Gemini | https://drive.google.com/file/d/1n1jGWqb0zzf-EKhTgwMj52luI3i3PXDZ/view?usp=drive_link | `Thao_Tac_Voi_Gemini.mp4` |
| 5 | Video 5: Tổng quan mô hình phần cứng & chế độ `AUTO` (Hysteresis) | https://drive.google.com/file/d/1oA78_oTbUP0DAUf86gxaBi83i5P-xxE3/view?usp=drive_link | `Che_Do_Tu_Dong_Test_Tu_Dong_Bat_Thiet_Bi.mp4` |
