# Báo cáo Bài tập lớn IoT Ứng Dụng (LaTeX — Overleaf & WSL Ready)

Dự án báo cáo LaTeX chuẩn định dạng **Đại học Bách khoa Hà Nội (HUST)** được xây dựng dựa trên mẫu `D:\2026.1\LTVXLDLL\bao_cao_latex` cho đề tài **Hệ thống Vườn Thông Minh IoT tích hợp điều khiển đa nền tảng và trợ lý ảo Gemini**.

## 1. Cấu trúc thư mục

```text
bao_cao_latex/
├── main.tex                          # File gốc biên dịch báo cáo
├── preamble.tex                      # Định dạng HUST (T5 Tiếng Việt, khung bìa TikZ, macro \videodemo)
├── build_pdf.ps1                     # Script biên dịch nhanh ra main.pdf (WSL latexmk / pdflatex)
├── DANH_SACH_ANH_VA_VIDEO.md         # Danh mục toàn bộ ảnh chuẩn tên + mô tả để thay ảnh thật & link Drive
├── scripts/
│   └── generate_figures.py           # Script Python tự sinh lại toàn bộ sơ đồ & ảnh minh họa mẫu
├── chapters/
│   ├── 00_cover.tex                  # Trang bìa (thông tin từ Danh_Sach_Thanh_Vien.txt)
│   ├── 00_preface.tex                # Lời nói đầu (cảm ơn GVHD Lê Bá Vui)
│   ├── 01_gioi_thieu.tex             # Chương 1: Giới thiệu đề tài & phân công công việc
│   ├── 02_phan_tich_thiet_ke.tex     # Chương 2: Phân tích yêu cầu & Thiết kế hệ thống 4 tầng
│   ├── 03_phan_cung_va_firmware.tex  # Chương 3: Phần cứng ESP32, sơ đồ chân & Firmware
│   ├── 04_backend_va_web_dashboard.tex # Chương 4: FastAPI, SQLite, Cloudflare Tunnel & Web Dashboard
│   ├── 05_mobile_app_va_gemini.tex   # Chương 5: App Android Flutter & Trợ lý ảo Gemini
│   ├── 06_kiem_thu_va_danh_gia.tex   # Chương 6: Kiểm thử, thực nghiệm & Video Demo (Google Drive)
│   ├── 07_ket_luan.tex               # Chương 7: Kết luận, hạn chế & Hướng phát triển
│   └── 99_references.tex             # Tài liệu tham khảo
└── images/                           # Toàn bộ hình ảnh theo chuẩn đặt tên fig_<chuong>_<stt>_<mo_ta>.png
```

## 2. Những việc cần hoàn thiện trước khi nộp bản chính thức

1. **Điền Mã lớp trên trang bìa:** Mở `chapters/00_cover.tex`, sửa dòng `[Điền mã lớp] -- 2026.1` thành mã lớp học phần chính thức.
2. **Thay 9 ảnh chụp thực tế (nếu muốn thay ảnh minh họa mẫu):** Xem bảng chi tiết từng tên file và mô tả góc chụp/màn hình trong file [`DANH_SACH_ANH_VA_VIDEO.md`](./DANH_SACH_ANH_VA_VIDEO.md). Chỉ cần chép ảnh thật ghi đè **đúng tên file** trong thư mục `images/` rồi biên dịch lại (không cần sửa mã LaTeX).
3. **Điền 4 link Video Google Drive:** Mở `chapters/06_kiem_thu_va_danh_gia.tex` (mục **6.5 Video minh họa vận hành thực tế**), thay 4 chuỗi `https://drive.google.com/file/d/DIEN_LINK_VIDEO_...` bằng link chia sẻ công khai từ Google Drive.
4. **Kiểm tra phân công công việc:** Xem Bảng 1.1 trong `chapters/01_gioi_thieu.tex` và điều chỉnh lại đúng thực tế phân công của 4 thành viên nếu cần.

## 3. Cách biên dịch ra PDF

### Cách A: Biên dịch trên Overleaf (khuyên dùng nếu không cài LaTeX)
1. Nén thư mục `bao_cao_latex/` thành file `.zip`.
2. Mở [Overleaf](https://www.overleaf.com/) $\rightarrow$ **New Project** $\rightarrow$ **Upload Project**.
3. Trong **Menu** (góc trên bên trái): chọn **Compiler:** `pdfLaTeX`, **Main document:** `main.tex`.
4. Nhấn **Recompile** để xuất `main.pdf`.

### Cách B: Biên dịch trực tiếp trên máy (WSL `latexmk` hoặc `pdflatex`)
```powershell
cd D:\2026.1\IoT\BTL\BTL_IoT\bao_cao_latex
.\build_pdf.ps1
```
