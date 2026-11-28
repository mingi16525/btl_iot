/**
 * ============================================================================
 * SMART GARDEN IoT — FIRMWARE ESP32 NodeMCU-32S (Arduino Framework)
 * File: d:\2026.1\IoT\BTL\BTL_IoT\firmware\smart_garden_esp32.ino
 *
 * TÍNH NĂNG NỔI BẬT:
 *   - Tự động lưu & đọc Wi-Fi (SSID/Password) từ bộ nhớ Flash NVS (Preferences.h).
 *   - Nếu chưa có Wi-Fi hoặc không bắt được mạng (sau 15s lúc khởi động, hoặc mất
 *     Wi-Fi > 60s khi đang chạy): ESP32 tự động phát Wi-Fi Captive Portal:
 *       + Tên Wi-Fi (AP) : SmartGarden_Setup
 *       + Mật khẩu       : 12345678
 *       + Địa chỉ cấu hình: http://192.168.4.1 (tự bật khi điện thoại kết nối)
 *     Người dùng nhập SSID & Password -> ESP32 lưu vào Flash -> tự động Boot lại!
 *
 * SƠ ĐỒ CHÂN NodeMCU-32S (38 PIN):
 *   - DHT11                 : DATA -> P4 (GPIO 4), VCC -> 3.3V, GND -> GND
 *   - Cảm biến độ ẩm đất    : AO   -> P34 (GPIO 34 / ADC1_CH6), VCC -> 3.3V, GND -> GND
 *   - Hai LED trắng (220Ω)  : P25 (GPIO 25) -> 2 nhánh song song (mỗi LED 1 trở 220Ω) -> GND
 *   - Relay 4 kênh (5V)     : IN1 (Bơm) -> P26, IN2 (Quạt) -> P27, IN3/IN4 bỏ trống
 *   - OLED 128x64 #1 (Wire) : VDD -> 3.3V, GND -> GND, SDA -> P21, SCK -> P22 (0x3C)
 *   - OLED 128x64 #2 (Wire1): VDD -> 3.3V, GND -> GND, SDA -> P16, SCK -> P17 (0x3C)
 *
 * THƯ VIỆN CẦN CÀI TRONG ARDUINO IDE (Library Manager):
 *   1. Adafruit SSD1306 (+ Adafruit GFX Library)
 *   2. DHT sensor library (by Adafruit) + Adafruit Unified Sensor
 *   3. WebSockets (by Markus Sattler - Links2004)
 *   4. ArduinoJson (by Benoit Blanchon - v7.x)
 *   (WiFi.h, WebServer.h, DNSServer.h, Preferences.h có sẵn trong ESP32 Core!)
 * ============================================================================
 */

#include <WiFi.h>
#include <WebServer.h>
#include <DNSServer.h>
#include <Preferences.h>
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <DHT.h>
#include <WebSocketsClient.h>
#include <ArduinoJson.h>

// ==================== 1. CẤU HÌNH SERVER & AP PORTAL ====================
const char* AP_SSID         = "SmartGarden_Setup";
const char* AP_PASS         = "12345678";           // Tối thiểu 8 ký tự
const byte  DNS_PORT        = 53;

const bool  USE_SSL         = true;                 // false nếu test LAN nội bộ
const char* SERVER_HOST     = "iot.mlem.food";      // Đổi thành IP máy tính nếu test LAN
const uint16_t SERVER_PORT  = 443;                  // 8910 nếu test LAN
const char* DEVICE_ID       = "garden_01";
const char* DEVICE_TOKEN    = "smartgarden_secret_2026";

// ==================== 2. CẤU HÌNH CHÂN NodeMCU-32S ====================
#define DHT_PIN         4    // P4  (Bên phải)
#define DHT_TYPE        DHT11
#define SOIL_ADC_PIN    34   // P34 (Bên trái - ADC1_CH6)

#define LED_GROW_PIN    25   // P25 (Bên trái - 2 LED trắng mắc // mỗi LED 1 trở 220Ω)
#define RELAY_PUMP_PIN  26   // P26 (Bên trái - Relay IN1: Máy bơm)
#define RELAY_FAN_PIN   27   // P27 (Bên trái - Relay IN2: Quạt)

// Gạt jumper Relay sang kích mức CAO (H) -> false; nếu chỉ kích mức THẤP -> true
#define RELAY_ACTIVE_LOW false

// 2 Bus I2C độc lập cho 2 màn OLED 0.96" 128x64 (0x3C)
#define OLED1_SDA       21
#define OLED1_SCL       22
#define OLED2_SDA       16
#define OLED2_SCL       17
#define OLED_ADDR       0x3C
#define SCREEN_WIDTH    128
#define SCREEN_HEIGHT   64

// Hiệu chuẩn cảm biến độ ẩm đất
#define SOIL_RAW_DRY    3400
#define SOIL_RAW_WET    1300

// ==================== 3. ĐỐI TƯỢNG & BIẾN TRẠNG THÁI ====================
DHT dht(DHT_PIN, DHT_TYPE);
Adafruit_SSD1306 oled1(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, -1);
Adafruit_SSD1306 oled2(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire1, -1);
WebSocketsClient webSocket;

Preferences prefs;
WebServer portalServer(80);
DNSServer dnsServer;

bool isPortalMode = false;
String savedSsid = "";
String savedPass = "";
String cachedWifiOptions = ""; // Lưu sẵn danh sách Wi-Fi đã quét trước khi phát AP

bool oled1Ready = false;
bool oled2Ready = false;

float currentTemp = 0.0;
float currentHum  = 0.0;
int   currentSoilRaw = 0;
int   currentSoilPct = 0;

bool pumpState = false;
bool fanState  = false;
bool ledState  = false;
String currentMode = "AUTO";

int   soilDryPct = 35;
int   soilWetPct = 65;
float tempHighC  = 32.0;
float tempLowC   = 29.0;

unsigned long pumpOffAtMs = 0;
const unsigned long PUMP_MAX_RUN_MS = 30000;

bool wsConnected = false;
unsigned long lastSensorMs     = 0;
unsigned long lastTelemetryMs  = 0;
unsigned long lastWifiCheckMs  = 0;
unsigned long wifiLostSinceMs  = 0;
const unsigned long WIFI_LOST_TO_AP_MS = 60000; // Mất Wi-Fi quá 60s -> tự phát AP cấu hình lại

// ==================== 4. ĐIỀU KHIỂN PHẦN CỨNG ====================
void writeRelay(uint8_t pin, bool on) {
  if (RELAY_ACTIVE_LOW) {
    digitalWrite(pin, on ? LOW : HIGH);
  } else {
    digitalWrite(pin, on ? HIGH : LOW);
  }
}

void applyOutputs() {
  writeRelay(RELAY_PUMP_PIN, pumpState);
  writeRelay(RELAY_FAN_PIN, fanState);
  digitalWrite(LED_GROW_PIN, ledState ? HIGH : LOW);
}

// ==================== 5. HIỂN THỊ 2 MÀN HÌNH OLED 128x64 ====================
void showPortalOLED() {
  if (oled1Ready) {
    oled1.clearDisplay();
    oled1.setTextColor(SSD1306_WHITE);
    oled1.setTextSize(1);
    oled1.setCursor(0, 0);
    oled1.println("== WIFI SETUP MODE ==");
    oled1.drawLine(0, 10, 127, 10, SSD1306_WHITE);
    oled1.setCursor(0, 16);
    oled1.print("WiFi: ");
    oled1.println(AP_SSID);
    oled1.setCursor(0, 30);
    oled1.print("Pass: ");
    oled1.println(AP_PASS);
    oled1.setCursor(0, 44);
    oled1.println("Web : 192.168.4.1");
    oled1.display();
  }
}

void updateOLEDs() {
  if (isPortalMode) {
    showPortalOLED();
  } else if (oled1Ready) {
    oled1.clearDisplay();
    oled1.setTextColor(SSD1306_WHITE);
    oled1.setTextSize(1);
    oled1.setCursor(0, 0);
    oled1.print("SMART GARDEN  ");
    oled1.print(wsConnected ? "[NET]" : "[OFF]");
    oled1.drawLine(0, 10, 127, 10, SSD1306_WHITE);

    oled1.setCursor(0, 15);
    oled1.printf("Temp: %.1f C", currentTemp);
    oled1.setCursor(0, 29);
    oled1.printf("Hum : %.1f %%", currentHum);
    oled1.setCursor(0, 43);
    oled1.printf("Soil: %d%% (%s)", currentSoilPct, (currentSoilPct < soilDryPct) ? "DRY" : "OK");

    oled1.drawRect(0, 55, 128, 8, SSD1306_WHITE);
    int barW = map(currentSoilPct, 0, 100, 0, 124);
    if (barW > 0) oled1.fillRect(2, 57, barW, 4, SSD1306_WHITE);
    oled1.display();
  }

  if (oled2Ready) {
    oled2.clearDisplay();
    oled2.setTextColor(SSD1306_WHITE);
    oled2.setTextSize(1);
    oled2.setCursor(0, 0);
    oled2.printf("MODE: %-6s %s", currentMode.c_str(),
                 isPortalMode ? "SETUP" : (wsConnected ? "ONLINE" : "LOCAL"));
    oled2.drawLine(0, 10, 127, 10, SSD1306_WHITE);

    oled2.setCursor(0, 16);
    oled2.printf("PUMP (IN1): %s", pumpState ? "ON" : "OFF");
    oled2.setCursor(0, 30);
    oled2.printf("FAN  (IN2): %s", fanState ? "ON" : "OFF");
    oled2.setCursor(0, 44);
    oled2.printf("LED  (P25): %s", ledState ? "ON" : "OFF");
    oled2.setCursor(0, 56);
    oled2.print(isPortalMode ? "192.168.4.1" : "iot.mlem.food");
    oled2.display();
  }
}

// ==================== 6. SCAN WI-FI, LƯU FLASH (NVS) & CAPTIVE PORTAL ====================
void loadWifiFromFlash() {
  prefs.begin("wifi_cfg", true); // Chỉ đọc
  savedSsid = prefs.getString("ssid", "");
  savedPass = prefs.getString("pass", "");
  prefs.end();
}

void saveWifiToFlash(const String& ssid, const String& pass) {
  prefs.begin("wifi_cfg", false); // Đọc & ghi vào Flash NVS
  prefs.putString("ssid", ssid);
  prefs.putString("pass", pass);
  prefs.end();
}

/**
 * Quét tất cả mạng Wi-Fi 2.4GHz xung quanh TRƯỚC khi kết nối hoặc phát AP.
 * - Lưu sẵn danh sách HTML <option> vào cachedWifiOptions để trang cấu hình mở tức thì.
 * - Trả về true nếu tìm thấy targetSsid trong vùng phủ sóng, ngược lại false.
 */
bool scanWifiNetworks(const String& targetSsid) {
  Serial.println("[WIFI] Dang quet cac mang Wi-Fi 2.4GHz xung quanh...");
  if (oled1Ready) {
    oled1.clearDisplay();
    oled1.setTextSize(1);
    oled1.setTextColor(SSD1306_WHITE);
    oled1.setCursor(0, 16);
    oled1.println("SMART GARDEN IoT");
    oled1.println("Scanning Wi-Fi...");
    oled1.display();
  }

  WiFi.mode(WIFI_STA);
  WiFi.disconnect(true);
  delay(100);

  int n = WiFi.scanNetworks(false, false);
  cachedWifiOptions = "";
  bool foundTarget = false;

  Serial.printf("[WIFI] Tim thay %d mang Wi-Fi:\n", n);
  for (int i = 0; i < n && i < 20; i++) {
    String s = WiFi.SSID(i);
    if (s.length() == 0) continue;
    int rssi = WiFi.RSSI(i);
    Serial.printf("  %d) %s (%d dBm)\n", i + 1, s.c_str(), rssi);
    if (targetSsid.length() > 0 && s == targetSsid) {
      foundTarget = true;
    }
    // Escape dấu ngoặc kép để an toàn HTML
    String safeS = s;
    safeS.replace("\"", "&quot;");
    cachedWifiOptions += "<option value=\"" + safeS + "\">" + safeS + " (" + String(rssi) + " dBm)</option>";
  }
  WiFi.scanDelete();
  return foundTarget;
}

String buildPortalHtml() {
  String html = R"rawliteral(
<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Cấu hình Wi-Fi — Vườn Thông Minh</title>
<style>
  body{font-family:system-ui,sans-serif;background:#0f172a;color:#e2e8f0;margin:0;padding:20px;display:flex;justify-content:center}
  .box{background:#1e293b;border:1px solid #334155;border-radius:14px;padding:22px;width:100%;max-width:380px}
  h2{color:#34d399;margin:0 0 6px}
  p{color:#94a3b8;font-size:13px;margin:0 0 16px}
  label{display:block;font-size:13px;color:#cbd5e1;margin:10px 0 4px}
  input,select{width:100%;box-sizing:border-box;padding:10px;border-radius:8px;border:1px solid #475569;background:#0f172a;color:#fff;font-size:15px}
  button{margin-top:16px;width:100%;padding:12px;border:none;border-radius:8px;background:#10b981;color:#fff;font-weight:700;font-size:15px;cursor:pointer}
</style>
</head>
<body>
<div class="box">
  <h2>🌿 Cấu hình Wi-Fi ESP32</h2>
  <p>Chọn hoặc nhập tên Wi-Fi (2.4GHz) và mật khẩu để lưu vào bộ nhớ Flash của Vườn Thông Minh.</p>
  <form method="POST" action="/save">
    <label>Chọn nhanh mạng Wi-Fi đã quét:</label>
    <select onchange="if(this.value) document.getElementById('ssid').value=this.value">
      <option value="">-- Chọn mạng Wi-Fi --</option>)rawliteral";
  html += cachedWifiOptions;
  html += R"rawliteral(
    </select>
    <label>Tên Wi-Fi (SSID):</label>
    <input id="ssid" name="ssid" required placeholder="Nhập tên Wi-Fi 2.4GHz" value=")rawliteral";
  html += savedSsid;
  html += R"rawliteral(">
    <label>Mật khẩu Wi-Fi (Password):</label>
    <input name="pass" type="password" placeholder="Nhập mật khẩu Wi-Fi">
    <button type="submit">💾 Lưu vào Flash &amp; Khởi động lại</button>
  </form>
</div>
</body>
</html>
)rawliteral";
  return html;
}

void handlePortalRoot() {
  portalServer.send(200, "text/html; charset=utf-8", buildPortalHtml());
}

void handlePortalSave() {
  String newSsid = portalServer.arg("ssid");
  String newPass = portalServer.arg("pass");
  newSsid.trim();

  if (newSsid.length() == 0) {
    portalServer.send(400, "text/html; charset=utf-8", "<h3>SSID không được để trống!</h3><a href='/'>Quay lại</a>");
    return;
  }

  // Lưu vào bộ nhớ Flash NVS
  saveWifiToFlash(newSsid, newPass);
  Serial.printf("[FLASH] Da luu Wi-Fi moi: SSID='%s' -> Dang khoi dong lai ESP32...\n", newSsid.c_str());

  String okHtml =
      "<!DOCTYPE html><html lang='vi'><head><meta charset='UTF-8'>"
      "<meta name='viewport' content='width=device-width,initial-scale=1'></head>"
      "<body style='font-family:sans-serif;background:#0f172a;color:#34d399;text-align:center;padding:40px'>"
      "<h2>✅ Đã lưu Wi-Fi vào Flash!</h2>"
      "<p style='color:#e2e8f0'>SSID: <b>" + newSsid + "</b></p>"
      "<p style='color:#94a3b8'>ESP32 đang khởi động lại để kết nối tới mạng mới và Server <b>iot.mlem.food</b>...</p>"
      "</body></html>";
  portalServer.send(200, "text/html; charset=utf-8", okHtml);

  if (oled1Ready) {
    oled1.clearDisplay();
    oled1.setTextSize(1);
    oled1.setTextColor(SSD1306_WHITE);
    oled1.setCursor(0, 16);
    oled1.println("WiFi Saved to Flash!");
    oled1.println(newSsid);
    oled1.println("Rebooting...");
    oled1.display();
  }

  delay(2000);
  ESP.restart(); // Boot lại ESP32 với Wi-Fi mới
}

void startWifiConfigPortal() {
  isPortalMode = true;
  wsConnected = false;
  WiFi.disconnect(true);
  delay(200);

  WiFi.mode(WIFI_AP); // Đã quét sẵn danh sách Wi-Fi trước đó -> chạy thuần WIFI_AP cực ổn định!
  WiFi.softAP(AP_SSID, AP_PASS);
  IPAddress apIP = WiFi.softAPIP();

  // Captive Portal: chuyển hướng mọi domain về 192.168.4.1
  dnsServer.start(DNS_PORT, "*", apIP);

  portalServer.on("/", HTTP_GET, handlePortalRoot);
  portalServer.on("/save", HTTP_POST, handlePortalSave);
  portalServer.onNotFound(handlePortalRoot); // Captive portal redirect
  portalServer.begin();

  Serial.println("====================================================");
  Serial.println("[AP MODE] Khong bat duoc Wi-Fi -> Phat AP cau hinh!");
  Serial.printf("  SSID : %s\n", AP_SSID);
  Serial.printf("  PASS : %s\n", AP_PASS);
  Serial.printf("  URL  : http://%s\n", apIP.toString().c_str());
  Serial.println("====================================================");
  updateOLEDs();
}

bool connectSavedWifi(int timeoutSec = 15) {
  if (savedSsid.length() == 0) {
    Serial.println("[WIFI] Chua co Wi-Fi nao duoc luu trong Flash.");
    return false;
  }

  WiFi.mode(WIFI_STA);
  WiFi.begin(savedSsid.c_str(), savedPass.c_str());
  Serial.printf("[WIFI] Dang ket noi toi '%s'", savedSsid.c_str());

  if (oled1Ready) {
    oled1.clearDisplay();
    oled1.setTextSize(1);
    oled1.setTextColor(SSD1306_WHITE);
    oled1.setCursor(0, 10);
    oled1.println("SMART GARDEN IoT");
    oled1.println("Connecting WiFi:");
    oled1.println(savedSsid);
    oled1.display();
  }

  int tries = 0;
  while (WiFi.status() != WL_CONNECTED && tries < timeoutSec * 2) {
    delay(500);
    Serial.print(".");
    tries++;
  }
  Serial.println();

  if (WiFi.status() == WL_CONNECTED) {
    Serial.print("[WIFI] Ket noi thanh cong! IP: ");
    Serial.println(WiFi.localIP());
    return true;
  }
  Serial.println("[WIFI] Ket noi that bai!");
  return false;
}

// ==================== 7. ĐỌC CẢM BIẾN & LOGIC AUTO ====================
void readSensors() {
  float t = dht.readTemperature();
  float h = dht.readHumidity();
  if (!isnan(t) && !isnan(h)) {
    currentTemp = t;
    currentHum  = h;
  }

  long sum = 0;
  for (int i = 0; i < 8; i++) {
    sum += analogRead(SOIL_ADC_PIN);
    delay(2);
  }
  currentSoilRaw = sum / 8;
  int pct = map(currentSoilRaw, SOIL_RAW_DRY, SOIL_RAW_WET, 0, 100);
  currentSoilPct = constrain(pct, 0, 100);
}

void runAutoLogic() {
  if (currentMode != "AUTO") return;

  if (!pumpState && currentSoilPct < soilDryPct) {
    pumpState = true;
    pumpOffAtMs = millis() + 15000;
  } else if (pumpState && currentSoilPct >= soilWetPct) {
    pumpState = false;
    pumpOffAtMs = 0;
  }

  if (!fanState && currentTemp > tempHighC) {
    fanState = true;
  } else if (fanState && currentTemp <= tempLowC) {
    fanState = false;
  }
}

// ==================== 8. WEBSOCKET GIAO TIẾP SERVER ====================
void sendTelemetry() {
  if (!wsConnected || isPortalMode) return;

  JsonDocument doc;
  doc["type"] = "telemetry";
  doc["device_id"] = DEVICE_ID;
  doc["temp"] = serialized(String(currentTemp, 1));
  doc["hum"] = serialized(String(currentHum, 1));
  doc["soil_raw"] = currentSoilRaw;
  doc["soil_pct"] = currentSoilPct;
  doc["mode"] = currentMode;
  doc["uptime_s"] = millis() / 1000;

  JsonObject relays = doc["relays"].to<JsonObject>();
  relays["pump"] = pumpState;
  relays["fan"]  = fanState;
  relays["led"]  = ledState;

  String out;
  serializeJson(doc, out);
  webSocket.sendTXT(out);
}

void handleServerMessage(const char* payload) {
  JsonDocument doc;
  if (deserializeJson(doc, payload)) return;

  String type = doc["type"] | "";
  if (type == "command") {
    JsonObject p = doc["payload"];
    if (!p["mode"].isNull()) currentMode = p["mode"].as<String>();
    if (!p["pump"].isNull()) {
      pumpState = p["pump"].as<bool>();
      if (pumpState) {
        unsigned long durMs = p["duration_s"].isNull()
                                ? PUMP_MAX_RUN_MS
                                : (unsigned long)p["duration_s"].as<int>() * 1000UL;
        if (durMs > PUMP_MAX_RUN_MS) durMs = PUMP_MAX_RUN_MS;
        pumpOffAtMs = millis() + durMs;
      } else {
        pumpOffAtMs = 0;
      }
    }
    if (!p["fan"].isNull()) fanState = p["fan"].as<bool>();
    if (!p["led"].isNull()) ledState = p["led"].as<bool>();

    applyOutputs();
    updateOLEDs();

    JsonDocument ack;
    ack["type"] = "ack";
    ack["cmd_id"] = doc["cmd_id"] | "";
    ack["ok"] = true;
    String ackStr;
    serializeJson(ack, ackStr);
    webSocket.sendTXT(ackStr);
    sendTelemetry();
  } else if (type == "config") {
    if (!doc["mode"].isNull()) currentMode = doc["mode"].as<String>();
    JsonObject th = doc["thresholds"];
    if (!th.isNull()) {
      if (!th["soil_dry_pct"].isNull()) soilDryPct = th["soil_dry_pct"].as<int>();
      if (!th["soil_wet_pct"].isNull()) soilWetPct = th["soil_wet_pct"].as<int>();
      if (!th["temp_high_c"].isNull())  tempHighC  = th["temp_high_c"].as<float>();
      if (!th["temp_low_c"].isNull())   tempLowC   = th["temp_low_c"].as<float>();
    }
    JsonObject r = doc["relays"];
    if (!r.isNull() && currentMode == "MANUAL") {
      if (!r["pump"].isNull()) pumpState = r["pump"].as<bool>();
      if (!r["fan"].isNull())  fanState  = r["fan"].as<bool>();
      if (!r["led"].isNull())  ledState  = r["led"].as<bool>();
      applyOutputs();
    }
    updateOLEDs();
  }
}

void onWebSocketEvent(WStype_t type, uint8_t* payload, size_t length) {
  switch (type) {
    case WStype_CONNECTED:
      wsConnected = true;
      Serial.println("[WS] Da ket noi toi Server Smart Garden!");
      updateOLEDs();
      sendTelemetry();
      break;
    case WStype_DISCONNECTED:
      wsConnected = false;
      Serial.println("[WS] Mat ket noi Server...");
      updateOLEDs();
      break;
    case WStype_TEXT:
      Serial.printf("[WS] <- %s\n", (char*)payload);
      handleServerMessage((char*)payload);
      break;
    default:
      break;
  }
}

// ==================== 9. SETUP & LOOP ====================
void setup() {
  Serial.begin(115200);
  delay(200);

  pinMode(RELAY_PUMP_PIN, OUTPUT);
  pinMode(RELAY_FAN_PIN, OUTPUT);
  pinMode(LED_GROW_PIN, OUTPUT);
  pinMode(SOIL_ADC_PIN, INPUT);
  applyOutputs();

  // Khởi tạo 2 bus I2C cho 2 màn OLED 128x64
  Wire.begin(OLED1_SDA, OLED1_SCL);
  Wire1.begin(OLED2_SDA, OLED2_SCL);
  oled1Ready = oled1.begin(SSD1306_SWITCHCAPVCC, OLED_ADDR);
  oled2Ready = oled2.begin(SSD1306_SWITCHCAPVCC, OLED_ADDR);

  dht.begin();

  // 1. Đọc Wi-Fi đã lưu từ Flash NVS
  loadWifiFromFlash();

  // 2. Quét danh sách Wi-Fi xung quanh TRƯỚC khi kết nối (lưu sẵn danh sách cho Portal)
  bool savedFound = scanWifiNetworks(savedSsid);

  // 3. Nếu không tìm thấy Wi-Fi đã lưu hoặc kết nối thất bại -> tự động phát AP cấu hình
  if (!savedFound || !connectSavedWifi(15)) {
    if (!savedFound && savedSsid.length() > 0) {
      Serial.printf("[WIFI] Khong thay mang '%s' trong vung phu song -> chuyen AP ngay!\n", savedSsid.c_str());
    }
    startWifiConfigPortal();
    return;
  }

  // Kết nối WebSocket tới Server iot.mlem.food
  String wsPath = String("/ws/esp32?device_id=") + DEVICE_ID + "&token=" + DEVICE_TOKEN;
  webSocket.setExtraHeaders("User-Agent: SmartGarden-ESP32/1.0");
  if (USE_SSL) {
    webSocket.beginSSL(SERVER_HOST, SERVER_PORT, wsPath);
  } else {
    webSocket.begin(SERVER_HOST, SERVER_PORT, wsPath);
  }
  webSocket.onEvent(onWebSocketEvent);
  webSocket.setReconnectInterval(5000);
  webSocket.enableHeartbeat(15000, 3000, 2);
}

void loop() {
  unsigned long now = millis();

  // Chế độ phát Wi-Fi cấu hình (Captive Portal)
  if (isPortalMode) {
    dnsServer.processNextRequest();
    portalServer.handleClient();
  } else {
    webSocket.loop();

    // Kiểm tra nếu mất Wi-Fi quá 60s -> tự động chuyển sang phát AP cấu hình lại
    if (WiFi.status() != WL_CONNECTED) {
      if (wifiLostSinceMs == 0) {
        wifiLostSinceMs = now;
      } else if (now - wifiLostSinceMs >= WIFI_LOST_TO_AP_MS) {
        scanWifiNetworks(savedSsid); // Quét lại danh sách Wi-Fi trước khi phát AP
        startWifiConfigPortal();
        return;
      }
      if (now - lastWifiCheckMs >= 10000) {
        lastWifiCheckMs = now;
        WiFi.reconnect();
      }
    } else {
      wifiLostSinceMs = 0;
    }
  }

  // Giới hạn thời gian chạy máy bơm an toàn
  if (pumpState && pumpOffAtMs > 0 && now >= pumpOffAtMs) {
    pumpState = false;
    pumpOffAtMs = 0;
    applyOutputs();
    updateOLEDs();
    sendTelemetry();
  }

  // Vẫn duy trì đọc cảm biến & chế độ AUTO bảo vệ cây ngay cả khi ở chế độ Setup Wi-Fi
  if (now - lastSensorMs >= 2000) {
    lastSensorMs = now;
    readSensors();
    runAutoLogic();
    applyOutputs();
    updateOLEDs();
  }

  // Gửi telemetry lên Server mỗi 2 giây khi đã kết nối
  if (!isPortalMode && wsConnected && (now - lastTelemetryMs >= 2000)) {
    lastTelemetryMs = now;
    sendTelemetry();
  }
}
