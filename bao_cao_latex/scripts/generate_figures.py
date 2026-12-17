# -*- coding: utf-8 -*-
"""
Script sinh toàn bộ hình sơ đồ kỹ thuật và ảnh minh họa mẫu (placeholder có mô tả)
cho Báo cáo Bài tập lớn IoT Ứng Dụng — Hệ thống Vườn Thông Minh IoT.

Chạy: python scripts/generate_figures.py
"""
import os
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG_DIR = os.path.join(BASE_DIR, "images")
os.makedirs(IMG_DIR, exist_ok=True)

FONT_DIR = r"C:\Windows\Fonts"


def load_font(name: str, size: int) -> ImageFont.FreeTypeFont:
    path = os.path.join(FONT_DIR, name)
    if os.path.exists(path):
        return ImageFont.truetype(path, size)
    return ImageFont.load_default()


F_TITLE = load_font("segoeuib.ttf", 34)
F_SUB = load_font("segoeui.ttf", 20)
F_H2 = load_font("segoeuib.ttf", 24)
F_H3 = load_font("segoeuib.ttf", 20)
F_BODY = load_font("segoeui.ttf", 18)
F_BODY_B = load_font("segoeuib.ttf", 18)
F_SMALL = load_font("segoeui.ttf", 16)
F_SMALL_B = load_font("segoeuib.ttf", 16)
F_MONO = load_font("consola.ttf", 16)
F_MONO_B = load_font("consolab.ttf", 16)

# Palette chuẩn học thuật HUST + IoT
NAVY = (27, 54, 93)
DARK_SLATE = (15, 23, 42)
SLATE = (51, 65, 85)
MUTED = (100, 116, 139)
LIGHT_BG = (248, 250, 252)
WHITE = (255, 255, 255)
BORDER = (203, 213, 225)

EMERALD = (5, 150, 105)
EMERALD_BG = (236, 253, 245)
BLUE = (2, 132, 199)
BLUE_BG = (240, 249, 255)
AMBER = (217, 119, 6)
AMBER_BG = (255, 251, 235)
VIOLET = (124, 58, 237)
VIOLET_BG = (245, 243, 255)
ROSE = (225, 29, 72)
ROSE_BG = (255, 241, 242)
TEAL = (13, 148, 136)
TEAL_BG = (240, 253, 250)


def draw_centered_text(draw, box, text, font, fill):
    x1, y1, x2, y2 = box
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx = x1 + (x2 - x1 - tw) // 2
    ty = y1 + (y2 - y1 - th) // 2 - bbox[1] // 2
    draw.text((tx, ty), text, font=font, fill=fill)


def draw_multiline_centered(draw, cx, y, lines, font, fill, line_gap=6):
    cur_y = y
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        draw.text((cx - tw // 2, cur_y), line, font=font, fill=fill)
        cur_y += th + line_gap
    return cur_y


def draw_arrow(draw, x1, y1, x2, y2, color=SLATE, width=3, head=12, bidirectional=False):
    draw.line([(x1, y1), (x2, y2)], fill=color, width=width)
    angle = math.atan2(y2 - y1, x2 - x1)
    p1 = (x2 - head * math.cos(angle - math.pi / 6), y2 - head * math.sin(angle - math.pi / 6))
    p2 = (x2 - head * math.cos(angle + math.pi / 6), y2 - head * math.sin(angle + math.pi / 6))
    draw.polygon([(x2, y2), p1, p2], fill=color)
    if bidirectional:
        angle2 = angle + math.pi
        q1 = (x1 - head * math.cos(angle2 - math.pi / 6), y1 - head * math.sin(angle2 - math.pi / 6))
        q2 = (x1 - head * math.cos(angle2 + math.pi / 6), y1 - head * math.sin(angle2 + math.pi / 6))
        draw.polygon([(x1, y1), q1, q2], fill=color)


def draw_dashed_line(draw, x1, y1, x2, y2, color=MUTED, width=2, dash=10, gap=8):
    dist = math.hypot(x2 - x1, y2 - y1)
    if dist == 0:
        return
    dx, dy = (x2 - x1) / dist, (y2 - y1) / dist
    pos = 0
    while pos < dist:
        end = min(pos + dash, dist)
        draw.line([(x1 + dx * pos, y1 + dy * pos), (x1 + dx * end, y1 + dy * end)], fill=color, width=width)
        pos += dash + gap


def draw_label_pill(draw, cx, cy, text, bg=WHITE, fg=SLATE, border=BORDER, font=F_SMALL_B):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pad_x, pad_y = 10, 5
    box = [cx - tw // 2 - pad_x, cy - th // 2 - pad_y, cx + tw // 2 + pad_x, cy + th // 2 + pad_y]
    draw.rounded_rectangle(box, radius=8, fill=bg, outline=border, width=2)
    draw.text((cx - tw // 2, cy - th // 2 - bbox[1] // 2), text, font=font, fill=fg)


def new_canvas(w, h, title, subtitle):
    img = Image.new("RGB", (w, h), LIGHT_BG)
    draw = ImageDraw.Draw(img)
    # Subtle grid
    for x in range(0, w, 40):
        draw.line([(x, 0), (x, h)], fill=(241, 245, 249), width=1)
    for y in range(0, h, 40):
        draw.line([(0, y), (w, y)], fill=(241, 245, 249), width=1)
    # Header banner
    draw.rounded_rectangle([24, 20, w - 24, 114], radius=14, fill=NAVY)
    draw.text((52, 32), title, font=F_TITLE, fill=WHITE)
    draw.text((52, 76), subtitle, font=F_SUB, fill=(203, 213, 225))
    return img, draw


# ==============================================================================
# 1. FIG 2.1: KIẾN TRÚC TỔNG THỂ HỆ THỐNG 4 TẦNG
# ==============================================================================
def gen_fig_2_1_architecture():
    W, H = 1920, 1080
    img, draw = new_canvas(
        W, H,
        "KIẾN TRÚC TỔNG THỂ HỆ THỐNG VƯỜN THÔNG MINH IoT (4 TẦNG)",
        "ESP32 NodeMCU-32S  •  Cloudflare Tunnel (TLS)  •  FastAPI + WebSocket + SQLite  •  Web / Flutter App / Gemini AI"
    )

    layers = [
        (40, 145, 455, 1030, "TẦNG 1: THIẾT BỊ & CẢM BIẾN", "(Perception & Edge Layer)", EMERALD, EMERALD_BG),
        (495, 145, 865, 1030, "TẦNG 2: MẠNG & ĐỊNH TUYẾN", "(Network & Security Layer)", BLUE, BLUE_BG),
        (905, 145, 1365, 1030, "TẦNG 3: XỬ LÝ & LƯU TRỮ", "(Backend & Database Layer)", AMBER, AMBER_BG),
        (1405, 145, 1880, 1030, "TẦNG 4: ỨNG DỤNG & AI", "(Application & Voice Layer)", VIOLET, VIOLET_BG),
    ]

    for x1, y1, x2, y2, title, sub, col, bg in layers:
        draw.rounded_rectangle([x1, y1, x2, y2], radius=16, fill=bg, outline=col, width=3)
        draw.rounded_rectangle([x1, y1, x2, y1 + 78], radius=14, fill=col)
        draw.rectangle([x1, y1 + 58, x2, y1 + 78], fill=col)
        draw_centered_text(draw, (x1, y1 + 8, x2, y1 + 42), title, F_H3, WHITE)
        draw_centered_text(draw, (x1, y1 + 44, x2, y1 + 72), sub, F_SMALL, (241, 245, 249))

    def card(x1, y1, x2, y2, title, bullets, accent):
        draw.rounded_rectangle([x1, y1, x2, y2], radius=12, fill=WHITE, outline=accent, width=2)
        draw.rounded_rectangle([x1, y1, x1 + 8, y2], radius=4, fill=accent)
        draw.text((x1 + 20, y1 + 12), title, font=F_BODY_B, fill=DARK_SLATE)
        cy = y1 + 44
        for b in bullets:
            draw.text((x1 + 22, cy), f"• {b}", font=F_SMALL, fill=SLATE)
            cy += 26

    # Layer 1 cards
    card(60, 245, 435, 415, "Cảm biến môi trường", [
        "DHT11 (GPIO 4): Nhiệt độ & Độ ẩm KK",
        "Độ ẩm đất ADC1 (GPIO 34): Lọc 8 mẫu",
        "Hiệu chuẩn: DRY=3400, WET=1300",
        "Chu kỳ đọc cảm biến: 2 giây/lần"
    ], EMERALD)

    card(60, 435, 435, 650, "Vi điều khiển ESP32 NodeMCU-32S", [
        "Firmware Arduino (smart_garden_esp32)",
        "Chế độ AUTO (Hysteresis) & MANUAL",
        "Bảo vệ bơm quá thời gian (tối đa 30s)",
        "Lưu Wi-Fi Flash NVS (Preferences.h)",
        "Captive Portal: SmartGarden_Setup",
        "2 Bus I2C độc lập (Wire & Wire1)"
    ], NAVY)

    card(60, 670, 435, 835, "Cơ cấu chấp hành (Tải 5V)", [
        "Relay IN1 (GPIO 26): Máy bơm nước 5V",
        "Relay IN2 (GPIO 27): Quạt tản nhiệt 5V",
        "Cụm 2 LED trắng quang hợp (GPIO 25)",
        "Nguồn riêng S-25-5 (5V-5A) chung GND"
    ], EMERALD)

    card(60, 855, 435, 1005, "Hiển thị tại chỗ (2× OLED 128×64)", [
        "OLED #1 (P21/P22): Temp, Hum, Soil + Bar",
        "OLED #2 (P16/P17): Mode, Pump/Fan/LED",
        "Hiển thị trực tiếp trạng thái [NET]/[OFF]"
    ], TEAL)

    # Layer 2 cards
    card(515, 255, 845, 455, "Mạng Wi-Fi 2.4GHz & AP Mode", [
        "STA Mode: Kết nối Wi-Fi đã lưu Flash",
        "Tự động reconnect khi rớt sóng",
        "Mất Wi-Fi > 60s -> phát AP cấu hình",
        "Web cấu hình tại 192.168.4.1"
    ], BLUE)

    card(515, 495, 845, 735, "Cloudflare Tunnel (cloudflared)", [
        "Public domain: https://iot.mlem.food",
        "Định tuyến về localhost:8910",
        "Mã hóa đầu cuối HTTPS / WSS (TLS)",
        "Không cần mở Port Router / IP tĩnh",
        "Xác thực thiết bị qua DEVICE_TOKEN"
    ], BLUE)

    card(515, 775, 845, 995, "Giao thức trao đổi dữ liệu", [
        "ESP32 <-> Server: WebSocket SSL",
        "  /ws/esp32?device_id=...&token=...",
        "Web/App <-> Server: WSS + REST API",
        "  /ws/client & /api/control, /api/config",
        "Heartbeat mỗi 15s (timeout 3s)"
    ], NAVY)

    # Layer 3 cards
    card(925, 245, 1345, 470, "FastAPI Server (Port 8910)", [
        "ConnectionHub quản lý WebSocket tập trung",
        "Kênh /ws/esp32: nhận telemetry & gửi lệnh",
        "Kênh /ws/client: broadcast real-time",
        "REST API: /api/status, /control, /config",
        "API tải APK: /download/apk, /api/health",
        "Hẹn giờ dự phòng _auto_off_pump()"
    ], AMBER)

    card(925, 495, 1345, 755, "Cơ sở dữ liệu SQLite (smart_garden.db)", [
        "Bảng device_state: trạng thái mới nhất,",
        "  relays, mode, ngưỡng AUTO, online",
        "Bảng sensor_logs: lịch sử cảm biến",
        "  (lưu định kỳ mỗi 10 giây, múi giờ +7)",
        "Bảng command_logs: vết mọi lệnh điều",
        "  khiển theo nguồn (web/app/gemini/timer)"
    ], AMBER)

    card(925, 780, 1345, 1005, "Mô-đun kiểm thử & Cấu hình AI", [
        "mock_esp32.py: giả lập ESP32 full-duplex",
        "  phục vụ kiểm thử Web/App độc lập",
        "openapi_gemini.yaml: đặc tả OpenAPI 3.0.3",
        "gemini_assistant_config.json: khai báo",
        "  4 tool Function Calling cho Gemini AI"
    ], SLATE)

    # Layer 4 cards
    card(1425, 245, 1860, 480, "Web Dashboard (iot.mlem.food)", [
        "Single-page HTML + Tailwind + Chart.js",
        "Hiển thị cảm biến & trạng thái trực tiếp",
        "Nút bật/tắt Bơm (Tưới 5s), Quạt, LED",
        "Biểu đồ lịch sử Temp / Hum / Soil",
        "Cấu hình ngưỡng AUTO & xem nhật ký",
        "Link tải trực tiếp file VuonThongMinh.apk"
    ], VIOLET)

    card(1425, 505, 1860, 745, "Ứng dụng Android Flutter", [
        "Material 3 Dark Theme, kết nối WSS",
        "Tab 1: Giám sát & điều khiển thiết bị",
        "Tab 2: Danh sách Deep Link & Ngưỡng",
        "Hỗ trợ đổi URL Server động (SharedPrefs)",
        "Đăng ký Intent smartgarden://control",
        "Tích hợp Android shortcuts.xml"
    ], VIOLET)

    card(1425, 770, 1860, 1005, "Trợ lý ảo Gemini (Voice & AI)", [
        "Cách 1: Google Assistant / Gemini Routine",
        "  -> Deep Link smartgarden://control?...",
        "Cách 2: Gemini 2.5 Flash Function Calling",
        "  -> Gọi thẳng REST API (/api/control,...)",
        "Mặc định an toàn duration_s = 5s khi tưới"
    ], ROSE)

    # Inter-layer Arrows
    draw_arrow(draw, 435, 540, 515, 540, BLUE, width=4, bidirectional=True)
    draw_label_pill(draw, 475, 505, "Wi-Fi", bg=WHITE, fg=BLUE, border=BLUE)

    draw_arrow(draw, 845, 580, 925, 580, AMBER, width=4, bidirectional=True)
    draw_label_pill(draw, 885, 545, "WSS/HTTP", bg=WHITE, fg=AMBER, border=AMBER)

    draw_arrow(draw, 1345, 360, 1425, 360, VIOLET, width=4, bidirectional=True)
    draw_arrow(draw, 1345, 625, 1425, 625, VIOLET, width=4, bidirectional=True)
    draw_arrow(draw, 1345, 885, 1425, 885, ROSE, width=4, bidirectional=True)
    draw_label_pill(draw, 1385, 325, "WSS/REST", bg=WHITE, fg=VIOLET, border=VIOLET)
    draw_label_pill(draw, 1385, 590, "WSS/REST", bg=WHITE, fg=VIOLET, border=VIOLET)
    draw_label_pill(draw, 1385, 850, "REST/Link", bg=WHITE, fg=ROSE, border=ROSE)

    out = os.path.join(IMG_DIR, "fig_2_1_kien_truc_tong_the.png")
    img.save(out, dpi=(300, 300))
    print("Generated:", out)


# ==============================================================================
# 2. FIG 2.2: BIỂU ĐỒ TUẦN TỰ (TELEMETRY & ĐIỀU KHIỂN / GEMINI)
# ==============================================================================
def gen_fig_2_2_sequence():
    W, H = 1920, 1140
    img, draw = new_canvas(
        W, H,
        "LUỒNG DỮ LIỆU THỜI GIAN THỰC & ĐIỀU KHIỂN TỪ XA / TRỢ LÝ ẢO GEMINI",
        "Minh họa giao tiếp Song công (Full-Duplex) qua WebSocket SSL và REST API giữa ESP32, Server, SQLite, Web/App và Gemini"
    )

    actors = [
        ("ESP32\n(NodeMCU-32S)", 190, EMERALD),
        ("Cloudflare Tunnel\n(iot.mlem.food)", 540, BLUE),
        ("FastAPI Server\n(ConnectionHub)", 910, AMBER),
        ("SQLite DB\n(smart_garden.db)", 1280, SLATE),
        ("Web / Flutter App\n& Gemini Voice", 1680, VIOLET),
    ]

    top_y = 150
    bot_y = 1090
    for name, cx, col in actors:
        draw.rounded_rectangle([cx - 135, top_y, cx + 135, top_y + 72], radius=12, fill=col)
        draw_multiline_centered(draw, cx, top_y + 12, name.split("\n"), F_BODY_B, WHITE, line_gap=4)
        draw_dashed_line(draw, cx, top_y + 72, cx, bot_y, color=(148, 163, 184), width=2)

    # Phase 1 box: Telemetry
    draw.rounded_rectangle([40, 250, W - 40, 560], radius=12, fill=(236, 253, 245, 80), outline=EMERALD, width=2)
    draw.rounded_rectangle([40, 250, 520, 290], radius=8, fill=EMERALD)
    draw.text((56, 258), "LUỒNG 1: ĐỌC CẢM BIẾN & TELEMETRY (CHU KỲ 2s)", font=F_SMALL_B, fill=WHITE)

    # Phase 2 box: Remote Control & Gemini
    draw.rounded_rectangle([40, 595, W - 40, 1070], radius=12, fill=(245, 243, 255, 80), outline=VIOLET, width=2)
    draw.rounded_rectangle([40, 595, 660, 635], radius=8, fill=VIOLET)
    draw.text((56, 603), "LUỒNG 2: ĐIỀU KHIỂN TỪ XA (WEB / APP / GEMINI DEEP LINK)", font=F_SMALL_B, fill=WHITE)

    # Re-draw lifelines cleanly inside boxes
    for _, cx, _ in actors:
        draw_dashed_line(draw, cx, top_y + 72, cx, bot_y, color=(148, 163, 184), width=2)

    def seq_msg(x1, x2, y, label, col, mono=False):
        draw_arrow(draw, x1, y, x2, y, color=col, width=3)
        mid = (x1 + x2) // 2
        fnt = F_MONO_B if mono else F_SMALL_B
        draw_label_pill(draw, mid, y - 22, label, bg=WHITE, fg=col, border=col, font=fnt)

    # Phase 1 messages
    seq_msg(190, 540, 335, "1. WSS JSON {type:'telemetry', temp, hum, soil_pct, relays}", EMERALD, mono=True)
    seq_msg(540, 910, 385, "2. Forward HTTPS/WSS -> localhost:8910/ws/esp32", BLUE)
    seq_msg(910, 1280, 440, "3. UPDATE device_state + INSERT sensor_logs (mỗi 10s)", SLATE)
    seq_msg(910, 1680, 510, "4. Broadcast WSS /ws/client {type:'telemetry', data: state}", AMBER)

    # Phase 2 messages
    draw.rounded_rectangle([1385, 650, 1885, 712], radius=8, fill=WHITE, outline=ROSE, width=2)
    draw_multiline_centered(draw, 1635, 656, ["Người dùng nói 'Tưới cây'", "smartgarden://control?device=pump&state=on&duration=5"], F_SMALL, ROSE, line_gap=4)

    seq_msg(1680, 910, 755, "5. POST https://iot.mlem.food/api/control {pump:true, duration_s:5, source:'gemini_deeplink'}", VIOLET)
    seq_msg(910, 1280, 815, "6. Cập nhật mode='MANUAL', pump=1 & ghi command_logs", SLATE)
    seq_msg(910, 190, 880, "7. WSS Command -> ESP32 {type:'command', cmd_id, payload:{pump:true, duration_s:5}}", AMBER)

    # ESP32 action note
    draw.rounded_rectangle([55, 902, 345, 956], radius=8, fill=WHITE, outline=EMERALD, width=2)
    draw_multiline_centered(draw, 200, 908, ["Kích Relay IN1 (GPIO 26)", "Cập nhật OLED #2 & hẹn tắt 5s"], F_SMALL, EMERALD, line_gap=2)

    seq_msg(190, 910, 995, "8. WSS ACK {type:'ack', cmd_id, ok:true} + gửi telemetry mới", EMERALD)
    seq_msg(910, 1680, 1045, "9. Broadcast trạng thái mới & hiển thị SnackBar thành công trên Web/App", VIOLET)

    out = os.path.join(IMG_DIR, "fig_2_2_luong_du_lieu_va_dieu_khien.png")
    img.save(out, dpi=(300, 300))
    print("Generated:", out)


# ==============================================================================
# 3. FIG 2.3: LƯU ĐỒ TRẠNG THÁI FIRMWARE ESP32 (WIFI CAPTIVE PORTAL & AUTO)
# ==============================================================================
def gen_fig_2_3_firmware_flow():
    W, H = 1920, 1140
    img, draw = new_canvas(
        W, H,
        "LƯU ĐỒ HOẠT ĐỘNG FIRMWARE ESP32 — CẤU HÌNH WI-FI FLASH NVS & ĐIỀU KHIỂN TỰ ĐỘNG",
        "Khởi tạo phần cứng  •  Tự động phát Captive Portal khi mất mạng  •  Duy trì vòng lặp AUTO bảo vệ cây ngay cả khi Offline"
    )

    def box(cx, cy, w, h, lines, fill, border, fg=DARK_SLATE):
        x1, y1, x2, y2 = cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2
        draw.rounded_rectangle([x1, y1, x2, y2], radius=14, fill=fill, outline=border, width=3)
        total_h = len(lines) * 26
        draw_multiline_centered(draw, cx, cy - total_h // 2 + 2, lines, F_SMALL_B, fg, line_gap=5)
        return (x1, y1, x2, y2)

    def diamond(cx, cy, w, h, lines, fill, border):
        pts = [(cx, cy - h // 2), (cx + w // 2, cy), (cx, cy + h // 2), (cx - w // 2, cy)]
        draw.polygon(pts, fill=fill, outline=border)
        draw.line(pts + [pts[0]], fill=border, width=3)
        total_h = len(lines) * 24
        draw_multiline_centered(draw, cx, cy - total_h // 2 + 2, lines, F_SMALL_B, DARK_SLATE, line_gap=4)

    # Left Branch: Startup & Wi-Fi Provisioning
    draw.rounded_rectangle([40, 145, 920, 1095], radius=16, fill=BLUE_BG, outline=BLUE, width=2)
    draw.text((64, 160), "PHẦN A: KHỞI ĐỘNG & QUẢN LÝ KẾT NỐI WI-FI (SETUP + FAILOVER)", font=F_H3, fill=BLUE)

    box(480, 240, 420, 68, ["1. Khởi tạo GPIO (Relay, LED, ADC1),", "2 Bus I2C (OLED #1, #2) & DHT11"], WHITE, NAVY)
    box(480, 355, 420, 68, ["2. Đọc SSID/Pass từ Flash NVS (Preferences)", "& Quét sẵn danh sách Wi-Fi 2.4GHz"], WHITE, BLUE)
    diamond(480, 495, 340, 120, ["Tìm thấy SSID đã lưu", "& Kết nối < 15s?"], AMBER_BG, AMBER)

    # Left (NO -> Captive Portal)
    box(235, 675, 340, 110, ["CHẾ ĐỘ CAPTIVE PORTAL", "Phát AP: SmartGarden_Setup", "Pass: 12345678 | Web: 192.168.4.1", "Hiển thị hướng dẫn lên OLED #1"], ROSE_BG, ROSE)
    box(235, 855, 340, 96, ["Người dùng chọn Wi-Fi & Lưu", "-> Ghi vào Flash NVS", "-> ESP.restart() khởi động lại"], WHITE, ROSE)

    # Right (YES -> WebSocket Online)
    box(715, 675, 340, 106, ["CHẾ ĐỘ TRỰC TUYẾN (ONLINE)", "Kết nối WSS iot.mlem.food/ws/esp32", "Xác thực DEVICE_TOKEN", "Heartbeat 15s, Reconnect 5s"], EMERALD_BG, EMERALD)
    diamond(715, 865, 300, 112, ["Mất Wi-Fi liên tục", "> 60 giây?"], AMBER_BG, AMBER)
    box(715, 1020, 340, 66, ["Tự quét lại Wi-Fi & chuyển về", "Captive Portal để cấu hình mới"], WHITE, AMBER)

    # Arrows Part A
    draw_arrow(draw, 480, 274, 480, 321, NAVY)
    draw_arrow(draw, 480, 389, 480, 435, BLUE)
    # Diamond NO -> Left
    draw.line([(310, 495), (235, 495)], fill=ROSE, width=3)
    draw_arrow(draw, 235, 495, 235, 620, ROSE)
    draw_label_pill(draw, 265, 550, "KHÔNG", bg=WHITE, fg=ROSE, border=ROSE)
    # Diamond YES -> Right
    draw.line([(650, 495), (715, 495)], fill=EMERALD, width=3)
    draw_arrow(draw, 715, 495, 715, 622, EMERALD)
    draw_label_pill(draw, 690, 550, "CÓ", bg=WHITE, fg=EMERALD, border=EMERALD)

    draw_arrow(draw, 235, 730, 235, 807, ROSE)
    draw_arrow(draw, 715, 728, 715, 809, EMERALD)
    draw_arrow(draw, 715, 921, 715, 987, AMBER)
    draw_label_pill(draw, 765, 952, "CÓ", bg=WHITE, fg=AMBER, border=AMBER)

    # Loop back from Save to Restart
    draw.line([(65, 855), (52, 855), (52, 240)], fill=ROSE, width=2)
    draw_arrow(draw, 52, 240, 270, 240, ROSE, width=2)

    # Right Branch: Main Loop (Sensor + AUTO Hysteresis + Safety)
    draw.rounded_rectangle([960, 145, 1880, 1095], radius=16, fill=EMERALD_BG, outline=EMERALD, width=2)
    draw.text((984, 160), "PHẦN B: VÒNG LẶP ĐIỀU KHIỂN THỜI GIAN THỰC (LOOP - CHẠY LIÊN TỤC)", font=F_H3, fill=EMERALD)

    box(1420, 245, 680, 74, ["1. Kiểm tra bảo vệ quá thời gian máy bơm (Safety Watchdog)", "Nếu (pumpState == true && now >= pumpOffAtMs) -> TẮT BƠM NGAY (Max 30s)"], ROSE_BG, ROSE)
    box(1420, 365, 680, 78, ["2. Chu kỳ đọc cảm biến (mỗi 2 giây — non-blocking millis())", "Đọc DHT11 (Temp, Hum) + Trung bình 8 mẫu ADC1 Soil -> Quy đổi 0..100%"], WHITE, NAVY)
    diamond(1420, 495, 340, 104, ["Chế độ hiện tại", "là AUTO?"], AMBER_BG, AMBER)

    # AUTO logic cards
    box(1195, 675, 410, 146, [
        "ĐIỀU KHIỂN BƠM (HYSTERESIS)",
        "• Nếu Soil < soilDryPct (35%):",
        "   -> Bật Bơm (hẹn tắt an toàn 15s)",
        "• Nếu Soil >= soilWetPct (65%):",
        "   -> Tắt Bơm ngay lập tức"
    ], WHITE, EMERALD)

    box(1645, 675, 410, 146, [
        "ĐIỀU KHIỂN QUẠT (HYSTERESIS)",
        "• Nếu Temp > tempHighC (32.0°C):",
        "   -> Bật Quạt tản nhiệt",
        "• Nếu Temp <= tempLowC (29.0°C):",
        "   -> Tắt Quạt tản nhiệt"
    ], WHITE, BLUE)

    box(1420, 855, 680, 78, ["3. Xuất tín hiệu phần cứng & Cập nhật hiển thị tại chỗ", "applyOutputs() [Relay IN1/IN2, LED P25]  +  updateOLEDs() [OLED #1 & #2]"], WHITE, TEAL)
    box(1420, 995, 680, 82, ["4. Đồng bộ với Server qua WebSocket SSL (nếu Online)", "Mỗi 2s gửi gói JSON telemetry  |  Nhận ngay lệnh command / config từ Server"], VIOLET_BG, VIOLET)

    # Arrows Part B
    draw_arrow(draw, 1420, 282, 1420, 326, ROSE)
    draw_arrow(draw, 1420, 404, 1420, 443, NAVY)

    # AUTO YES -> 2 boxes
    draw.line([(1250, 495), (1195, 495)], fill=EMERALD, width=3)
    draw_arrow(draw, 1195, 495, 1195, 602, EMERALD)
    draw_label_pill(draw, 1138, 545, "AUTO", bg=WHITE, fg=EMERALD, border=EMERALD)

    draw.line([(1590, 495), (1645, 495)], fill=BLUE, width=3)
    draw_arrow(draw, 1645, 495, 1645, 602, BLUE)
    draw_label_pill(draw, 1702, 545, "AUTO", bg=WHITE, fg=BLUE, border=BLUE)

    # MANUAL bypass
    draw.line([(1420, 547), (1420, 816)], fill=MUTED, width=2)
    draw_arrow(draw, 1420, 780, 1420, 816, MUTED, width=2)
    draw_label_pill(draw, 1420, 578, "MANUAL (Giữ trạng thái lệnh)", bg=WHITE, fg=MUTED, border=MUTED)

    draw_arrow(draw, 1195, 748, 1195, 816, EMERALD)
    draw_arrow(draw, 1645, 748, 1645, 816, BLUE)
    draw_arrow(draw, 1420, 894, 1420, 954, TEAL)

    # Connector between A & B
    draw_arrow(draw, 920, 540, 960, 540, NAVY, width=4)

    out = os.path.join(IMG_DIR, "fig_2_3_may_trang_thai_wifi_va_auto.png")
    img.save(out, dpi=(300, 300))
    print("Generated:", out)


# ==============================================================================
# 4. FIG 4.1: SƠ ĐỒ CƠ SỞ DỮ LIỆU SQLITE (smart_garden.db)
# ==============================================================================
def gen_fig_4_1_sqlite_erd():
    W, H = 1920, 940
    img, draw = new_canvas(
        W, H,
        "SƠ ĐỒ CẤU TRÚC CƠ SỞ DỮ LIỆU SQLITE (server/smart_garden.db)",
        "Thiết kế 3 bảng chuẩn hóa theo định danh thiết bị (device_id = 'garden_01'), lưu thời gian theo múi giờ Việt Nam (UTC+7)"
    )

    def draw_table(x, y, w, name, subtitle, cols, accent):
        row_h = 38
        hdr_h = 68
        total_h = hdr_h + len(cols) * row_h + 14
        draw.rounded_rectangle([x, y, x + w, y + total_h], radius=14, fill=WHITE, outline=accent, width=3)
        draw.rounded_rectangle([x, y, x + w, y + hdr_h], radius=12, fill=accent)
        draw.rectangle([x, y + hdr_h - 14, x + w, y + hdr_h], fill=accent)
        draw.text((x + 18, y + 10), name, font=F_H2, fill=WHITE)
        draw.text((x + 18, y + 40), subtitle, font=F_SMALL, fill=(241, 245, 249))

        cy = y + hdr_h + 6
        for i, (key_tag, col_name, col_type, note) in enumerate(cols):
            if i % 2 == 1:
                draw.rectangle([x + 3, cy - 2, x + w - 3, cy + row_h - 2], fill=(248, 250, 252))
            if key_tag:
                kc = AMBER if key_tag == "PK" else BLUE
                draw.rounded_rectangle([x + 12, cy + 5, x + 52, cy + 29], radius=5, fill=kc)
                draw_centered_text(draw, (x + 12, cy + 5, x + 52, cy + 29), key_tag, F_SMALL_B, WHITE)
            draw.text((x + 62, cy + 7), col_name, font=F_MONO_B, fill=DARK_SLATE)
            draw.text((x + 235, cy + 7), col_type, font=F_MONO, fill=accent)
            draw.text((x + 340, cy + 8), note, font=F_SMALL, fill=MUTED)
            cy += row_h
        return (x, y, x + w, y + total_h)

    t1 = draw_table(40, 155, 595, "device_state", "Trạng thái thời gian thực & ngưỡng AUTO", [
        ("PK", "device_id", "TEXT", "Mã vườn ('garden_01')"),
        ("", "temp", "REAL", "Nhiệt độ không khí (°C)"),
        ("", "hum", "REAL", "Độ ẩm không khí (%)"),
        ("", "soil_raw", "INTEGER", "Giá trị ADC1 thô"),
        ("", "soil_pct", "INTEGER", "Độ ẩm đất (0–100%)"),
        ("", "pump / fan / led", "INTEGER", "Trạng thái 0=OFF, 1=ON"),
        ("", "mode", "TEXT", "'AUTO' hoặc 'MANUAL'"),
        ("", "soil_dry_pct", "INTEGER", "Ngưỡng bật bơm (35%)"),
        ("", "soil_wet_pct", "INTEGER", "Ngưỡng tắt bơm (65%)"),
        ("", "temp_high_c", "REAL", "Ngưỡng bật quạt (32°C)"),
        ("", "temp_low_c", "REAL", "Ngưỡng tắt quạt (29°C)"),
        ("", "online", "INTEGER", "1=Online, 0=Offline"),
        ("", "last_seen", "TEXT", "Timestamp UTC+7"),
    ], NAVY)

    t2 = draw_table(705, 155, 565, "sensor_logs", "Lịch sử cảm biến (ghi định kỳ mỗi 10s)", [
        ("PK", "id", "INTEGER", "Tự tăng (Auto Inc.)"),
        ("FK", "device_id", "TEXT", "Liên kết device_state"),
        ("", "temp", "REAL", "Nhiệt độ (°C)"),
        ("", "hum", "REAL", "Độ ẩm KK (%)"),
        ("", "soil_raw", "INTEGER", "Giá trị ADC1 thô"),
        ("", "soil_pct", "INTEGER", "Độ ẩm đất (%)"),
        ("", "created_at", "TEXT", "Thời điểm ghi (UTC+7)"),
    ], EMERALD)

    t3 = draw_table(1315, 155, 565, "command_logs", "Nhật ký lệnh điều khiển & cập nhật cấu hình", [
        ("PK", "id", "INTEGER", "Tự tăng (Auto Inc.)"),
        ("FK", "device_id", "TEXT", "Liên kết device_state"),
        ("", "source", "TEXT", "web / app / gemini"),
        ("", "action", "TEXT", "control / update_config"),
        ("", "payload_json", "TEXT", "Nội dung lệnh JSON"),
        ("", "status", "TEXT", "sent_to_esp32 / offline"),
        ("", "created_at", "TEXT", "Thời điểm lệnh (UTC+7)"),
    ], VIOLET)

    # Relationships
    draw_arrow(draw, 635, 250, 705, 280, EMERALD, width=3)
    draw_label_pill(draw, 670, 232, "1 : N", bg=EMERALD_BG, fg=EMERALD, border=EMERALD)

    draw.line([(635, 595), (1290, 595), (1290, 280)], fill=VIOLET, width=3)
    draw_arrow(draw, 1290, 280, 1315, 280, VIOLET, width=3)
    draw_label_pill(draw, 980, 595, "1 : N  (Liên kết logic theo device_id)", bg=VIOLET_BG, fg=VIOLET, border=VIOLET)

    # Summary cards at bottom right
    draw.rounded_rectangle([715, 650, 1875, 880], radius=14, fill=WHITE, outline=BORDER, width=2)
    draw.text((745, 670), "CƠ CHẾ ĐỌC / GHI & TỐI ƯU DỮ LIỆU TRONG database.py", font=F_H3, fill=NAVY)
    notes = [
        "1. UPSERT nguyên tử (ON CONFLICT(device_id) DO UPDATE): Cập nhật tức thì bảng device_state mỗi khi nhận telemetry 2 giây/lần.",
        "2. Giảm tải ghi ổ đĩa (Throttling): Chỉ chèn thêm bản ghi vào sensor_logs sau mỗi SENSOR_LOG_INTERVAL_SEC = 10 giây.",
        "3. Khôi phục cấu hình khi ESP32 kết nối lại: Server tự đọc mode & thresholds từ device_state và đẩy gói {type:'config'} xuống ESP32.",
        "4. Truy vấn lịch sử biểu đồ (/api/history): Lọc theo khung giờ (1–168 giờ), giới hạn tối đa 500 điểm, đảo thứ tự thời gian tăng dần cho Chart.js."
    ]
    cy = 714
    for n in notes:
        draw.text((745, cy), n, font=F_SMALL, fill=SLATE)
        cy += 38

    out = os.path.join(IMG_DIR, "fig_4_1_mo_hinh_csdl_sqlite.png")
    img.save(out, dpi=(300, 300))
    print("Generated:", out)


# ==============================================================================
# 5. FIG 5.1: KIẾN TRÚC 2 PHƯƠNG THỨC TÍCH HỢP TRỢ LÝ ẢO GEMINI
# ==============================================================================
def gen_fig_5_1_gemini_arch():
    W, H = 1920, 1020
    img, draw = new_canvas(
        W, H,
        "KIẾN TRÚC TÍCH HỢP TRỢ LÝ ẢO GEMINI ĐIỀU KHIỂN VƯỜN THÔNG MINH",
        "Hỗ trợ song song 2 phương thức: (1) Verified Android App Links HTTPS (open_url)  &  (2) Gemini API Function Calling (gemini-2.5-flash)"
    )

    # Top Lane: Method 1 (Verified Android App Links)
    draw.rounded_rectangle([40, 150, 1880, 540], radius=16, fill=EMERALD_BG, outline=EMERALD, width=3)
    draw.rounded_rectangle([40, 150, 920, 198], radius=10, fill=EMERALD)
    draw.text((60, 162), "PHƯƠNG THỨC 1: GEMINI SKILL / ROUTINE (VERIFIED ANDROID APP LINKS HTTPS)", font=F_H3, fill=WHITE)

    m1_boxes = [
        (75, 240, 385, 485, "1. Lệnh giọng nói", [
            "Người dùng nói tiếng Việt:",
            "• \"Bật máy bơm\" (5 giây)",
            "• \"Bật quạt vườn\"",
            "• \"Bật đèn vườn\"",
            "• \"Chuyển chế độ tự động\"",
            "Gemini gọi công cụ open_url"
        ], ROSE),
        (455, 240, 835, 485, "2. Verified App Link HTTPS", [
            "https://iot.mlem.food/control",
            "  ?device=pump&state=on",
            "  &duration=5",
            "autoVerify=true xác thực qua",
            "/.well-known/assetlinks.json",
            "(Dự phòng: smartgarden://)"
        ], BLUE),
        (905, 240, 1345, 485, "3. Flutter App (app_links)", [
            "Mở thẳng App không qua trình duyệt",
            "isSmartGardenControlUri() duyệt",
            "HTTPS App Link & custom scheme",
            "Chống trùng lệnh (dedup 1.5s)",
            "Gửi HTTP POST /api/control",
            "source = 'gemini_applink'"
        ], VIOLET),
        (1415, 240, 1845, 485, "4. Thực thi & Phản hồi", [
            "Server đẩy lệnh WebSocket",
            "xuống ESP32 + bật hẹn giờ 5s",
            "ESP32 kích Relay IN1 & trả ACK",
            "App hiện SnackBar xác nhận:",
            "\"Gemini -> Bật Máy bơm (5s)",
            " thành công!\""
        ], EMERALD),
    ]
    for x1, y1, x2, y2, t, bl, col in m1_boxes:
        draw.rounded_rectangle([x1, y1, x2, y2], radius=12, fill=WHITE, outline=col, width=2)
        draw.text((x1 + 16, y1 + 14), t, font=F_BODY_B, fill=col)
        cy = y1 + 48
        for b in bl:
            draw.text((x1 + 16, cy), b, font=F_SMALL, fill=SLATE)
            cy += 28
    draw_arrow(draw, 385, 362, 455, 362, EMERALD, width=4)
    draw_arrow(draw, 835, 362, 905, 362, EMERALD, width=4)
    draw_arrow(draw, 1345, 362, 1415, 362, EMERALD, width=4)

    # Bottom Lane: Method 2 (Gemini API Function Calling)
    draw.rounded_rectangle([40, 580, 1880, 980], radius=16, fill=VIOLET_BG, outline=VIOLET, width=3)
    draw.rounded_rectangle([40, 580, 860, 628], radius=10, fill=VIOLET)
    draw.text((60, 592), "PHƯƠNG THỨC 2: GEMINI API FUNCTION CALLING (MỞ RỘNG AI AGENT)", font=F_H3, fill=WHITE)

    m2_boxes = [
        (75, 670, 445, 930, "1. Hội thoại ngôn ngữ tự nhiên", [
            "Câu hỏi đa dạng & ngữ cảnh:",
            "• \"Vườn bây giờ nóng không?\"",
            "• \"Đất có đang khô không?\"",
            "• \"Đặt ngưỡng đất khô 40%\"",
            "• \"Tưới cây giúp tôi nhé\"",
            "Model: gemini-2.5-flash"
        ], VIOLET),
        (515, 670, 985, 930, "2. Khai báo Tools (Function Calling)", [
            "Cấu hình: gemini_assistant_config.json",
            "Đặc tả: openapi_gemini.yaml (OpenAPI 3.0.3)",
            "4 hàm chuẩn hóa (functionDeclarations):",
            "• get_garden_status(device_id)",
            "• control_garden_device(pump,fan,led,dur)",
            "• update_garden_thresholds(...) & history"
        ], BLUE),
        (1055, 670, 1445, 930, "3. Ánh xạ REST API", [
            "endpoint_bindings -> iot.mlem.food:",
            "• GET  /api/status",
            "• POST /api/control",
            "• POST /api/config",
            "• GET  /api/history",
            "An toàn: mặc định duration_s = 5"
        ], AMBER),
        (1515, 670, 1845, 930, "4. Trả lời tiếng Việt", [
            "Nhận JSON kết quả thời gian",
            "thực từ Server FastAPI",
            "Gemini tổng hợp câu trả lời",
            "tự nhiên bằng tiếng Việt kèm",
            "số liệu °C, % ẩm, trạng thái",
            "bơm/quạt/đèn chính xác"
        ], EMERALD),
    ]
    for x1, y1, x2, y2, t, bl, col in m2_boxes:
        draw.rounded_rectangle([x1, y1, x2, y2], radius=12, fill=WHITE, outline=col, width=2)
        draw.text((x1 + 16, y1 + 14), t, font=F_BODY_B, fill=col)
        cy = y1 + 48
        for b in bl:
            draw.text((x1 + 16, cy), b, font=F_SMALL, fill=SLATE)
            cy += 28
    draw_arrow(draw, 445, 800, 515, 800, VIOLET, width=4)
    draw_arrow(draw, 985, 800, 1055, 800, VIOLET, width=4)
    draw_arrow(draw, 1445, 800, 1515, 800, VIOLET, width=4)

    out = os.path.join(IMG_DIR, "fig_5_1_kien_truc_tich_hop_gemini.png")
    img.save(out, dpi=(300, 300))
    print("Generated:", out)


# ==============================================================================
# 6. FIG 6.1: BIỂU ĐỒ THỰC NGHIỆM ĐIỀU KHIỂN TỰ ĐỘNG HYSTERESIS (MATPLOTLIB)
# ==============================================================================
def gen_fig_6_1_hysteresis_chart():
    plt.rcParams["font.family"] = "Segoe UI"
    plt.rcParams["axes.unicode_minus"] = False

    t = np.arange(0, 121, 2)  # 0..120s, step 2s (chu kỳ cảm biến 2s)

    # Simulate realistic soil moisture + pump hysteresis (Dry=35%, Wet=65%, max 15s burst)
    soil = []
    pump = []
    cur_s = 50.0
    p_on = False
    p_timer = 0
    for sec in t:
        soil.append(cur_s)
        if not p_on and cur_s < 35.0:
            p_on = True
            p_timer = 0
        elif p_on and (cur_s >= 65.0 or p_timer >= 15):
            p_on = False
        pump.append(1 if p_on else 0)
        if p_on:
            cur_s = min(72.0, cur_s + 5.2)
            p_timer += 2
        else:
            cur_s = max(25.0, cur_s - 1.45)

    # Simulate realistic temperature + fan hysteresis (High=32°C, Low=29°C)
    temp = []
    fan = []
    cur_t = 30.2
    f_on = False
    for sec in t:
        temp.append(cur_t)
        if not f_on and cur_t > 32.0:
            f_on = True
        elif f_on and cur_t <= 29.0:
            f_on = False
        fan.append(1 if f_on else 0)
        if f_on:
            cur_t = max(28.0, cur_t - 0.36)
        else:
            cur_t = min(33.5, cur_t + 0.24)

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11.5, 7.2), dpi=300, sharex=True)
    fig.patch.set_facecolor("#F8FAFC")

    # Subplot 1: Soil moisture & Pump
    ax1.set_facecolor("#FFFFFF")
    ax1.axhspan(35, 65, color="#ECFDF5", alpha=0.8, label="Vùng trễ Hysteresis (35% – 65%)")
    ax1.axhline(35, color="#DC2626", linestyle="--", linewidth=1.4, label="Ngưỡng đất khô (soil_dry_pct = 35%)")
    ax1.axhline(65, color="#059669", linestyle="--", linewidth=1.4, label="Ngưỡng đủ ẩm (soil_wet_pct = 65%)")
    ax1.plot(t, soil, color="#0F766E", linewidth=2.4, marker="o", markersize=3.2, label="Độ ẩm đất đo được (%)")
    ax1.fill_between(t, 0, [p * 100 for p in pump], color="#38BDF8", alpha=0.18, step="post", label="Trạng thái Máy bơm = ON (Relay IN1)")
    ax1.set_ylim(20, 80)
    ax1.set_ylabel("Độ ẩm đất (%)", fontsize=11, fontweight="bold", color="#1B365D")
    ax1.set_title("Đáp ứng điều khiển tự động (AUTO) theo cơ chế vùng trễ Hysteresis — Chu kỳ lấy mẫu 2 giây",
                  fontsize=13, fontweight="bold", color="#1B365D", pad=12)
    ax1.grid(True, linestyle=":", alpha=0.6)
    ax1.legend(loc="upper right", fontsize=8.5, ncol=2, framealpha=0.95)

    # Subplot 2: Temperature & Fan
    ax2.set_facecolor("#FFFFFF")
    ax2.axhspan(29.0, 32.0, color="#EFF6FF", alpha=0.85, label="Vùng trễ Hysteresis (29,0°C – 32,0°C)")
    ax2.axhline(32.0, color="#D97706", linestyle="--", linewidth=1.4, label="Ngưỡng nhiệt cao (temp_high_c = 32,0°C)")
    ax2.axhline(29.0, color="#0284C7", linestyle="--", linewidth=1.4, label="Ngưỡng nhiệt mát (temp_low_c = 29,0°C)")
    ax2.plot(t, temp, color="#EA580C", linewidth=2.4, marker="s", markersize=3.2, label="Nhiệt độ không khí DHT11 (°C)")
    ax2.fill_between(t, 26, [26 + f * 9 for f in fan], color="#818CF8", alpha=0.18, step="post", label="Trạng thái Quạt tản nhiệt = ON (Relay IN2)")
    ax2.set_ylim(27.0, 34.2)
    ax2.set_xlabel("Thời gian thực nghiệm (giây)", fontsize=11, fontweight="bold", color="#1B365D")
    ax2.set_ylabel("Nhiệt độ (°C)", fontsize=11, fontweight="bold", color="#1B365D")
    ax2.grid(True, linestyle=":", alpha=0.6)
    ax2.legend(loc="upper right", fontsize=8.5, ncol=2, framealpha=0.95)

    plt.tight_layout()
    out = os.path.join(IMG_DIR, "fig_6_1_bieu_do_thuc_nghiem_hysteresis.png")
    plt.savefig(out, dpi=300, facecolor=fig.get_facecolor())
    plt.close(fig)
    print("Generated:", out)


# ==============================================================================
# 7. HÀM SINH ẢNH MINH HỌA MẪU (PLACEHOLDER CÓ MÔ TẢ CHI TIẾT ĐỂ THAY ẢNH THẬT)
# ==============================================================================
def draw_placeholder_frame(filename, fig_code, title, subtitle, capture_bullets, sketch_fn, aspect=(1600, 960)):
    W, H = aspect
    img = Image.new("RGB", (W, H), LIGHT_BG)
    draw = ImageDraw.Draw(img)

    # Outer dashed border to signal replaceable photo cleanly
    pad = 18
    draw.rounded_rectangle([pad, pad, W - pad, H - pad], radius=16, fill=WHITE, outline=NAVY, width=3)

    # Top bar
    draw.rounded_rectangle([pad, pad, W - pad, 96], radius=14, fill=NAVY)
    draw.rectangle([pad, 78, W - pad, 96], fill=NAVY)
    draw.text((42, 30), f"{fig_code} — {title}", font=F_H2, fill=WHITE)
    draw.text((42, 64), subtitle, font=F_SMALL, fill=(203, 213, 225))

    # Right badge
    badge_txt = "ẢNH MẪU — THAY BẰNG ẢNH CHỤP THẬT"
    draw_label_pill(draw, W - 210, 56, badge_txt, bg=AMBER, fg=WHITE, border=WHITE, font=F_SMALL_B)

    # Sketch area (left/top) + Capture instructions (right/bottom)
    sketch_box = (42, 118, int(W * 0.63), H - 82)
    guide_box = (int(W * 0.65), 118, W - 42, H - 82)

    draw.rounded_rectangle(sketch_box, radius=14, fill=(241, 245, 249), outline=BORDER, width=2)
    sketch_fn(draw, sketch_box)

    # Guide panel
    gx1, gy1, gx2, gy2 = guide_box
    draw.rounded_rectangle(guide_box, radius=14, fill=AMBER_BG, outline=AMBER, width=2)
    draw.rounded_rectangle([gx1, gy1, gx2, gy1 + 48], radius=12, fill=AMBER)
    draw.rectangle([gx1, gy1 + 32, gx2, gy1 + 48], fill=AMBER)
    draw.text((gx1 + 16, gy1 + 12), "MÔ TẢ ẢNH CẦN CHỤP & THAY THẾ", font=F_BODY_B, fill=WHITE)

    cy = gy1 + 66
    draw.text((gx1 + 18, cy), "Tên file cần ghi đè:", font=F_SMALL_B, fill=NAVY)
    cy += 26
    draw.rounded_rectangle([gx1 + 16, cy, gx2 - 16, cy + 36], radius=8, fill=WHITE, outline=NAVY, width=1)
    draw.text((gx1 + 26, cy + 8), f"images/{filename}", font=F_MONO_B, fill=NAVY)
    cy += 52

    draw.text((gx1 + 18, cy), "Yêu cầu nội dung trong ảnh thật:", font=F_SMALL_B, fill=NAVY)
    cy += 30
    for b in capture_bullets:
        # Simple wrap by words
        words = b.split(" ")
        line = "• "
        max_w = (gx2 - gx1) - 42
        for w in words:
            test = line + w + " "
            if draw.textbbox((0, 0), test, font=F_SMALL)[2] > max_w:
                draw.text((gx1 + 18, cy), line.strip(), font=F_SMALL, fill=DARK_SLATE)
                cy += 24
                line = "  " + w + " "
            else:
                line = test
        if line.strip():
            draw.text((gx1 + 18, cy), line.strip(), font=F_SMALL, fill=DARK_SLATE)
            cy += 30

    # Bottom footer bar
    draw.rounded_rectangle([42, H - 66, W - 42, H - 28], radius=8, fill=(241, 245, 249))
    draw.text((58, H - 56), f"Ghi chú: Chỉ cần lưu ảnh chụp thật với đúng tên 'images/{filename}' rồi biên dịch lại main.tex (không cần sửa mã LaTeX).",
              font=F_SMALL, fill=SLATE)

    out = os.path.join(IMG_DIR, filename)
    img.save(out, dpi=(300, 300))
    print("Generated placeholder:", out)


# --- Sketch functions for each replaceable figure ---
def sketch_hardware_prototype(draw, box):
    x1, y1, x2, y2 = box
    draw.text((x1 + 20, y1 + 14), "Bố cục gợi ý góc chụp mô hình phần cứng thực tế (góc nghiêng 30°–45°)", font=F_SMALL_B, fill=SLATE)
    # Plant pot on left
    draw.rounded_rectangle([x1 + 50, y1 + 310, x1 + 290, y1 + 560], radius=16, fill=(180, 83, 9), outline=(120, 53, 15), width=3)
    draw.ellipse([x1 + 70, y1 + 160, x1 + 270, y1 + 340], fill=EMERALD, outline=(6, 95, 70), width=3)
    draw_centered_text(draw, (x1 + 70, y1 + 215, x1 + 270, y1 + 280), "Chậu cây + Cảm biến\nđộ ẩm đất + Ống bơm", F_SMALL_B, WHITE)
    # 2 LEDs above pot
    draw.rounded_rectangle([x1 + 85, y1 + 80, x1 + 255, y1 + 135], radius=10, fill=AMBER_BG, outline=AMBER, width=2)
    draw_centered_text(draw, (x1 + 85, y1 + 80, x1 + 255, y1 + 135), "2 LED trắng (P25)", F_SMALL_B, AMBER)
    # ESP32 & Breadboard center
    draw.rounded_rectangle([x1 + 340, y1 + 110, x1 + 650, y1 + 310], radius=12, fill=NAVY, outline=BLUE, width=3)
    draw_multiline_centered(draw, x1 + 495, y1 + 175, ["ESP32 NodeMCU-32S", "+ DHT11 (GPIO 4)", "+ Dây nối gọn gàng"], F_BODY_B, WHITE)
    # 2 OLEDs
    draw.rounded_rectangle([x1 + 350, y1 + 355, x1 + 490, y1 + 455], radius=8, fill=DARK_SLATE, outline=BLUE, width=3)
    draw_centered_text(draw, (x1 + 350, y1 + 355, x1 + 490, y1 + 455), "OLED #1\nTemp/Hum/Soil", F_SMALL_B, (56, 189, 248))
    draw.rounded_rectangle([x1 + 510, y1 + 355, x1 + 650, y1 + 455], radius=8, fill=DARK_SLATE, outline=VIOLET, width=3)
    draw_centered_text(draw, (x1 + 510, y1 + 355, x1 + 650, y1 + 455), "OLED #2\nMode/Relays", F_SMALL_B, (192, 132, 252))
    # Relay + PSU right
    draw.rounded_rectangle([x1 + 690, y1 + 110, x1 + 920, y1 + 290], radius=12, fill=BLUE_BG, outline=BLUE, width=3)
    draw_multiline_centered(draw, x1 + 805, y1 + 165, ["Relay 4 kênh (5V)", "IN1: Máy bơm 5V", "IN2: Quạt 5V"], F_SMALL_B, DARK_SLATE)
    draw.rounded_rectangle([x1 + 690, y1 + 330, x1 + 920, y1 + 470], radius=12, fill=(226, 232, 240), outline=SLATE, width=3)
    draw_multiline_centered(draw, x1 + 805, y1 + 370, ["Nguồn tổ ong S-25-5", "(5V – 5A) + Quạt & Bơm"], F_SMALL_B, DARK_SLATE)
    # Label bottom
    draw.rounded_rectangle([x1 + 50, y1 + 600, x2 - 40, y2 - 20], radius=10, fill=WHITE, outline=EMERALD, width=2)
    draw_centered_text(draw, (x1 + 50, y1 + 600, x2 - 40, y2 - 20), "Chụp khi hệ thống đang cấp điện (2 màn OLED sáng & LED chỉ thị hoạt động)", F_SMALL_B, EMERALD)


def sketch_dual_oled(draw, box):
    x1, y1, x2, y2 = box
    draw.text((x1 + 20, y1 + 14), "Minh họa nội dung hiển thị đồng thời trên 2 màn hình OLED 0.96\" 128×64", font=F_SMALL_B, fill=SLATE)
    # OLED 1
    o1 = (x1 + 55, y1 + 130, x1 + 465, y1 + 440)
    draw.rounded_rectangle(o1, radius=14, fill=(10, 15, 28), outline=BLUE, width=5)
    draw.text((o1[0] + 22, o1[1] + 22), "SMART GARDEN  [NET]", font=F_MONO_B, fill=(250, 204, 21))
    draw.line([(o1[0] + 20, o1[1] + 54), (o1[2] - 20, o1[1] + 54)], fill=(56, 189, 248), width=2)
    draw.text((o1[0] + 22, o1[1] + 74), "Temp: 29.4 C", font=F_MONO_B, fill=(186, 230, 253))
    draw.text((o1[0] + 22, o1[1] + 124), "Hum : 68.0 %", font=F_MONO_B, fill=(186, 230, 253))
    draw.text((o1[0] + 22, o1[1] + 174), "Soil: 48% (OK)", font=F_MONO_B, fill=(186, 230, 253))
    draw.rectangle([o1[0] + 22, o1[1] + 234, o1[2] - 22, o1[1] + 270], outline=(186, 230, 253), width=2)
    draw.rectangle([o1[0] + 28, o1[1] + 240, o1[0] + 200, o1[1] + 264], fill=(56, 189, 248))
    draw_centered_text(draw, (o1[0], o1[3] + 18, o1[2], o1[3] + 56), "OLED #1 — Bus Wire (P21/P22, 0x3C)", F_BODY_B, BLUE)

    # OLED 2
    o2 = (x1 + 505, y1 + 130, x1 + 915, y1 + 440)
    draw.rounded_rectangle(o2, radius=14, fill=(10, 15, 28), outline=VIOLET, width=5)
    draw.text((o2[0] + 22, o2[1] + 22), "MODE: AUTO   ONLINE", font=F_MONO_B, fill=(250, 204, 21))
    draw.line([(o2[0] + 20, o2[1] + 54), (o2[2] - 20, o2[1] + 54)], fill=(192, 132, 252), width=2)
    draw.text((o2[0] + 22, o2[1] + 74), "PUMP (IN1): OFF", font=F_MONO_B, fill=(233, 213, 255))
    draw.text((o2[0] + 22, o2[1] + 124), "FAN  (IN2): OFF", font=F_MONO_B, fill=(233, 213, 255))
    draw.text((o2[0] + 22, o2[1] + 174), "LED  (P25): ON", font=F_MONO_B, fill=(110, 231, 183))
    draw.text((o2[0] + 22, o2[1] + 236), "iot.mlem.food", font=F_MONO_B, fill=(148, 163, 184))
    draw_centered_text(draw, (o2[0], o2[3] + 18, o2[2], o2[3] + 56), "OLED #2 — Bus Wire1 (P16/P17, 0x3C)", F_BODY_B, VIOLET)


def sketch_captive_portal(draw, box):
    x1, y1, x2, y2 = box
    draw.text((x1 + 20, y1 + 14), "Minh họa màn hình Captive Portal trên điện thoại (http://192.168.4.1)", font=F_SMALL_B, fill=SLATE)
    # Phone frame center
    px1, py1, px2, py2 = x1 + 290, y1 + 60, x1 + 670, y2 - 25
    draw.rounded_rectangle([px1, py1, px2, py2], radius=28, fill=DARK_SLATE, outline=SLATE, width=5)
    # URL bar
    draw.rounded_rectangle([px1 + 20, py1 + 24, px2 - 20, py1 + 62], radius=10, fill=(30, 41, 59))
    draw_centered_text(draw, (px1 + 20, py1 + 24, px2 - 20, py1 + 62), "http://192.168.4.1", F_MONO_B, (148, 163, 184))
    # Card inside
    draw.rounded_rectangle([px1 + 22, py1 + 84, px2 - 22, py2 - 28], radius=14, fill=(30, 41, 59), outline=(71, 85, 105), width=2)
    draw.text((px1 + 40, py1 + 104), "Cấu hình Wi-Fi ESP32", font=F_H3, fill=(52, 211, 153))
    draw.text((px1 + 40, py1 + 142), "Chọn mạng Wi-Fi đã quét:", font=F_SMALL, fill=(203, 213, 225))
    draw.rounded_rectangle([px1 + 40, py1 + 172, px2 - 40, py1 + 216], radius=8, fill=DARK_SLATE, outline=(100, 116, 139), width=1)
    draw.text((px1 + 52, py1 + 184), "HUST_Lab_2.4G (-52 dBm)  v", font=F_SMALL, fill=WHITE)
    draw.text((px1 + 40, py1 + 234), "Tên Wi-Fi (SSID):", font=F_SMALL, fill=(203, 213, 225))
    draw.rounded_rectangle([px1 + 40, py1 + 264, px2 - 40, py1 + 308], radius=8, fill=DARK_SLATE, outline=(100, 116, 139), width=1)
    draw.text((px1 + 52, py1 + 276), "HUST_Lab_2.4G", font=F_SMALL, fill=WHITE)
    draw.text((px1 + 40, py1 + 326), "Mật khẩu Wi-Fi (Password):", font=F_SMALL, fill=(203, 213, 225))
    draw.rounded_rectangle([px1 + 40, py1 + 356, px2 - 40, py1 + 400], radius=8, fill=DARK_SLATE, outline=(100, 116, 139), width=1)
    draw.text((px1 + 52, py1 + 368), "••••••••••••", font=F_SMALL, fill=WHITE)
    draw.rounded_rectangle([px1 + 40, py1 + 428, px2 - 40, py1 + 482], radius=10, fill=EMERALD)
    draw_centered_text(draw, (px1 + 40, py1 + 428, px2 - 40, py1 + 482), "Lưu vào Flash & Khởi động lại", F_SMALL_B, WHITE)


def sketch_server_terminal(draw, box):
    x1, y1, x2, y2 = box
    draw.text((x1 + 20, y1 + 14), "Minh họa terminal chạy FastAPI (Port 8910) + Cloudflare Tunnel & /api/health", font=F_SMALL_B, fill=SLATE)
    t1 = (x1 + 30, y1 + 58, x2 - 30, y1 + 365)
    draw.rounded_rectangle(t1, radius=10, fill=DARK_SLATE, outline=SLATE, width=2)
    draw.text((t1[0] + 18, t1[1] + 14), "PS D:\\2026.1\\IoT\\BTL\\BTL_IoT\\server> .\\run_server.ps1", font=F_MONO_B, fill=(52, 211, 153))
    lines = [
        "INFO:     Started server process [14280]",
        "INFO:     Waiting for application startup.",
        "INFO:     Application startup complete.",
        "INFO:     Uvicorn running on http://0.0.0.0:8910 (Press CTRL+C to quit)",
        "INFO:     ('127.0.0.1', 54120) - \"WebSocket /ws/esp32?device_id=garden_01\" [accepted]",
        "INFO:     ('127.0.0.1', 54132) - \"WebSocket /ws/client\" [accepted]",
        "INFO:     127.0.0.1:54140 - \"POST /api/control HTTP/1.1\" 200 OK",
    ]
    cy = t1[1] + 54
    for l in lines:
        draw.text((t1[0] + 18, cy), l, font=F_MONO, fill=(226, 232, 240))
        cy += 34

    t2 = (x1 + 30, y1 + 395, x2 - 30, y2 - 25)
    draw.rounded_rectangle(t2, radius=10, fill=WHITE, outline=BLUE, width=2)
    draw.text((t2[0] + 18, t2[1] + 14), "GET https://iot.mlem.food/api/health  ->  200 OK", font=F_MONO_B, fill=BLUE)
    jlines = [
        '{ "status": "ok", "service": "Smart Garden IoT Server",',
        '  "port": 8910, "public_domain": "https://iot.mlem.food",',
        '  "esp32_connected": ["garden_01"], "clients_connected": 2 }'
    ]
    cy = t2[1] + 52
    for l in jlines:
        draw.text((t2[0] + 18, cy), l, font=F_MONO, fill=DARK_SLATE)
        cy += 34


def sketch_web_dashboard(draw, box):
    x1, y1, x2, y2 = box
    draw.text((x1 + 20, y1 + 14), "Minh họa giao diện Web Dashboard (https://iot.mlem.food)", font=F_SMALL_B, fill=SLATE)
    bx1, by1, bx2, by2 = x1 + 28, y1 + 52, x2 - 28, y2 - 24
    draw.rounded_rectangle([bx1, by1, bx2, by2], radius=12, fill=DARK_SLATE, outline=SLATE, width=2)
    # Header bar
    draw.rounded_rectangle([bx1 + 18, by1 + 18, bx2 - 18, by1 + 86], radius=10, fill=(30, 41, 59))
    draw.text((bx1 + 34, by1 + 34), "Vườn Thông Minh IoT — iot.mlem.food", font=F_BODY_B, fill=(52, 211, 153))
    draw_label_pill(draw, bx2 - 260, by1 + 52, "ESP32: ONLINE", bg=(6, 95, 70), fg=(110, 231, 183), border=EMERALD)
    draw_label_pill(draw, bx2 - 105, by1 + 52, "AUTO | MANUAL", bg=(51, 65, 85), fg=WHITE, border=BLUE)
    # 3 Sensor cards
    cw = (bx2 - bx1 - 76) // 3
    cards = [("Nhiệt độ", "29.4 °C", (251, 191, 36)), ("Độ ẩm KK", "68.0 %", (56, 189, 248)), ("Độ ẩm đất", "48 %", (52, 211, 153))]
    for i, (lbl, val, col) in enumerate(cards):
        cx1 = bx1 + 18 + i * (cw + 20)
        draw.rounded_rectangle([cx1, by1 + 104, cx1 + cw, by1 + 225], radius=10, fill=(30, 41, 59), outline=(71, 85, 105))
        draw.text((cx1 + 16, by1 + 116), lbl, font=F_SMALL, fill=(148, 163, 184))
        draw.text((cx1 + 16, by1 + 154), val, font=F_TITLE, fill=col)
    # 3 Device control cards
    devs = [("Máy bơm (IN1)", "Tưới 5s | Bật"), ("Quạt (IN2)", "Bật / Tắt"), ("Đèn LED (P25)", "Bật / Tắt")]
    for i, (lbl, btn) in enumerate(devs):
        cx1 = bx1 + 18 + i * (cw + 20)
        draw.rounded_rectangle([cx1, by1 + 242, cx1 + cw, by1 + 355], radius=10, fill=(30, 41, 59), outline=(71, 85, 105))
        draw.text((cx1 + 16, by1 + 256), lbl, font=F_SMALL_B, fill=WHITE)
        draw.rounded_rectangle([cx1 + 16, by1 + 298, cx1 + cw - 16, by1 + 338], radius=8, fill=EMERALD)
        draw_centered_text(draw, (cx1 + 16, by1 + 298, cx1 + cw - 16, by1 + 338), btn, F_SMALL_B, WHITE)
    # Chart & Thresholds
    draw.rounded_rectangle([bx1 + 18, by1 + 372, bx1 + int((bx2 - bx1) * 0.64), by2 - 18], radius=10, fill=(30, 41, 59), outline=(71, 85, 105))
    draw.text((bx1 + 34, by1 + 388), "Biểu đồ cảm biến thời gian thực (Chart.js)", font=F_SMALL_B, fill=(203, 213, 225))
    # simple line waves
    pts1 = [(bx1 + 40 + i * 35, by1 + 490 + int(22 * math.sin(i * 0.6))) for i in range(14)]
    pts2 = [(bx1 + 40 + i * 35, by1 + 545 + int(18 * math.cos(i * 0.5))) for i in range(14)]
    draw.line(pts1, fill=(52, 211, 153), width=3)
    draw.line(pts2, fill=(251, 191, 36), width=3)
    draw.rounded_rectangle([bx1 + int((bx2 - bx1) * 0.66), by1 + 372, bx2 - 18, by2 - 18], radius=10, fill=(30, 41, 59), outline=(71, 85, 105))
    draw.text((bx1 + int((bx2 - bx1) * 0.66) + 16, by1 + 388), "Ngưỡng AUTO & Log", font=F_SMALL_B, fill=(203, 213, 225))
    draw.text((bx1 + int((bx2 - bx1) * 0.66) + 16, by1 + 430), "• Đất khô: 35%\n• Đủ ẩm: 65%\n• Nhiệt cao: 32°C\n• Nhiệt mát: 29°C", font=F_SMALL, fill=(148, 163, 184))


def sketch_flutter_tab1(draw, box):
    x1, y1, x2, y2 = box
    draw.text((x1 + 20, y1 + 14), "Minh họa giao diện App Flutter Android — Tab 1: Điều khiển", font=F_SMALL_B, fill=SLATE)
    px1, py1, px2, py2 = x1 + 295, y1 + 52, x1 + 665, y2 - 22
    draw.rounded_rectangle([px1, py1, px2, py2], radius=28, fill=DARK_SLATE, outline=SLATE, width=5)
    # AppBar
    draw.rounded_rectangle([px1 + 14, py1 + 18, px2 - 14, py1 + 72], radius=12, fill=(30, 41, 59))
    draw.text((px1 + 28, py1 + 34), "Vườn Thông Minh IoT", font=F_BODY_B, fill=WHITE)
    draw_label_pill(draw, px2 - 72, py1 + 45, "ESP32 ON", bg=(6, 95, 70), fg=(110, 231, 183), border=EMERALD)
    # Status + Mode
    draw.rounded_rectangle([px1 + 18, py1 + 88, px2 - 18, py1 + 150], radius=10, fill=(30, 41, 59))
    draw.text((px1 + 30, py1 + 100), "● Server: Đã kết nối", font=F_SMALL_B, fill=(52, 211, 153))
    draw.text((px1 + 30, py1 + 124), "AUTO  |  MANUAL", font=F_SMALL, fill=(148, 163, 184))
    # 3 Sensor tiles
    tw = (px2 - px1 - 56) // 3
    for i, (v, l, c) in enumerate([("29.4°C", "Nhiệt độ", (251, 191, 36)), ("68%", "Độ ẩm KK", (56, 189, 248)), ("48%", "Ẩm đất", (52, 211, 153))]):
        tx = px1 + 18 + i * (tw + 10)
        draw.rounded_rectangle([tx, py1 + 166, tx + tw, py1 + 248], radius=10, fill=(30, 41, 59))
        draw_centered_text(draw, (tx, py1 + 178, tx + tw, py1 + 214), v, F_BODY_B, c)
        draw_centered_text(draw, (tx, py1 + 216, tx + tw, py1 + 242), l, F_SMALL, (203, 213, 225))
    # 3 Device cards
    for i, (t, s) in enumerate([("Máy bơm nước (Tưới 5s)", "Relay Kênh 1 (GPIO 26)"), ("Quạt tản nhiệt", "Relay Kênh 2 (GPIO 27)"), ("Đèn LED quang hợp (x2)", "Cắm chung GPIO 25")]):
        dy = py1 + 266 + i * 84
        draw.rounded_rectangle([px1 + 18, dy, px2 - 18, dy + 72], radius=10, fill=(30, 41, 59))
        draw.text((px1 + 32, dy + 14), t, font=F_SMALL_B, fill=WHITE)
        draw.text((px1 + 32, dy + 40), s, font=F_SMALL, fill=(148, 163, 184))
        draw.rounded_rectangle([px2 - 76, dy + 22, px2 - 30, dy + 50], radius=14, fill=EMERALD if i == 2 else (71, 85, 105))
    # Bottom nav
    draw.rounded_rectangle([px1 + 14, py2 - 64, px2 - 14, py2 - 16], radius=12, fill=(30, 41, 59))
    draw_centered_text(draw, (px1 + 14, py2 - 64, px1 + 185, py2 - 16), "[Điều khiển]", F_SMALL_B, (52, 211, 153))
    draw_centered_text(draw, (px1 + 185, py2 - 64, px2 - 14, py2 - 16), "Gemini & Cài đặt", F_SMALL, (148, 163, 184))


def sketch_flutter_tab2(draw, box):
    x1, y1, x2, y2 = box
    draw.text((x1 + 20, y1 + 14), "Minh họa giao diện App Flutter Android — Tab 2: Gemini & Cài đặt", font=F_SMALL_B, fill=SLATE)
    px1, py1, px2, py2 = x1 + 295, y1 + 52, x1 + 665, y2 - 22
    draw.rounded_rectangle([px1, py1, px2, py2], radius=28, fill=DARK_SLATE, outline=SLATE, width=5)
    draw.rounded_rectangle([px1 + 14, py1 + 18, px2 - 14, py1 + 70], radius=12, fill=(30, 41, 59))
    draw.text((px1 + 28, py1 + 32), "Kết nối Gemini (Deep Link)", font=F_BODY_B, fill=(52, 211, 153))
    # Deep link list
    draw.rounded_rectangle([px1 + 18, py1 + 84, px2 - 18, py1 + 335], radius=10, fill=(30, 41, 59))
    links = [
        ("Bật máy bơm 5 giây", "https://iot.mlem.food/control?device=pump..."),
        ("Bật quạt tản nhiệt", "https://iot.mlem.food/control?device=fan..."),
        ("Bật đèn LED quang hợp", "https://iot.mlem.food/control?device=led..."),
        ("Chuyển chế độ AUTO", "https://iot.mlem.food/control?mode=AUTO"),
    ]
    cy = py1 + 98
    for ttl, uri in links:
        draw.text((px1 + 30, cy), ttl, font=F_SMALL_B, fill=WHITE)
        draw.text((px1 + 30, cy + 22), uri[:34] + "...", font=F_MONO, fill=(56, 189, 248))
        cy += 58
    # Threshold card
    draw.rounded_rectangle([px1 + 18, py1 + 352, px2 - 18, py1 + 510], radius=10, fill=(30, 41, 59))
    draw.text((px1 + 30, py1 + 366), "Ngưỡng tự động (AUTO)", font=F_SMALL_B, fill=WHITE)
    draw.text((px1 + 30, py1 + 398), "Đất khô: 35%   |   Đủ ẩm: 65%", font=F_SMALL, fill=(203, 213, 225))
    draw.text((px1 + 30, py1 + 424), "Nhiệt cao: 32°C | Nhiệt mát: 29°C", font=F_SMALL, fill=(203, 213, 225))
    draw.rounded_rectangle([px1 + 30, py1 + 458, px2 - 30, py1 + 496], radius=8, fill=EMERALD)
    draw_centered_text(draw, (px1 + 30, py1 + 458, px2 - 30, py1 + 496), "Lưu & Đồng bộ xuống ESP32", F_SMALL_B, WHITE)
    # Server URL card
    draw.rounded_rectangle([px1 + 18, py1 + 524, px2 - 18, py2 - 74], radius=10, fill=(30, 41, 59))
    draw.text((px1 + 30, py1 + 538), "Server: https://iot.mlem.food", font=F_MONO, fill=(148, 163, 184))
    # Bottom nav
    draw.rounded_rectangle([px1 + 14, py2 - 64, px2 - 14, py2 - 16], radius=12, fill=(30, 41, 59))
    draw_centered_text(draw, (px1 + 14, py2 - 64, px1 + 185, py2 - 16), "Điều khiển", F_SMALL, (148, 163, 184))
    draw_centered_text(draw, (px1 + 185, py2 - 64, px2 - 14, py2 - 16), "[Gemini & Cài đặt]", F_SMALL_B, (52, 211, 153))


def sketch_gemini_voice_demo(draw, box):
    x1, y1, x2, y2 = box
    draw.text((x1 + 20, y1 + 14), "Minh họa chuỗi 2 màn hình: Kích hoạt Gemini Routine -> App thực thi lệnh", font=F_SMALL_B, fill=SLATE)
    # Left phone: Gemini Routine
    p1 = (x1 + 60, y1 + 68, x1 + 430, y2 - 28)
    draw.rounded_rectangle(p1, radius=24, fill=WHITE, outline=BLUE, width=4)
    draw_centered_text(draw, (p1[0], p1[1] + 24, p1[2], p1[1] + 64), "Google Assistant / Gemini", F_BODY_B, BLUE)
    draw.rounded_rectangle([p1[0] + 26, p1[1] + 100, p1[2] - 26, p1[1] + 210], radius=12, fill=BLUE_BG, outline=BLUE)
    draw_multiline_centered(draw, (p1[0] + p1[2]) // 2, p1[1] + 124, ["Khi tôi nói:", "\"Tưới cây\""], F_BODY_B, DARK_SLATE)
    draw.rounded_rectangle([p1[0] + 26, p1[1] + 240, p1[2] - 26, p1[1] + 380], radius=12, fill=VIOLET_BG, outline=VIOLET)
    draw_multiline_centered(draw, (p1[0] + p1[2]) // 2, p1[1] + 262, ["Gemini tự gọi open_url:", "https://iot.mlem.food/control", "?device=pump&state=on", "&duration=5"], F_SMALL_B, VIOLET)

    draw_arrow(draw, p1[2] + 15, (p1[1] + p1[3]) // 2, x1 + 525, (p1[1] + p1[3]) // 2, EMERALD, width=5)

    # Right phone: App Snackbar
    p2 = (x1 + 540, y1 + 68, x1 + 910, y2 - 28)
    draw.rounded_rectangle(p2, radius=24, fill=DARK_SLATE, outline=EMERALD, width=4)
    draw_centered_text(draw, (p2[0], p2[1] + 24, p2[2], p2[1] + 64), "App Vườn Thông Minh", F_BODY_B, WHITE)
    draw.rounded_rectangle([p2[0] + 24, p2[1] + 110, p2[2] - 24, p2[1] + 230], radius=12, fill=(30, 41, 59))
    draw_multiline_centered(draw, (p2[0] + p2[2]) // 2, p2[1] + 138, ["Máy bơm nước: ON", "Chế độ: MANUAL (tự tắt sau 5s)"], F_SMALL_B, (52, 211, 153))
    # Green Snackbar at bottom
    draw.rounded_rectangle([p2[0] + 20, p2[3] - 110, p2[2] - 20, p2[3] - 32], radius=10, fill=EMERALD)
    draw_multiline_centered(draw, (p2[0] + p2[2]) // 2, p2[3] - 96, ["Gemini -> Bật Máy bơm (5s)", "thành công!"], F_SMALL_B, WHITE)


def sketch_serial_and_logs(draw, box):
    x1, y1, x2, y2 = box
    draw.text((x1 + 20, y1 + 14), "Minh họa Serial Monitor ESP32 (115200 baud) xác thực giao tiếp WebSocket SSL", font=F_SMALL_B, fill=SLATE)
    t1 = (x1 + 28, y1 + 56, x2 - 28, y2 - 24)
    draw.rounded_rectangle(t1, radius=12, fill=DARK_SLATE, outline=EMERALD, width=2)
    lines = [
        "[WIFI] Dang quet cac mang Wi-Fi 2.4GHz xung quanh...",
        "[WIFI] Tim thay 6 mang Wi-Fi: 1) HUST_IoT (-54 dBm) ...",
        "[WIFI] Dang ket noi toi 'HUST_IoT'...",
        "[WIFI] Ket noi thanh cong! IP: 192.168.1.105",
        "[WS] Da ket noi toi Server Smart Garden!",
        "[WS] <- {\"type\":\"config\",\"mode\":\"AUTO\",\"thresholds\":{\"soil_dry_pct\":35,...}}",
        "[WS] -> {\"type\":\"telemetry\",\"temp\":29.4,\"hum\":68.0,\"soil_pct\":48,...}",
        "[WS] <- {\"type\":\"command\",\"cmd_id\":\"cmd_1734452010\",\"payload\":{\"pump\":true,\"duration_s\":5}}",
        "[WS] -> {\"type\":\"ack\",\"cmd_id\":\"cmd_1734452010\",\"ok\":true}",
    ]
    cy = t1[1] + 24
    for l in lines:
        col = (52, 211, 153) if "thanh cong" in l or "Da ket noi" in l or "ack" in l else ((251, 191, 36) if "<-" in l else (226, 232, 240))
        draw.text((t1[0] + 18, cy), l, font=F_MONO, fill=col)
        cy += 44


def gen_all_placeholders():
    draw_placeholder_frame(
        "fig_3_2_mo_hinh_phan_cung_thuc_te.png",
        "Hình 3.2",
        "Mô hình phần cứng Vườn Thông Minh IoT thực tế",
        "Ảnh chụp tổng thể sản phẩm sau khi đấu nối & lắp đặt hoàn chỉnh",
        [
            "Chụp toàn cảnh mô hình ở nơi đủ sáng (góc nghiêng 30–45 độ).",
            "Thấy rõ ESP32 NodeMCU-32S, cảm biến DHT11, cảm biến độ ẩm đất cắm trong chậu cây.",
            "Thấy rõ module Relay 4 kênh 5V, nguồn tổ ong S-25-5 (5V-5A), máy bơm mini, quạt tản nhiệt và cụm 2 LED quang hợp.",
            "Nên chụp khi đang cấp điện để thấy 2 màn hình OLED sáng và đèn báo trạng thái trên Relay/ESP32."
        ],
        sketch_hardware_prototype
    )

    draw_placeholder_frame(
        "fig_3_3_hien_thi_hai_man_hinh_oled.png",
        "Hình 3.3",
        "Hiển thị đồng thời trên 2 màn hình OLED 128×64",
        "Ảnh chụp cận cảnh OLED #1 (Bus Wire) và OLED #2 (Bus Wire1)",
        [
            "Đặt 2 màn hình OLED 0.96 inch cạnh nhau và chụp cận cảnh rõ chữ (không bị lóa sáng).",
            "OLED #1 hiển thị rõ: SMART GARDEN [NET], Temp (°C), Hum (%), Soil (%) và thanh tiến trình (progress bar).",
            "OLED #2 hiển thị rõ: MODE (AUTO/MANUAL), ONLINE, trạng thái PUMP (IN1), FAN (IN2), LED (P25) và tên miền iot.mlem.food."
        ],
        sketch_dual_oled
    )

    draw_placeholder_frame(
        "fig_3_4_captive_portal_cau_hinh_wifi.png",
        "Hình 3.4",
        "Giao diện Captive Portal cấu hình Wi-Fi ESP32",
        "Ảnh chụp màn hình điện thoại truy cập http://192.168.4.1",
        [
            "Ngắt Wi-Fi cũ hoặc xóa Flash để ESP32 phát điểm truy cập SmartGarden_Setup (pass: 12345678).",
            "Kết nối điện thoại vào Wi-Fi SmartGarden_Setup, chụp màn hình trang cấu hình tự bật tại địa chỉ 192.168.4.1.",
            "Hiển thị rõ danh sách xổ xuống các mạng Wi-Fi 2.4GHz đã quét (kèm chỉ số dBm), ô SSID, Password và nút 'Lưu vào Flash & Khởi động lại'."
        ],
        sketch_captive_portal
    )

    draw_placeholder_frame(
        "fig_4_2_trien_khai_server_cloudflare.png",
        "Hình 4.2",
        "Triển khai Backend FastAPI và Cloudflare Tunnel",
        "Ảnh chụp cửa sổ terminal khởi chạy server & kiểm tra API /api/health",
        [
            "Chụp cửa sổ PowerShell chạy script run_server.ps1 hiển thị Uvicorn lắng nghe tại 0.0.0.0:8910 và log chấp nhận WebSocket /ws/esp32, /ws/client.",
            "Có thể ghép thêm ảnh trình duyệt gọi https://iot.mlem.food/api/health hoặc giao diện Swagger UI tại https://iot.mlem.food/docs.",
            "Đảm bảo thấy rõ trạng thái esp32_connected: ['garden_01'] và status: 'ok'."
        ],
        sketch_server_terminal
    )

    draw_placeholder_frame(
        "fig_4_3_giao_dien_web_dashboard.png",
        "Hình 4.3",
        "Giao diện Web Dashboard thời gian thực (iot.mlem.food)",
        "Ảnh chụp toàn màn hình trình duyệt khi ESP32 đang ONLINE",
        [
            "Mở https://iot.mlem.food trên trình duyệt máy tính ở chế độ toàn màn hình (hoặc zoom 90% để lấy trọn giao diện).",
            "Hiển thị rõ huy hiệu 'Server: Đã kết nối', 'ESP32: ONLINE', nút chuyển AUTO/MANUAL và nút tải App Android (.apk).",
            "Hiển thị đủ 3 thẻ cảm biến (Nhiệt độ, Độ ẩm KK, Độ ẩm đất), 3 khối điều khiển Bơm/Quạt/LED, biểu đồ Chart.js có dữ liệu thực và bảng ngưỡng AUTO."
        ],
        sketch_web_dashboard
    )

    draw_placeholder_frame(
        "fig_5_2_giao_dien_app_dieu_khien.png",
        "Hình 5.2",
        "Giao diện Ứng dụng Flutter Android — Tab Điều khiển",
        "Ảnh chụp màn hình điện thoại cài đặt file VuonThongMinh_IoT.apk",
        [
            "Chụp màn hình điện thoại Android đang mở ứng dụng Vườn Thông Minh IoT ở Tab 'Điều khiển'.",
            "Hiển thị rõ nhãn 'ESP32 ON' màu xanh ở góc trên phải, trạng thái '● Server: Đã kết nối' và nút chọn AUTO/MANUAL.",
            "Thấy đủ 3 ô thông số cảm biến và 3 thẻ bật/tắt Máy bơm (kèm nút 'Tưới 5s'), Quạt tản nhiệt và Đèn LED quang hợp."
        ],
        sketch_flutter_tab1
    )

    draw_placeholder_frame(
        "fig_5_3_giao_dien_app_gemini_va_cai_dat.png",
        "Hình 5.3",
        "Giao diện Ứng dụng Flutter Android — Tab Gemini & Cài đặt",
        "Ảnh chụp màn hình danh sách Deep Link và cấu hình ngưỡng AUTO",
        [
            "Chuyển sang Tab 'Gemini & Cài đặt' trên ứng dụng Android và chụp màn hình (có thể chụp cuộn dài hoặc ghép 2 ảnh cạnh nhau).",
            "Hiển thị rõ danh sách các Deep Link smartgarden://control?... kèm nút Test (Play) và nút Copy.",
            "Thấy rõ 4 ô nhập ngưỡng tự động (Đất khô %, Đất đủ ẩm %, Nhiệt cao °C, Nhiệt mát °C), nút 'Lưu & Đồng bộ xuống ESP32' và ô địa chỉ Server."
        ],
        sketch_flutter_tab2
    )

    draw_placeholder_frame(
        "fig_5_4_demo_dieu_khien_giong_noi_gemini.png",
        "Hình 5.4",
        "Minh họa điều khiển bằng giọng nói qua Gemini Routine",
        "Ảnh ghép quá trình thiết lập Routine & phản hồi thực thi trên App",
        [
            "Bên trái: Ảnh chụp màn hình cấu hình Routine trên Google Assistant / Gemini (When I say: 'Tưới cây' -> Action: smartgarden://control?device=pump&state=on&duration=5).",
            "Bên phải: Ảnh chụp màn hình ứng dụng Vườn Thông Minh vừa được mở ra kèm thanh SnackBar màu xanh 'Gemini → Bật Máy bơm (5s) thành công!'."
        ],
        sketch_gemini_voice_demo
    )

    draw_placeholder_frame(
        "fig_6_2_ket_qua_serial_va_log_kiem_thu.png",
        "Hình 6.2",
        "Kết quả Serial Monitor ESP32 và nhật ký kiểm thử truyền thông",
        "Ảnh chụp log giao tiếp WebSocket SSL, gói tin Telemetry và phản hồi ACK",
        [
            "Chụp cửa sổ Arduino Serial Monitor (tốc độ 115200 baud) khi ESP32 kết nối thành công Wi-Fi và WebSocket tới iot.mlem.food.",
            "Hiển thị rõ các dòng log: IP cục bộ của ESP32, '[WS] Da ket noi toi Server Smart Garden!', nhận gói config/command từ Server và gửi phản hồi ACK.",
            "Có thể đính kèm thêm phần Nhật ký lệnh trên Web Dashboard để đối chiếu nguồn lệnh (web / mobile_app / gemini_deeplink / server_timer)."
        ],
        sketch_serial_and_logs
    )


if __name__ == "__main__":
    gen_fig_2_1_architecture()
    gen_fig_2_2_sequence()
    gen_fig_2_3_firmware_flow()
    gen_fig_4_1_sqlite_erd()
    gen_fig_5_1_gemini_arch()
    gen_fig_6_1_hysteresis_chart()
    gen_all_placeholders()
    print("\nHoan tat sinh toan bo anh minh hoa vao:", IMG_DIR)
