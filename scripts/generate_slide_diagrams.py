"""Generate HUST-themed architecture and data-flow diagrams for Slide_Smart_Garden_IoT.pptx."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "slides_assets")
os.makedirs(OUT_DIR, exist_ok=True)

plt.rcParams["font.family"] = ["Segoe UI", "DejaVu Sans", "Arial"]


def draw_rounded_box(ax, x, y, w, h, fc, ec, lw=1.5, radius=0.14, zorder=2):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0,rounding_size={radius}",
        facecolor=fc, edgecolor=ec, linewidth=lw, zorder=zorder
    )
    ax.add_patch(box)
    return box


def draw_header_box(ax, x, y, w, h, title, subtitle, fc, zorder=3):
    # Top rounded header simulated with rounded box + bottom cover rect
    draw_rounded_box(ax, x, y, w, h, fc, fc, lw=0, radius=0.12, zorder=zorder)
    rect = FancyBboxPatch(
        (x, y), w, h * 0.45,
        boxstyle="square,pad=0",
        facecolor=fc, edgecolor="none", zorder=zorder
    )
    ax.add_patch(rect)
    ax.text(
        x + w / 2, y + h * 0.63, title,
        ha="center", va="center", fontsize=9.8, fontweight="bold",
        color="#FFFFFF", zorder=zorder + 1
    )
    ax.text(
        x + w / 2, y + h * 0.25, subtitle,
        ha="center", va="center", fontsize=8.8,
        color="#F1F5F9", zorder=zorder + 1
    )


def draw_arrow_with_pill(ax, x1, y1, x2, y2, label, color="#334155", bg="#FFFFFF", zorder=5):
    arr = FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle="<|-|>", mutation_scale=13,
        linewidth=1.8, color=color, zorder=zorder
    )
    ax.add_patch(arr)
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    ax.text(
        mx, my + 0.34, label,
        ha="center", va="center", fontsize=7.4, fontweight="bold", color=color,
        bbox=dict(boxstyle="round,pad=0.22", facecolor=bg, edgecolor=color, lw=0.9),
        zorder=zorder + 1
    )


def build_diag_01():
    # 2370 x 1056 px -> figsize=(11.85, 5.28), dpi=200
    fig, ax = plt.subplots(figsize=(11.85, 5.28), dpi=200)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")
    ax.set_xlim(0, 11.85)
    ax.set_ylim(0, 5.28)
    ax.axis("off")

    cols = [
        {
            "x": 0.18, "w": 2.48,
            "color": "#0F766E", "bg": "#F0FDFA", "border": "#99F6E4",
            "title": "TẦNG 1: THIẾT BỊ BIÊN", "sub": "ESP32 NodeMCU-32S",
            "cards": [
                ("Cảm biến môi trường", [
                    "• DHT11 (GPIO 4): Nhiệt, Ẩm KK",
                    "• Ẩm đất ADC1 (P34): lọc 8 mẫu",
                    "• Chu kỳ đọc: 2 giây/lần",
                ]),
                ("Hiển thị & Chấp hành", [
                    "• 2× OLED 128×64 (Wire & Wire1)",
                    "• Relay 4CH: Bơm P26, Quạt P27",
                    "• Cụm 2 LED quang hợp (P25)",
                ]),
                ("Tự chủ & Nguồn tách tải", [
                    "• Nguồn S-25-5 (5V–5A) chung GND",
                    "• AUTO Hysteresis & Bảo vệ 30s",
                    "• Captive Portal lưu Flash NVS",
                ]),
            ]
        },
        {
            "x": 3.16, "w": 2.38,
            "color": "#22689B", "bg": "#F0F9FF", "border": "#BAE6FD",
            "title": "TẦNG 2: MẠNG & BẢO MẬT", "sub": "Wi-Fi & Cloudflare Tunnel",
            "cards": [
                ("Kết nối Wi-Fi 2.4GHz", [
                    "• STA: tự đọc SSID từ Flash NVS",
                    "• Mất mạng >60s: phát AP cấu hình",
                    "• SmartGarden_Setup (192.168.4.1)",
                ]),
                ("Cloudflare Tunnel", [
                    "• Tiến trình cloudflared nội bộ",
                    "• Public: https://iot.mlem.food",
                    "• Định tuyến → localhost:8910",
                ]),
                ("An toàn truyền tải", [
                    "• Mã hóa đầu cuối TLS/HTTPS/WSS",
                    "• Không cần mở port router / IP tĩnh",
                    "• Xác thực token thiết bị",
                ]),
            ]
        },
        {
            "x": 6.04, "w": 2.58,
            "color": "#C00000", "bg": "#FFF1F2", "border": "#FECDD3",
            "title": "TẦNG 3: BACKEND & DB", "sub": "FastAPI (:8910) + SQLite",
            "cards": [
                ("FastAPI & ConnectionHub", [
                    "• /ws/esp32: nhận telemetry & ack",
                    "• /ws/client: broadcast realtime",
                    "• REST API: /control, /config, /apk",
                ]),
                ("SQLite (smart_garden.db)", [
                    "• device_state: trạng thái hiện tại",
                    "• sensor_logs: lưu lịch sử mỗi 10s",
                    "• command_logs: vết lệnh đa nguồn",
                ]),
                ("Google Smart Home API", [
                    "• OAuth 2.0 không trạng thái HMAC",
                    "• /smarthome/fulfillment (Bearer)",
                    "• SYNC / QUERY / EXECUTE 5 thiết bị",
                ]),
            ]
        },
        {
            "x": 9.12, "w": 2.55,
            "color": "#1E3A5F", "bg": "#F8FAFC", "border": "#CBD5E1",
            "title": "TẦNG 4: ỨNG DỤNG & AI", "sub": "Web · Mobile · Gemini Voice",
            "cards": [
                ("Web Dashboard", [
                    "• https://iot.mlem.food",
                    "• Tailwind CSS + biểu đồ Chart.js",
                    "• Điều khiển, ngưỡng & tải APK",
                ]),
                ("App Android Flutter", [
                    "• VuonThongMinh_IoT.apk (Material 3)",
                    "• Đồng bộ WebSocket 2 chiều",
                    "• App Links & 8 Google Shortcuts",
                ]),
                ("Trợ lý ảo Gemini AI", [
                    "• Extension @Google Home Android",
                    "• Ra lệnh tiếng Việt rảnh tay",
                    "• Chia sẻ nhà SmartGarden đa user",
                ]),
            ]
        },
    ]

    for c in cols:
        x, w = c["x"], c["w"]
        draw_rounded_box(ax, x, 0.16, w, 4.96, c["bg"], c["border"], lw=1.4, radius=0.14, zorder=1)
        draw_header_box(ax, x, 4.38, w, 0.74, c["title"], c["sub"], c["color"], zorder=2)

        cy = 2.98
        for card_title, lines in c["cards"]:
            draw_rounded_box(ax, x + 0.11, cy, w - 0.22, 1.26, "#FFFFFF", c["border"], lw=1.0, radius=0.10, zorder=3)
            ax.text(
                x + 0.21, cy + 1.03, card_title,
                ha="left", va="center", fontsize=9.2, fontweight="bold",
                color=c["color"], zorder=4
            )
            for li, line in enumerate(lines):
                ax.text(
                    x + 0.18, cy + 0.73 - li * 0.27, line,
                    ha="left", va="center", fontsize=7.4,
                    color="#334155", zorder=4
                )
            cy -= 1.38

    # Arrows between columns
    draw_arrow_with_pill(ax, 2.68, 2.65, 3.14, 2.65, "WSS\n2s", color="#0F766E")
    draw_arrow_with_pill(ax, 5.56, 2.65, 6.02, 2.65, "TLS /\nWSS", color="#22689B")
    draw_arrow_with_pill(ax, 8.64, 2.65, 9.10, 2.65, "WSS /\nOAuth2", color="#C00000")

    out_path = os.path.join(OUT_DIR, "diag_01_kien_truc_4_tang.png")
    plt.savefig(out_path, dpi=200, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    print("Saved:", out_path)


def build_diag_02():
    fig, ax = plt.subplots(figsize=(11.85, 5.28), dpi=200)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")
    ax.set_xlim(0, 11.85)
    ax.set_ylim(0, 5.28)
    ax.axis("off")

    # Lane 1: Top - Telemetry 2s
    draw_rounded_box(ax, 0.16, 2.95, 11.53, 2.18, "#F0F9FF", "#93C5FD", lw=1.4, radius=0.14, zorder=1)
    draw_rounded_box(ax, 0.30, 4.72, 4.65, 0.32, "#1E3A5F", "#1E3A5F", lw=0, radius=0.08, zorder=2)
    ax.text(
        2.625, 4.88, "LUỒNG 1: TELEMETRY THỜI GIAN THỰC (CHU KỲ 2 GIÂY)",
        ha="center", va="center", fontsize=9.2, fontweight="bold", color="#FFFFFF", zorder=3
    )

    lane1_nodes = [
        (0.32, 2.45, "#0F766E", "1. ESP32 NodeMCU-32S", [
            "• Đọc DHT11 + Ẩm đất (8 mẫu)",
            "• Cập nhật 2 OLED tại chỗ",
            "• Kiểm tra ngưỡng AUTO",
        ]),
        (3.26, 2.35, "#22689B", "2. Cloudflare Tunnel", [
            "• Nhận wss://iot.mlem.food",
            "• Chấm dứt mã hóa TLS 443",
            "• Chuyển về localhost:8910",
        ]),
        (6.10, 2.52, "#1E3A5F", "3. FastAPI + SQLite", [
            "• ConnectionHub /ws/esp32",
            "• Lưu device_state tức thời",
            "• Ghi sensor_logs mỗi 10s",
        ]),
        (9.12, 2.40, "#334155", "4. Web & Flutter App", [
            "• Nhận broadcast /ws/client",
            "• Độ trễ < 500 ms",
            "• Cập nhật thẻ & Chart.js",
        ]),
    ]
    for nx, nw, nc, ntitle, nlines in lane1_nodes:
        draw_rounded_box(ax, nx, 3.12, nw, 1.44, "#FFFFFF", nc, lw=1.4, radius=0.10, zorder=2)
        draw_header_box(ax, nx, 4.18, nw, 0.38, ntitle, "", nc, zorder=3)
        # Re-center single-line header
        for txt in ax.texts[-2:]:
            txt.set_visible(False)
        ax.text(nx + nw / 2, 4.37, ntitle, ha="center", va="center", fontsize=9.0, fontweight="bold", color="#FFFFFF", zorder=4)
        for li, line in enumerate(nlines):
            ax.text(nx + 0.12, 3.92 - li * 0.28, line, ha="left", va="center", fontsize=8.0, color="#1E293B", zorder=4)

    for (x1, x2, lbl) in [(2.79, 3.24, "WSS\nJSON"), (5.63, 6.08, "Local\nWS"), (8.64, 9.10, "WSS\nPush")]:
        arr = FancyArrowPatch((x1, 3.84), (x2, 3.84), arrowstyle="-|>", mutation_scale=13, lw=1.8, color="#1E3A5F", zorder=5)
        ax.add_patch(arr)
        ax.text((x1 + x2) / 2, 4.12, lbl, ha="center", va="center", fontsize=7.4, fontweight="bold", color="#1E3A5F", zorder=6)

    # Lane 2: Bottom - Gemini & Remote Control
    draw_rounded_box(ax, 0.16, 0.62, 11.53, 2.18, "#FFF1F2", "#FDA4AF", lw=1.4, radius=0.14, zorder=1)
    draw_rounded_box(ax, 0.30, 2.39, 6.45, 0.32, "#C00000", "#C00000", lw=0, radius=0.08, zorder=2)
    ax.text(
        3.525, 2.55, "LUỒNG 2: ĐIỀU KHIỂN TỪ XA & GIỌNG NÓI GEMINI (CLOUD-TO-CLOUD)",
        ha="center", va="center", fontsize=9.2, fontweight="bold", color="#FFFFFF", zorder=3
    )

    lane2_nodes = [
        (0.32, 2.45, "#C00000", "1. Gemini (@Google Home)", [
            "• \"Bật đèn vườn\" / \"Tưới cây\"",
            "• \"Nhiệt độ cảm biến vườn?\"",
            "• Hoặc thao tác Web / App",
        ]),
        (3.26, 2.52, "#991B1B", "2. FastAPI Fulfillment", [
            "• POST /smarthome/fulfillment",
            "• OAuth2 Bearer (HMAC-SHA256)",
            "• api_control() + bơm auto-off 5s",
        ]),
        (6.27, 2.45, "#0F766E", "3. ESP32 Thực thi", [
            "• Nhận WSS command từ Hub",
            "• Kích Relay IN1/IN2 hoặc LED",
            "• Cập nhật OLED #2 & gửi ACK",
        ]),
        (9.20, 2.32, "#1E3A5F", "4. Đồng bộ Đa nền tảng", [
            "• Ghi command_logs (SQLite)",
            "• Broadcast Web & App tức thì",
            "• Gemini phản hồi giọng nói",
        ]),
    ]
    for nx, nw, nc, ntitle, nlines in lane2_nodes:
        draw_rounded_box(ax, nx, 0.79, nw, 1.44, "#FFFFFF", nc, lw=1.4, radius=0.10, zorder=2)
        draw_header_box(ax, nx, 1.85, nw, 0.38, ntitle, "", nc, zorder=3)
        for txt in ax.texts[-2:]:
            txt.set_visible(False)
        ax.text(nx + nw / 2, 2.04, ntitle, ha="center", va="center", fontsize=9.0, fontweight="bold", color="#FFFFFF", zorder=4)
        for li, line in enumerate(nlines):
            ax.text(nx + 0.12, 1.59 - li * 0.28, line, ha="left", va="center", fontsize=8.0, color="#1E293B", zorder=4)

    for (x1, x2, lbl) in [(2.79, 3.24, "HTTPS\nExec"), (5.80, 6.25, "WSS\nCmd"), (8.74, 9.18, "ACK +\nSync")]:
        arr = FancyArrowPatch((x1, 1.51), (x2, 1.51), arrowstyle="-|>", mutation_scale=13, lw=1.8, color="#C00000", zorder=5)
        ax.add_patch(arr)
        ax.text((x1 + x2) / 2, 1.79, lbl, ha="center", va="center", fontsize=7.4, fontweight="bold", color="#C00000", zorder=6)

    # Bottom device strip
    draw_rounded_box(ax, 0.16, 0.08, 11.53, 0.42, "#F8FAFC", "#CBD5E1", lw=1.1, radius=0.08, zorder=2)
    ax.text(
        5.925, 0.29,
        "5 Thiết bị Google Home:   Đèn vườn (LIGHT)   •   Quạt vườn (FAN)   •   Máy bơm 5s (SWITCH)   •   Chế độ AUTO (SWITCH)   •   Cảm biến vườn (SENSOR)",
        ha="center", va="center", fontsize=8.5, fontweight="bold", color="#1E3A5F", zorder=3
    )

    out_path = os.path.join(OUT_DIR, "diag_02_luong_du_lieu_va_gemini.png")
    plt.savefig(out_path, dpi=200, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    print("Saved:", out_path)


if __name__ == "__main__":
    build_diag_01()
    build_diag_02()
