import os
from PIL import Image, ImageDraw, ImageFont

OUT_PATH = r"d:\2026.1\IoT\BTL\BTL_IoT\firmware\SoDo_DauNoi_ESP32_SmartGarden.png"

W, H = 2240, 1460
img = Image.new("RGB", (W, H), (248, 250, 252))  # Clean light engineering sheet matching user's reference style
draw = ImageDraw.Draw(img)

FONT_DIR = r"C:\Windows\Fonts"
f_title = ImageFont.truetype(os.path.join(FONT_DIR, "segoeuib.ttf"), 34)
f_sub = ImageFont.truetype(os.path.join(FONT_DIR, "segoeui.ttf"), 19)
f_box_title = ImageFont.truetype(os.path.join(FONT_DIR, "segoeuib.ttf"), 21)
f_pin = ImageFont.truetype(os.path.join(FONT_DIR, "consolab.ttf"), 16)
f_txt = ImageFont.truetype(os.path.join(FONT_DIR, "segoeui.ttf"), 16)
f_small = ImageFont.truetype(os.path.join(FONT_DIR, "segoeui.ttf"), 14)

# Colors
C_5V = (220, 38, 38)       # Red: +5V
C_3V3 = (234, 88, 12)      # Orange: 3.3V
C_GND = (71, 85, 105)      # Dark Slate: GND
C_I2C1 = (2, 132, 199)     # Blue: OLED #1 (P21/P22)
C_I2C2 = (126, 34, 206)    # Purple: OLED #2 (P16/P17)
C_SIG = (5, 150, 105)      # Green: Sensor & LED signals
C_RLY = (180, 83, 9)       # Amber/Brown: Relay IN1/IN2
C_LOAD = (219, 39, 119)    # Magenta: Switched +5V to Pump/Fan

# Subtle light grid
for x in range(0, W, 40):
    draw.line([(x, 0), (x, H)], fill=(241, 245, 249), width=1)
for y in range(0, H, 40):
    draw.line([(0, y), (W, y)], fill=(241, 245, 249), width=1)

# Header Banner
draw.rounded_rectangle([30, 20, W - 30, 112], radius=14, fill=(15, 23, 42))
draw.text((58, 32), "SƠ ĐỒ ĐẤU NỐI CHÍNH XÁC — ESP32 NodeMCU-32S (38 PIN) + RELAY 4 KÊNH + 2 OLED 128×64", fill=(52, 211, 153), font=f_title)
draw.text((58, 76), "Đúng vị trí chân thực tế trái/phải của NodeMCU-32S | Đã bổ sung phần đấu tải Bơm 5V & Quạt 5V vào COM/NO của Relay 4 kênh", fill=(203, 213, 225), font=f_sub)


def draw_module(x1, y1, x2, y2, title, border_color, fill_color, title_color=(15, 23, 42)):
    draw.rounded_rectangle([x1, y1, x2, y2], radius=12, fill=fill_color, outline=border_color, width=3)
    draw.text((x1 + 16, y1 + 12), title, fill=title_color, font=f_box_title)


def draw_pin_dot(x, y, color, label, side="right", text_color=(30, 41, 59)):
    r = 6
    draw.ellipse([x - r, y - r, x + r, y + r], fill=color, outline=(255, 255, 255), width=2)
    if side == "right":
        draw.text((x + 12, y - 9), label, fill=text_color, font=f_pin)
    else:
        bbox = draw.textbbox((0, 0), label, font=f_pin)
        tw = bbox[2] - bbox[0]
        draw.text((x - 12 - tw, y - 9), label, fill=text_color, font=f_pin)


def draw_wire(points, color, width=4, label=None, label_pos=None):
    for i in range(len(points) - 1):
        draw.line([points[i], points[i + 1]], fill=color, width=width)
    for pt in (points[0], points[-1]):
        draw.ellipse([pt[0] - 4, pt[1] - 4, pt[0] + 4, pt[1] + 4], fill=color)
    if label and label_pos:
        bbox = draw.textbbox((0, 0), label, font=f_small)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        lx, ly = label_pos
        draw.rounded_rectangle([lx - 5, ly - 2, lx + tw + 6, ly + th + 4], radius=4, fill=(255, 255, 255), outline=color, width=1)
        draw.text((lx + 1, ly), label, fill=color, font=f_small)


# ==================== ESP32 NodeMCU-32S (CENTER — EXACT PHYSICAL LEFT/RIGHT PIN ORDER) ====================
EX1, EY1, EX2, EY2 = 760, 175, 1140, 1020
draw.rounded_rectangle([EX1, EY1, EX2, EY2], radius=18, fill=(15, 45, 78), outline=(14, 116, 144), width=4)
draw.text((EX1 + 115, EY1 + 20), "ESP32", fill=(255, 255, 255), font=f_title)
draw.text((EX1 + 65, EY1 + 62), "NodeMCU-32S (38-pin)", fill=(186, 230, 253), font=f_sub)
draw.text((EX1 + 24, EY1 + 92), "BÊN TRÁI", fill=(148, 163, 184), font=f_small)
draw.text((EX2 - 92, EY1 + 92), "BÊN PHẢI", fill=(148, 163, 184), font=f_small)

# Left side physical order (Top -> Bottom): 3.3V, P34, P25, P26, P27, GND, 5V
esp_left = [
    (310, C_3V3, "3.3V  (Pin 1)"),
    (430, C_SIG, "P34   (GPIO34/ADC1)"),
    (660, C_SIG, "P25   (GPIO25)"),
    (770, C_RLY, "P26   (GPIO26)"),
    (830, C_RLY, "P27   (GPIO27)"),
    (915, C_GND, "GND   (Pin 14)"),
    (975, C_5V,  "5V    (VIN - nếu chạy rời)"),
]
for py, col, lbl in esp_left:
    draw_pin_dot(EX1, py, col, lbl, side="right", text_color=(241, 245, 249))

# Right side physical order (Top -> Bottom): GND, P22, P21, GND, P17, P16, P4
esp_right = [
    (240, C_GND,  "GND   (Pin 1)"),
    (305, C_I2C1, "P22   (SCL1)"),
    (345, C_I2C1, "P21   (SDA1)"),
    (410, C_GND,  "GND   (Pin 7)"),
    (525, C_I2C2, "P17   (SCL2)"),
    (565, C_I2C2, "P16   (SDA2)"),
    (670, C_SIG,  "P4    (DHT11)"),
]
for py, col, lbl in esp_right:
    draw_pin_dot(EX2, py, col, lbl, side="left", text_color=(241, 245, 249))

# USB Computer Box below ESP32
draw_module(815, 1085, 1085, 1175, "USB Máy tính (5V)", (100, 116, 139), (241, 245, 249))
draw.text((832, 1126), "Cấp nguồn & nạp code ESP32", fill=(71, 85, 105), font=f_small)
draw.text((832, 1146), "(Không cắm trùng 5V VIN)", fill=(220, 38, 38), font=f_small)
draw.line([(950, 1020), (950, 1085)], fill=(100, 116, 139), width=4)

# ==================== LEFT COLUMN: SOIL, 2 LEDs, DHT11 (or put DHT11 on right near P4!) ====================
# Cảm biến độ ẩm đất (Left Top — right next to 3.3V & P34!)
draw_module(55, 310, 445, 515, "Cảm biến độ ẩm đất", C_SIG, (236, 253, 245))
draw.text((71, 354), "Đọc Analog (ADC1 - chạy tốt với Wi-Fi)", fill=(6, 95, 70), font=f_small)
draw_pin_dot(445, 395, C_3V3, "VCC (3.3V)", side="left", text_color=C_3V3)
draw_pin_dot(445, 430, C_SIG, "AO", side="left", text_color=C_SIG)
draw_pin_dot(445, 465, C_GND, "GND", side="left", text_color=C_GND)

# Hai LED trắng (Left Mid — right next to P25!)
draw_module(55, 560, 445, 785, "Hai LED trắng (Quang hợp)", C_RLY, (254, 252, 232))
draw.text((71, 602), "Mắc song song, mỗi LED qua 1 trở 220Ω:", fill=(120, 53, 15), font=f_small)
draw.text((71, 632), "P25 ─┬─[220Ω]─►|─ LED 1 ─┬─ GND", fill=(180, 83, 9), font=f_pin)
draw.text((71, 658), "     └─[220Ω]─►|─ LED 2 ─┘", fill=(180, 83, 9), font=f_pin)
draw_pin_dot(445, 660, C_SIG, "ANODE (+)", side="left", text_color=C_SIG)
draw_pin_dot(445, 740, C_GND, "CATHODE (-)", side="left", text_color=C_GND)

# Nguồn S-25-5 (5V - 5A) (Left Bottom)
draw_module(55, 860, 445, 1130, "Nguồn tổ ong S-25-5 (5V - 5A)", C_5V, (254, 242, 242))
draw.text((71, 906), "• Cấp nguồn riêng cho Relay 4 kênh,", fill=(153, 27, 27), font=f_small)
draw.text((71, 928), "  Máy bơm nước 5V và Quạt 5V", fill=(153, 27, 27), font=f_small)
draw.text((71, 956), "• BẮT BUỘC nối chung V- với GND ESP32", fill=(180, 83, 9), font=f_small)
draw_pin_dot(445, 1025, C_5V, "V+ (+5V)", side="left", text_color=C_5V)
draw_pin_dot(445, 1085, C_GND, "V- (GND)", side="left", text_color=C_GND)

# ==================== RIGHT COLUMN: 2x OLED 128x64, DHT11, RELAY 4CH ====================
# OLED #1 (Top Right — right next to P21/P22!)
draw_module(1410, 175, 1825, 380, "OLED 128×64 #1 (Wire — 0x3C)", C_I2C1, (240, 249, 255))
draw.text((1426, 215), "Hiển thị: Temp, Hum, Soil + Bar", fill=(3, 105, 161), font=f_small)
draw_pin_dot(1410, 248, C_3V3, "VDD (3.3V)", side="right", text_color=C_3V3)
draw_pin_dot(1410, 278, C_GND, "GND", side="right", text_color=C_GND)
draw_pin_dot(1410, 308, C_I2C1, "SCK (SCL)", side="right", text_color=C_I2C1)
draw_pin_dot(1410, 345, C_I2C1, "SDA", side="right", text_color=C_I2C1)

# OLED #2 (Mid-Top Right — right next to P16/P17!)
draw_module(1410, 410, 1825, 610, "OLED 128×64 #2 (Wire1 — 0x3C)", C_I2C2, (250, 245, 255))
draw.text((1426, 450), "Hiển thị: Pump/Fan/LED, Mode, NET", fill=(107, 33, 168), font=f_small)
draw_pin_dot(1410, 480, C_3V3, "VDD (3.3V)", side="right", text_color=C_3V3)
draw_pin_dot(1410, 505, C_GND, "GND", side="right", text_color=C_GND)
draw_pin_dot(1410, 530, C_I2C2, "SCK (SCL)", side="right", text_color=C_I2C2)
draw_pin_dot(1410, 565, C_I2C2, "SDA", side="right", text_color=C_I2C2)

# DHT11 (Right — right next to P4!)
draw_module(1410, 632, 1825, 772, "Cảm biến DHT11 (Nhiệt & Ẩm KK)", C_SIG, (236, 253, 245))
draw_pin_dot(1410, 686, C_SIG, "DATA", side="right", text_color=C_SIG)
draw_pin_dot(1410, 716, C_3V3, "VCC (3.3V)", side="right", text_color=C_3V3)
draw_pin_dot(1410, 746, C_GND, "GND", side="right", text_color=C_GND)

# Relay 4 Kênh (Bottom Right)
RX1, RY1, RX2, RY2 = 1380, 795, 1825, 1180
draw_module(RX1, RY1, RX2, RY2, "Relay 4 kênh (5V)", C_RLY, (254, 249, 195))
draw.text((RX1 + 16, RY1 + 42), "Gạt jumper kích mức CAO (H) cho ESP32 3.3V", fill=(146, 64, 14), font=f_small)
draw_pin_dot(RX1, 875, C_RLY, "IN1 (Bơm)", side="right", text_color=C_RLY)
draw_pin_dot(RX1, 920, C_RLY, "IN2 (Quạt)", side="right", text_color=C_RLY)
draw_pin_dot(RX1, 960, (148, 163, 184), "IN3: bỏ trống", side="right", text_color=(100, 116, 139))
draw_pin_dot(RX1, 995, (148, 163, 184), "IN4: bỏ trống", side="right", text_color=(100, 116, 139))
draw_pin_dot(RX1, 1055, C_5V, "DC+ (+5V)", side="right", text_color=C_5V)
draw_pin_dot(RX1, 1110, C_GND, "DC- (GND)", side="right", text_color=C_GND)

# Relay Load Terminals (Right side of Relay)
draw_pin_dot(RX2, 875, C_5V, "COM1 (+5V)", side="left", text_color=C_5V)
draw_pin_dot(RX2, 915, C_LOAD, "NO1 → Bơm", side="left", text_color=C_LOAD)
draw_pin_dot(RX2, 1020, C_5V, "COM2 (+5V)", side="left", text_color=C_5V)
draw_pin_dot(RX2, 1060, C_LOAD, "NO2 → Quạt", side="left", text_color=C_LOAD)

# ==================== FAR RIGHT: PUMP 5V & FAN 5V ====================
draw_module(1920, 845, 2205, 985, "Máy bơm nước 5V", C_LOAD, (253, 242, 248))
draw.text((1936, 882), "Mắc // Diode 1N4007", fill=(180, 83, 9), font=f_small)
draw_pin_dot(1920, 915, C_LOAD, "+ (Từ NO1)", side="right", text_color=C_LOAD)
draw_pin_dot(1920, 955, C_GND, "- (Về V-)", side="right", text_color=C_GND)

draw_module(1920, 1005, 2205, 1155, "Quạt tản nhiệt 5V", C_LOAD, (253, 242, 248))
draw.text((1936, 1042), "Quạt 40x40mm 5V DC", fill=(131, 24, 67), font=f_small)
draw_pin_dot(1920, 1080, C_LOAD, "+ (Từ NO2)", side="right", text_color=C_LOAD)
draw_pin_dot(1920, 1120, C_GND, "- (Về V-)", side="right", text_color=C_GND)

# ==================== DRAW WIRES ====================
# 3.3V Rail (from ESP32 3.3V left pin (760, 310) -> Soil + top route to OLED1, OLED2, DHT11)
draw_wire([(760, 310), (540, 310), (540, 395), (445, 395)], C_3V3, label="3.3V", label_pos=(560, 286))
draw_wire([(540, 310), (540, 145), (1320, 145), (1320, 716), (1410, 716)], C_3V3, width=3, label="3.3V Rail (OLED 1, 2 & DHT11)", label_pos=(860, 130))
draw_wire([(1320, 248), (1410, 248)], C_3V3, width=3)
draw_wire([(1320, 480), (1410, 480)], C_3V3, width=3)

# Left Signals: Soil AO, 2 LEDs
draw_wire([(445, 430), (760, 430)], C_SIG, label="AO → P34 (ADC1)", label_pos=(535, 405))
draw_wire([(445, 660), (760, 660)], C_SIG, label="P25 → 2 LED (220Ω)", label_pos=(525, 635))

# Relay Logic from Left of ESP32 (P26, P27) routed cleanly around bottom of ESP32 -> Relay IN1, IN2
draw_wire([(760, 770), (680, 770), (680, 1038), (1235, 1038), (1235, 875), (1380, 875)], C_RLY, label="P26 → IN1 (Bơm)", label_pos=(1160, 848))
draw_wire([(760, 830), (650, 830), (650, 1060), (1260, 1060), (1260, 920), (1380, 920)], C_RLY, label="P27 → IN2 (Quạt)", label_pos=(1160, 928))

# Right Signals: OLED #1 (P22/P21), OLED #2 (P17/P16), DHT11 (P4)
draw_wire([(1140, 305), (1410, 308)], C_I2C1, label="P22 → SCK1", label_pos=(1175, 280))
draw_wire([(1140, 345), (1410, 345)], C_I2C1, label="P21 → SDA1", label_pos=(1175, 352))
draw_wire([(1140, 525), (1410, 530)], C_I2C2, label="P17 → SCK2", label_pos=(1175, 500))
draw_wire([(1140, 565), (1410, 565)], C_I2C2, label="P16 → SDA2", label_pos=(1175, 572))
draw_wire([(1140, 670), (1250, 670), (1250, 686), (1410, 686)], C_SIG, label="P4 → DHT11", label_pos=(1160, 644))

# +5V Power Rail from S-25-5 (445, 1025) -> Relay DC+ (1380, 1055) -> Relay COM1 & COM2
draw_wire([(445, 1025), (595, 1025), (595, 1210), (1330, 1210), (1330, 1055), (1380, 1055)], C_5V, width=5, label="+5V từ S-25-5 (Relay & Tải)", label_pos=(790, 1185))
draw_wire([(1330, 1210), (1865, 1210), (1865, 875), (1825, 875)], C_5V, width=4)
draw_wire([(1865, 1020), (1825, 1020)], C_5V, width=4)

# Relay NO -> Pump & Fan
draw_wire([(1825, 915), (1920, 915)], C_LOAD, width=4)
draw_wire([(1825, 1060), (1878, 1060), (1878, 1080), (1920, 1080)], C_LOAD, width=4)

# GND Common Rail at y = 1250
draw_wire([(445, 1085), (555, 1085), (555, 1250), (2215, 1250)], C_GND, width=5, label="GND CHUNG (V- của S-25-5 nối chung GND ESP32 & toàn bộ mạch)", label_pos=(780, 1258))
# GND taps
draw_wire([(445, 465), (495, 465), (495, 1250)], C_GND, width=2)
draw_wire([(445, 740), (495, 740)], C_GND, width=2)
draw_wire([(760, 915), (720, 915), (720, 1250)], C_GND, width=3)
draw_wire([(1140, 240), (1360, 240), (1360, 1250)], C_GND, width=2)
draw_wire([(1140, 410), (1360, 410)], C_GND, width=2)
draw_wire([(1410, 278), (1360, 278)], C_GND, width=2)
draw_wire([(1410, 505), (1360, 505)], C_GND, width=2)
draw_wire([(1410, 746), (1360, 746)], C_GND, width=2)
draw_wire([(1380, 1110), (1360, 1110)], C_GND, width=3)
draw_wire([(1920, 955), (1895, 955), (1895, 1250)], C_GND, width=3)
draw_wire([(1920, 1120), (1895, 1120)], C_GND, width=3)

# ==================== FOOTER NOTES ====================
draw.rounded_rectangle([30, 1300, W - 30, 1435], radius=12, fill=(15, 23, 42))
draw.text((55, 1314), "KIỂM TRA ĐÚNG/SAI & LƯU Ý KHI LẮP MẠCH THỰC TẾ:", fill=(52, 211, 153), font=f_box_title)
draw.text((55, 1348), "• Sơ đồ bạn gửi ĐÚNG hoàn toàn chân GPIO (P4, P21/22, P25, P26, P27, P34), nhưng thiếu phần vẽ tải Bơm/Quạt nối vào COM1-NO1, COM2-NO2 và màn OLED #2 (P16/P17).", fill=(226, 232, 240), font=f_txt)
draw.text((55, 1376), "• OLED 128×64 (SSD1306) chạy 3.3V (địa chỉ 0x3C) — KHÔNG dùng thư viện LCD 16x2. Firmware smart_garden_esp32.ino đã được viết lại cho 2 màn OLED 128×64.", fill=(186, 230, 253), font=f_txt)
draw.text((55, 1404), "• Relay 4 kênh DC+/DC-: gạt jumper sang kích mức CAO (H) để tương thích 100% logic 3.3V của ESP32 (nếu relay chỉ kích mức thấp cố định, đổi RELAY_ACTIVE_LOW = true trong code).", fill=(254, 240, 138), font=f_txt)

img.save(OUT_PATH)
print("Saved updated NodeMCU-32S OLED wiring diagram:", OUT_PATH)
