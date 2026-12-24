# Hướng dẫn triển khai & vận hành Local Backup Server (`iot.mlem.food`)

Tài liệu hướng dẫn chạy **Smart Garden Local Backup Server** trên máy Windows hiện tại theo mô hình **Active-Passive thủ công (1-click)** với **2 Cloudflare Tunnel riêng**:
- **Tunnel #1 (Primary):** máy cùng LAN server chính (`192.168.1.147` → `http://192.168.1.146:8910`)
- **Tunnel #2 (Local Backup):** máy Windows hiện tại (Windows Service `Cloudflared` → `http://localhost:8910`)

Hệ thống đồng thời **tự động đồng bộ định kỳ** cấu hình ngưỡng `AUTO`, trạng thái thiết bị, lịch sử cảm biến (`sensor_logs`) và nhật ký lệnh (`command_logs`) từ server chính về `server/smart_garden.db` cục bộ (SQLite WAL, chống trùng lặp, tự tạm dừng khi máy local đang Active phục vụ ESP32).

---

## 1. Thiết lập lần đầu (1 lần duy nhất)

### Bước 1.1: Tạo file cấu hình `server/.env.backup`
```powershell
cd D:\2026.1\IoT\BTL\BTL_IoT\server
Copy-Item .env.backup.example .env.backup
```
*(File `server/.env.backup` đã nằm trong `.gitignore` nên không bao giờ bị commit nhầm lên Git.)*

### Bước 1.2: Cấu hình chuyển đổi 1-click tự động qua Cloudflare API (Khuyến nghị)
Nếu muốn chạy duy nhất 1 lệnh `.\switch_tunnel.ps1 -Target local` mà không phải vào Cloudflare Dashboard thao tác tay, bạn điền 5 thông số vào `server/.env.backup`:

1. **`CF_ZONE_ID` & `CF_ACCOUNT_ID`:**
   - Vào **Cloudflare Dashboard** → chọn tên miền **`mlem.food`** → mục **Overview** (cột bên phải, kéo xuống phần **API**) → copy **Zone ID** và **Account ID**.
2. **`CF_PRIMARY_TUNNEL_ID` & `CF_LOCAL_TUNNEL_ID`:**
   - Vào **Cloudflare Zero Trust** → **Networks** → **Tunnels** → bấm vào từng tunnel sẽ thấy **Tunnel ID** (dạng UUID `xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx`).
   - `CF_PRIMARY_TUNNEL_ID`: ID của Tunnel #1 (trên máy LAN `192.168.1.147`).
   - `CF_LOCAL_TUNNEL_ID`: ID của Tunnel #2 (đang chạy Windows Service `Cloudflared` trên máy này).
3. **`CF_API_TOKEN`:**
   - Vào **Cloudflare Dashboard** → góc phải trên **My Profile** → **API Tokens** → **Create Token** → **Create Custom Token**:
     - Permission 1: `Zone` → `DNS` → `Edit`
     - Permission 2: `Account` → `Cloudflare Tunnel` → `Edit`
     - Zone Resources: `Include` → `Specific zone` → `mlem.food`
     - Account Resources: `Include` → tài khoản Cloudflare của bạn
   - Nhấn **Continue to summary** → **Create Token** → copy token dán vào `CF_API_TOKEN`.

> **Lưu ý về Tunnel #2 trên máy Windows:**
> Vì máy Windows đã có sẵn Windows Service `Cloudflared` chạy ở chế độ `Automatic`, bạn hãy **để trống** `LOCAL_TUNNEL_TOKEN` và `LOCAL_TUNNEL_CONFIG_YML` trong `.env.backup`. Script `run_backup_local.ps1` sẽ tự phát hiện service đang chạy và không mở trùng tiến trình `cloudflared.exe`.
>
> **Chế độ không dùng API Token:** Nếu bạn chưa điền `CF_API_TOKEN`, `switch_tunnel.ps1` vẫn hoạt động bình thường ở chế độ hướng dẫn 3 bước đổi Public Hostname thủ công trên Zero Trust Dashboard và tự chờ xác nhận `https://iot.mlem.food/api/health`.

---

## 2. Vận hành hàng ngày (Chế độ Standby + Đồng bộ nền)

Mở PowerShell tại `D:\2026.1\IoT\BTL\BTL_IoT\server`:

```powershell
# Khởi chạy Local FastAPI (:8910) + đồng bộ ngưỡng AUTO & lịch sử mỗi 60s
.\run_backup_local.ps1

# Kiểm tra trạng thái tổng quan cả Local, Primary LAN, Public & Cloudflare DNS
.\switch_tunnel.ps1 -Target status
```

- Khi ở trạng thái **Standby**, `https://iot.mlem.food` vẫn trỏ vào **Server chính (`192.168.1.146`)**.
- Máy local liên tục kéo cấu hình ngưỡng `AUTO` và dữ liệu mới từ server chính (ưu tiên LAN `192.168.1.146:8910`, tự fallback sang `https://iot.mlem.food` nếu laptop ra ngoài mạng LAN).
- Bạn có thể mở thử dashboard local dự phòng tại **`http://localhost:8910/`** bất cứ lúc nào.

---

## 3. Kích hoạt Backup 1-Click khi server chính sập hoặc đi Demo/Bảo vệ

```powershell
# Nếu cụm local đã chạy sẵn ở chế độ Standby:
.\switch_tunnel.ps1 -Target local

# Hoặc khởi động + kích hoạt luôn trong 1 lệnh duy nhất:
.\run_backup_local.ps1 -Activate
```

Script sẽ tự động:
1. Đồng bộ chót lần cuối từ server chính (nếu server chính còn truy cập được).
2. Cập nhật rule `ingress` trên Tunnel #2: thêm/đảm bảo `iot.mlem.food -> http://localhost:8910` (**bảo toàn toàn bộ các hostname khác** đang chạy trên Tunnel #2).
3. Đổi DNS CNAME `iot.mlem.food` (Proxied) sang `<CF_LOCAL_TUNNEL_ID>.cfargotunnel.com` (có hiệu lực trên Cloudflare Edge sau ~2–5 giây).
4. Kiểm tra `https://iot.mlem.food/api/health` xác nhận `"role": "backup-local"`.
5. Tự động tạm dừng ghi đè `device_state` từ script đồng bộ ngay khi ESP32 kết nối vào máy local.

### Lưu ý về kết nối WebSocket của ESP32:
- **Trường hợp server chính sập thật:** ESP32 phát hiện mất kết nối sau tối đa ~21 giây (heartbeat `15s + 3s×2`) và tự nối lại mỗi 5 giây → tự động nhảy vào Local Backup Server.
- **Trường hợp chuyển chủ động để Demo/Bảo vệ (server chính ở nhà vẫn bật):** Phiên WebSocket cũ giữa ESP32 và server chính có thể vẫn được Cloudflare giữ sống. Chỉ cần **bấm nút Reset (EN) trên ESP32** (hoặc tạm chạy `sudo systemctl stop smart-garden` trên Ubuntu), sau ~5 giây ESP32 sẽ nối ngay vào máy Local Backup.
- **App Flutter & Google Home / Gemini:** Giữ nguyên hoàn toàn, không cần build lại APK hay liên kết lại Google Home.

---

## 4. Chuyển ngược về Server chính & Dừng cụm Local

```powershell
# Trả tên miền iot.mlem.food về Tunnel #1 (Primary Server)
.\switch_tunnel.ps1 -Target primary
# (Nếu laptop đang ở ngoài LAN nhà không ping được 192.168.1.146 nhưng server chính vẫn online:)
.\switch_tunnel.ps1 -Target primary -Force

# Dừng sạch Local FastAPI + Sync worker khi không cần dùng nữa
.\stop_backup_local.ps1
```

---

## 5. Xử lý nhanh sự cố thường gặp

| Hiện tượng | Nguyên nhân | Cách khắc phục |
|---|---|---|
| Chuyển sang `local` xong truy cập `https://iot.mlem.food` báo **404** | Tunnel #2 được quản lý cục bộ bằng `config.yml` nên API không ghi đè ingress được | Thêm rule `hostname: iot.mlem.food` → `service: http://localhost:8910` vào file `config.yml` của Tunnel #2 và restart Windows Service `Cloudflared`. |
| Truy cập `https://iot.mlem.food` báo **502 Bad Gateway** | Local FastAPI chưa chạy trên cổng `8910` | Chạy `.\run_backup_local.ps1` và kiểm tra `curl http://127.0.0.1:8910/api/health`. |
| Sau khi chuyển sang `local`, trên Dashboard thấy ESP32 vẫn `Offline` | Server chính vẫn đang bật nên ESP32 vẫn giữ phiên WebSocket cũ | Bấm nút Reset (EN) trên ESP32 hoặc dừng tạm `smart-garden` trên Ubuntu. |
| Xem log chạy nền của server local & sync worker | — | Xem các file trong `server\.backup_runtime\` (`server.log`, `server.err.log`, `sync.log`, `sync.err.log`). |
