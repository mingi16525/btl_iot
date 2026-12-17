# Hướng dẫn chạy Smart Garden Server trên Ubuntu (`192.168.1.146`) qua `https://iot.mlem.food`

Tài liệu hướng dẫn triển khai backend **Smart Garden IoT** (`FastAPI + WebSocket + SQLite`) lên máy chủ **Ubuntu (`192.168.1.146`)** ở cổng **`8910`**, và chạy **Cloudflare Tunnel (`cloudflared`) trên máy `192.168.1.147`** để public ra **`https://iot.mlem.food`** (giữ nguyên cấu hình mặc định của **ESP32** và **App Android**).

---

## Bước 1: Chép mã nguồn từ Windows sang Ubuntu (`192.168.1.146`)

Mở **PowerShell** trên máy Windows hiện tại (thay `iotser` bằng username SSH trên Ubuntu):

```powershell
# 1. Tạo thư mục trên Ubuntu
ssh iotser@192.168.1.146 "mkdir -p ~/smart_garden/server/static"

# 2. Chép các file server cần thiết (không chép .venv và __pycache__)
scp "d:\2026.1\IoT\BTL\BTL_IoT\server\main.py" `
    "d:\2026.1\IoT\BTL\BTL_IoT\server\database.py" `
    "d:\2026.1\IoT\BTL\BTL_IoT\server\requirements.txt" `
    "d:\2026.1\IoT\BTL\BTL_IoT\server\mock_esp32.py" `
    "d:\2026.1\IoT\BTL\BTL_IoT\server\cloudflare_iot_mlem_food.yml" `
    iotser@192.168.1.146:~/smart_garden/server/

scp "d:\2026.1\IoT\BTL\BTL_IoT\server\static\index.html" `
    iotser@192.168.1.146:~/smart_garden/server/static/
```

*(Khuyến nghị nếu dùng nút **Tải APK** `/download/apk` trên `https://iot.mlem.food`)*: chép thêm file APK đúng đường dẫn tương đối mà `main.py` tìm kiếm:

```powershell
ssh iotser@192.168.1.146 "mkdir -p ~/smart_garden/mobile_app/build/app/outputs/flutter-apk"
scp "d:\2026.1\IoT\BTL\BTL_IoT\share\VuonThongMinh_IoT.apk" `
    iotser@192.168.1.146:~/smart_garden/mobile_app/build/app/outputs/flutter-apk/app-release.apk
```

---

## Bước 2: Cài Python & thư viện trên Ubuntu

SSH vào máy chủ Ubuntu:
```bash
ssh iotser@192.168.1.146
```

Tạo `.venv` và cài gói phụ thuộc:
```bash
cd ~/smart_garden/server
sudo apt update && sudo apt install -y python3 python3-venv python3-pip
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

---

## Bước 3: Tạo file `.env` trên Ubuntu

Giữ nguyên `PUBLIC_DOMAIN=https://iot.mlem.food`:

```bash
cat <<'EOF' > ~/smart_garden/server/.env
SERVER_HOST=0.0.0.0
SERVER_PORT=8910
DEVICE_ID=garden_01
DEVICE_TOKEN=smartgarden_secret_2026
PUBLIC_DOMAIN=https://iot.mlem.food
SENSOR_LOG_INTERVAL_SEC=10
EOF
```

---

## Bước 4: Mở cổng Firewall (`ufw`) trên Ubuntu

Bắt buộc mở TCP `8910` nếu `cloudflared` chạy ở máy khác trong mạng LAN trỏ tới `192.168.1.146:8910`:

```bash
sudo ufw allow 8910/tcp
sudo ufw status
```

---

## Bước 5: Chạy thử trực tiếp trên Ubuntu

```bash
cd ~/smart_garden/server
.venv/bin/uvicorn main:app --host 0.0.0.0 --port 8910 --proxy-headers --forwarded-allow-ips="*"
```

Kiểm tra nhanh từ máy khác trong LAN:
```bash
curl http://192.168.1.146:8910/api/health
```
Thấy `"status": "ok"` thì nhấn `Ctrl + C` để chuyển sang Bước 6 chạy nền vĩnh viễn.

---

## Bước 6: Cấu hình chạy nền tự khởi động (`systemd`) trên Ubuntu

```bash
sudo tee /etc/systemd/system/smart-garden.service > /dev/null <<EOF
[Unit]
Description=Smart Garden IoT Server (FastAPI + WebSocket)
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=$(whoami)
WorkingDirectory=$HOME/smart_garden/server
EnvironmentFile=$HOME/smart_garden/server/.env
ExecStart=$HOME/smart_garden/server/.venv/bin/uvicorn main:app --host 0.0.0.0 --port 8910 --proxy-headers --forwarded-allow-ips="*"
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable --now smart-garden
sudo systemctl status smart-garden
```

Các lệnh quản lý dịch vụ:
```bash
sudo systemctl restart smart-garden   # Khởi động lại sau khi sửa code/.env
sudo systemctl stop smart-garden      # Dừng server
journalctl -u smart-garden -f         # Xem log realtime
```

---

## Bước 7: Chạy Cloudflare Tunnel trên máy `192.168.1.147` trỏ về `192.168.1.146:8910`

Kiến trúc triển khai:
- **Máy `192.168.1.146` (Ubuntu):** chạy `smart-garden.service` lắng nghe cổng `0.0.0.0:8910`.
- **Máy `192.168.1.147`:** chạy `cloudflared` chuyển tiếp `https://iot.mlem.food` → `http://192.168.1.146:8910`.

### 1. Kiểm tra kết nối từ máy `192.168.1.147` sang `192.168.1.146`
Trên máy `192.168.1.147`, kiểm tra gọi thử sang server Ubuntu:
```bash
curl http://192.168.1.146:8910/api/health
```
Nếu trả về `"status":"ok"` là thông mạng.

### 2. Cấu hình Public Hostname (nếu quản lý tunnel trên Cloudflare Zero Trust Dashboard)
1. Vào **Cloudflare Zero Trust** → **Networks** → **Tunnels** → chọn tunnel đang chạy trên `192.168.1.147`.
2. Tab **Public Hostname** → chọn **`iot.mlem.food`** → **Edit** (hoặc **Add a public hostname**):
   - **Subdomain:** `iot`
   - **Domain:** `mlem.food`
   - **Service Type:** `HTTP`
   - **URL:** `192.168.1.146:8910`
3. Nhấn **Save hostname**.

### 3. Cấu hình nếu dùng file `config.yml` cục bộ trên `192.168.1.147`
Sửa mục `ingress` trong `/etc/cloudflared/config.yml` (hoặc `~/.cloudflared/config.yml`):
```yaml
ingress:
  - hostname: iot.mlem.food
    service: http://192.168.1.146:8910
  - service: http_status:404
```
Sau đó khởi động lại và kiểm tra dịch vụ `cloudflared` trên `192.168.1.147`:
```bash
sudo systemctl restart cloudflared
sudo systemctl status cloudflared
journalctl -u cloudflared -n 30 --no-pager
```

---

## Bước 8: Kiểm tra toàn diện qua `https://iot.mlem.food`

1. **Kiểm tra API qua domain thật:**
   ```bash
   curl https://iot.mlem.food/api/health
   ```
   Kỳ vọng trả về:
   ```json
   {
     "status": "ok",
     "service": "Smart Garden IoT Server",
     "port": 8910,
     "public_domain": "https://iot.mlem.food",
     "esp32_connected": [],
     "clients_connected": 0
   }
   ```
2. **Kiểm tra Web Dashboard:** Mở trình duyệt truy cập **`https://iot.mlem.food/`** (WebSocket tự động dùng `wss://iot.mlem.food/ws/client`).
3. **Kiểm tra giả lập ESP32 qua SSL WebSocket (`wss://`):**
   ```powershell
   $env:MOCK_WS_URL="wss://iot.mlem.food/ws/esp32?device_id=garden_01&token=smartgarden_secret_2026"
   python mock_esp32.py
   ```
4. **ESP32 & App Android:**
   - **ESP32 (`firmware/smart_garden_esp32.ino`)**: giữ nguyên mặc định `USE_SSL = true`, `SERVER_HOST = "iot.mlem.food"`, `SERVER_PORT = 443`.
   - **App Android (`VuonThongMinh_IoT.apk`)**: giữ nguyên mặc định `https://iot.mlem.food`, không cần sửa hay build lại APK.

---

## Xử lý nhanh sự cố thường gặp

| Hiện tượng | Nguyên nhân | Cách khắc phục |
|---|---|---|
| Truy cập `https://iot.mlem.food` báo **502 Bad Gateway** | Service `smart-garden` chưa chạy trên Ubuntu, `ufw` chặn cổng `8910`, hoặc sai URL đích trong Cloudflare Tunnel | Chạy `sudo systemctl status smart-garden`, kiểm tra `ss -tulpn \| grep 8910` (phải là `0.0.0.0:8910`), mở `sudo ufw allow 8910/tcp`, và kiểm tra lại mục Service URL (`192.168.1.146:8910` hoặc `localhost:8910`) trên Zero Trust. |
| API chạy được nhưng WebSocket (`wss://iot.mlem.food/ws/...`) không kết nối | Tunnel hoặc proxy chặn nâng cấp WebSocket | Dùng Cloudflare Tunnel (`cloudflared`) chuẩn HTTP/WS là tự hỗ trợ WebSocket; kiểm tra thêm `journalctl -u smart-garden -f`. |
| Lỗi quyền ghi `smart_garden.db` | Thư mục thuộc sở hữu `root` | Chạy `sudo chown -R $(whoami):$(whoami) ~/smart_garden`. |
| ESP32 bị đóng kết nối ngay (`code=1008`) | Sai `DEVICE_TOKEN` | Đảm bảo `DEVICE_TOKEN=smartgarden_secret_2026` trong `.env` khớp với `smart_garden_esp32.ino`. |
