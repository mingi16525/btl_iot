# Hướng Dẫn Đấu Nối Phần Cứng ESP32 NodeMCU-32S (38-pin) — Vườn Thông Minh

Sơ đồ hình ảnh chi tiết: [`SoDo_DauNoi_ESP32_SmartGarden.png`](./SoDo_DauNoi_ESP32_SmartGarden.png)

## 1. Bảng nối chân chuẩn theo đúng vị trí trái/phải của NodeMCU-32S

| Thiết bị | Chân thiết bị | Chân trên NodeMCU-32S / Nguồn | Vị trí trên board |
| :--- | :--- | :--- | :--- |
| **Cảm biến độ ẩm đất** | `VCC / AO / GND` | `3.3V / P34 (GPIO 34) / GND` | Bên trái (ADC1_CH6) |
| **Hai LED trắng (Quang hợp)** | `2 nhánh // (mỗi LED 1 trở 220Ω)` | `P25 (GPIO 25) / GND` | Bên trái |
| **Relay 4 kênh (Logic)** | `IN1 (Bơm) / IN2 (Quạt)` | `P26 (GPIO 26) / P27 (GPIO 27)` | Bên trái |
| **Relay 4 kênh (Nguồn & Tải)** | `DC+ / DC- / COM1,2 / NO1 / NO2` | `S-25-5 (V+) / V- chung GND / V+ / Bơm(+) / Quạt(+)` | Nguồn ngoài 5V-5A |
| **OLED 128×64 #1 (`0x3C`)** | `VDD / GND / SCK / SDA` | `3.3V / GND / P22 / P21` | Bên phải (Bus `Wire`) |
| **OLED 128×64 #2 (`0x3C`)** | `VDD / GND / SCK / SDA` | `3.3V / GND / P17 / P16` | Bên phải (Bus `Wire1`) |
| **Cảm biến DHT11** | `VCC / DATA / GND` | `3.3V / P4 (GPIO 4) / GND` | Bên phải |
| **Nguồn ESP32** | Cổng `USB` (hoặc `5V VIN`) | Cắm USB máy tính (không cắm đồng thời `5V VIN`) | Đáy board |

## 2. Thư viện cần cài trên Arduino IDE (Library Manager)
1. **Adafruit SSD1306** (cài kèm **Adafruit GFX Library** khi được hỏi)
2. **DHT sensor library** (by Adafruit) + **Adafruit Unified Sensor**
3. **WebSockets** (by Markus Sattler / Links2004)
4. **ArduinoJson** (by Benoit Blanchon — bản v7.x)
