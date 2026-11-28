import 'dart:async';
import 'dart:convert';

import 'package:app_links/app_links.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';
import 'package:web_socket_channel/web_socket_channel.dart';

void main() {
  runApp(const SmartGardenApp());
}

class SmartGardenApp extends StatelessWidget {
  const SmartGardenApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Vườn Thông Minh IoT',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        useMaterial3: true,
        colorSchemeSeed: const Color(0xFF10B981),
        brightness: Brightness.dark,
        scaffoldBackgroundColor: const Color(0xFF0F172A),
        cardTheme: const CardThemeData(
          color: Color(0xFF1E293B),
          elevation: 0,
        ),
      ),
      home: const GardenHomePage(),
    );
  }
}

class GardenHomePage extends StatefulWidget {
  const GardenHomePage({super.key});

  @override
  State<GardenHomePage> createState() => _GardenHomePageState();
}

class _GardenHomePageState extends State<GardenHomePage> {
  static const String _defaultServerUrl = 'https://iot.mlem.food';

  int _tabIndex = 0;
  String _serverUrl = _defaultServerUrl;

  // Trạng thái kết nối & cảm biến
  bool _wsConnected = false;
  bool _espOnline = false;
  double _temp = 0.0;
  double _hum = 0.0;
  int _soilPct = 0;
  String _lastSeen = '--';

  // Trạng thái 3 cụm thiết bị & chế độ
  bool _pump = false;
  bool _fan = false;
  bool _led = false;
  String _mode = 'AUTO';

  // Ngưỡng tự động
  int _soilDry = 35;
  int _soilWet = 65;
  double _tempHigh = 32.0;
  double _tempLow = 29.0;

  WebSocketChannel? _channel;
  Timer? _reconnectTimer;
  late final AppLinks _appLinks;
  StreamSubscription<Uri>? _linkSub;

  final _serverCtrl = TextEditingController(text: _defaultServerUrl);
  final _soilDryCtrl = TextEditingController(text: '35');
  final _soilWetCtrl = TextEditingController(text: '65');
  final _tempHighCtrl = TextEditingController(text: '32.0');
  final _tempLowCtrl = TextEditingController(text: '29.0');

  @override
  void initState() {
    super.initState();
    _initApp();
  }

  Future<void> _initApp() async {
    final prefs = await SharedPreferences.getInstance();
    final savedUrl = prefs.getString('server_url') ?? _defaultServerUrl;
    setState(() {
      _serverUrl = savedUrl;
      _serverCtrl.text = savedUrl;
    });
    _connectWebSocket();
    _initDeepLinks();
  }

  @override
  void dispose() {
    _reconnectTimer?.cancel();
    _linkSub?.cancel();
    _channel?.sink.close();
    _serverCtrl.dispose();
    _soilDryCtrl.dispose();
    _soilWetCtrl.dispose();
    _tempHighCtrl.dispose();
    _tempLowCtrl.dispose();
    super.dispose();
  }

  // ==================== XỬ LÝ DEEP LINK TỪ GEMINI (TẦNG 1) ====================
  Future<void> _initDeepLinks() async {
    _appLinks = AppLinks();

    // Trường hợp App được mở từ trạng thái tắt hoàn toàn qua Gemini Deep Link
    try {
      final initialUri = await _appLinks.getInitialLink();
      if (initialUri != null) {
        _handleDeepLink(initialUri);
      }
    } catch (_) {}

    // Trường hợp App đang chạy nền và nhận lệnh mới từ Gemini Deep Link
    _linkSub = _appLinks.uriLinkStream.listen((Uri uri) {
      _handleDeepLink(uri);
    }, onError: (_) {});
  }

  Future<void> _handleDeepLink(Uri uri) async {
    if (uri.scheme != 'smartgarden' || uri.host != 'control') return;

    final params = uri.queryParameters;
    final body = <String, dynamic>{'source': 'gemini_deeplink'};
    final descParts = <String>[];

    final device = params['device']?.toLowerCase();
    final stateStr = params['state']?.toLowerCase();
    final modeStr = params['mode']?.toUpperCase();
    final durStr = params['duration'];

    if (device != null &&
        (device == 'pump' || device == 'fan' || device == 'led') &&
        (stateStr == 'on' || stateStr == 'off')) {
      final isOn = stateStr == 'on';
      body[device] = isOn;
      final label = device == 'pump'
          ? 'Máy bơm'
          : (device == 'fan' ? 'Quạt tản nhiệt' : 'Đèn LED quang hợp');
      descParts.add('${isOn ? "Bật" : "Tắt"} $label');
    }

    if (durStr != null) {
      final sec = int.tryParse(durStr);
      if (sec != null && sec >= 1 && sec <= 60) {
        body['duration_s'] = sec;
        descParts.add('(${sec}s)');
      }
    }

    if (modeStr == 'AUTO' || modeStr == 'MANUAL') {
      body['mode'] = modeStr;
      descParts.add('Chế độ $modeStr');
    }

    if (body.length <= 1) return;

    final ok = await _sendControlPayload(body);
    if (!mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(
          ok
              ? 'Gemini → ${descParts.join(" ")} thành công!'
              : 'Lỗi gửi lệnh từ Gemini tới Server!',
        ),
        backgroundColor: ok ? Colors.green : Colors.redAccent,
      ),
    );
  }

  // ==================== WEBSOCKET REALTIME ====================
  String _buildWsUrl() {
    final clean = _serverUrl.replaceAll(RegExp(r'/$'), '');
    if (clean.startsWith('https://')) {
      return '${clean.replaceFirst('https://', 'wss://')}/ws/client';
    }
    return '${clean.replaceFirst('http://', 'ws://')}/ws/client';
  }

  void _connectWebSocket() {
    _reconnectTimer?.cancel();
    _channel?.sink.close();
    try {
      final wsUrl = _buildWsUrl();
      _channel = WebSocketChannel.connect(Uri.parse(wsUrl));
      setState(() => _wsConnected = true);

      _channel!.stream.listen(
        (raw) {
          try {
            final msg = jsonDecode(raw as String) as Map<String, dynamic>;
            final type = msg['type'];
            if (type == 'init' || type == 'telemetry' || type == 'state') {
              _applyState(msg['data'] as Map<String, dynamic>);
            }
          } catch (_) {}
        },
        onDone: _scheduleReconnect,
        onError: (_) => _scheduleReconnect(),
      );
    } catch (_) {
      _scheduleReconnect();
    }
  }

  void _scheduleReconnect() {
    if (!mounted) return;
    setState(() => _wsConnected = false);
    _reconnectTimer?.cancel();
    _reconnectTimer = Timer(const Duration(seconds: 3), _connectWebSocket);
  }

  void _applyState(Map<String, dynamic> d) {
    if (!mounted) return;
    final relays = (d['relays'] as Map<String, dynamic>?) ?? {};
    final th = (d['thresholds'] as Map<String, dynamic>?) ?? {};
    setState(() {
      _espOnline = d['online'] == true;
      _temp = (d['temp'] as num?)?.toDouble() ?? _temp;
      _hum = (d['hum'] as num?)?.toDouble() ?? _hum;
      _soilPct = (d['soil_pct'] as num?)?.toInt() ?? _soilPct;
      _lastSeen = (d['last_seen'] as String?) ?? '--';
      _pump = relays['pump'] == true;
      _fan = relays['fan'] == true;
      _led = relays['led'] == true;
      _mode = (d['mode'] as String?) ?? 'AUTO';

      if (th.isNotEmpty) {
        _soilDry = (th['soil_dry_pct'] as num?)?.toInt() ?? _soilDry;
        _soilWet = (th['soil_wet_pct'] as num?)?.toInt() ?? _soilWet;
        _tempHigh = (th['temp_high_c'] as num?)?.toDouble() ?? _tempHigh;
        _tempLow = (th['temp_low_c'] as num?)?.toDouble() ?? _tempLow;
        _soilDryCtrl.text = '$_soilDry';
        _soilWetCtrl.text = '$_soilWet';
        _tempHighCtrl.text = _tempHigh.toStringAsFixed(1);
        _tempLowCtrl.text = _tempLow.toStringAsFixed(1);
      }
    });
  }

  // ==================== REST API CALLS ====================
  Future<bool> _sendControlPayload(Map<String, dynamic> payload) async {
    try {
      final clean = _serverUrl.replaceAll(RegExp(r'/$'), '');
      final res = await http
          .post(
            Uri.parse('$clean/api/control'),
            headers: {'Content-Type': 'application/json'},
            body: jsonEncode(payload),
          )
          .timeout(const Duration(seconds: 5));
      if (res.statusCode == 200) {
        final data = jsonDecode(res.body) as Map<String, dynamic>;
        if (data['state'] is Map<String, dynamic>) {
          _applyState(data['state'] as Map<String, dynamic>);
        }
        return true;
      }
    } catch (_) {}
    return false;
  }

  Future<void> _saveConfig() async {
    final clean = _serverUrl.replaceAll(RegExp(r'/$'), '');
    final body = {
      'soil_dry_pct': int.tryParse(_soilDryCtrl.text) ?? 35,
      'soil_wet_pct': int.tryParse(_soilWetCtrl.text) ?? 65,
      'temp_high_c': double.tryParse(_tempHighCtrl.text) ?? 32.0,
      'temp_low_c': double.tryParse(_tempLowCtrl.text) ?? 29.0,
      'source': 'mobile_app',
    };
    try {
      final res = await http
          .post(
            Uri.parse('$clean/api/config'),
            headers: {'Content-Type': 'application/json'},
            body: jsonEncode(body),
          )
          .timeout(const Duration(seconds: 5));
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            res.statusCode == 200
                ? 'Đã lưu ngưỡng & đồng bộ xuống ESP32!'
                : 'Lỗi lưu cấu hình (${res.statusCode})',
          ),
        ),
      );
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Không kết nối được Server: $e')),
      );
    }
  }

  Future<void> _saveServerUrl() async {
    final url = _serverCtrl.text.trim();
    if (url.isEmpty) return;
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString('server_url', url);
    setState(() => _serverUrl = url);
    _connectWebSocket();
    if (!mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text('Đã đổi Server sang: $url')),
    );
  }

  // ==================== GIAO DIỆN ====================
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        backgroundColor: const Color(0xFF1E293B),
        title: const Text('🌿 Vườn Thông Minh IoT'),
        actions: [
          Padding(
            padding: const EdgeInsets.only(right: 12),
            child: Chip(
              label: Text(
                _espOnline ? 'ESP32 ON' : 'ESP32 OFF',
                style: const TextStyle(fontSize: 11, fontWeight: FontWeight.bold),
              ),
              backgroundColor:
                  _espOnline ? const Color(0xFF065F46) : const Color(0xFF7F1D1D),
              side: BorderSide.none,
            ),
          ),
        ],
      ),
      body: _tabIndex == 0 ? _buildDashboardTab() : _buildSettingsGeminiTab(),
      bottomNavigationBar: NavigationBar(
        backgroundColor: const Color(0xFF1E293B),
        selectedIndex: _tabIndex,
        onDestinationSelected: (i) => setState(() => _tabIndex = i),
        destinations: const [
          NavigationDestination(icon: Icon(Icons.dashboard), label: 'Điều khiển'),
          NavigationDestination(
            icon: Icon(Icons.record_voice_over),
            label: 'Gemini & Cài đặt',
          ),
        ],
      ),
    );
  }

  Widget _buildDashboardTab() {
    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        // Thanh trạng thái Server + Chế độ AUTO/MANUAL
        Card(
          child: Padding(
            padding: const EdgeInsets.all(12),
            child: Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      _wsConnected ? '● Server: Đã kết nối' : '○ Server: Đang nối lại...',
                      style: TextStyle(
                        color: _wsConnected ? Colors.greenAccent : Colors.amber,
                        fontWeight: FontWeight.w600,
                      ),
                    ),
                    const SizedBox(height: 2),
                    Text(
                      'Cập nhật: $_lastSeen',
                      style: const TextStyle(fontSize: 12, color: Colors.white60),
                    ),
                  ],
                ),
                SegmentedButton<String>(
                  segments: const [
                    ButtonSegment(value: 'AUTO', label: Text('AUTO')),
                    ButtonSegment(value: 'MANUAL', label: Text('MANUAL')),
                  ],
                  selected: {_mode},
                  onSelectionChanged: (s) {
                    _sendControlPayload({'mode': s.first, 'source': 'mobile_app'});
                  },
                ),
              ],
            ),
          ),
        ),
        const SizedBox(height: 12),

        // 3 Thẻ cảm biến
        Row(
          children: [
            Expanded(
              child: _sensorTile('Nhiệt độ', '${_temp.toStringAsFixed(1)}°C',
                  Icons.thermostat, Colors.amber),
            ),
            const SizedBox(width: 10),
            Expanded(
              child: _sensorTile('Độ ẩm KK', '${_hum.toStringAsFixed(1)}%',
                  Icons.water_drop, Colors.lightBlueAccent),
            ),
            const SizedBox(width: 10),
            Expanded(
              child: _sensorTile('Ẩm đất', '$_soilPct%',
                  Icons.grass, Colors.greenAccent),
            ),
          ],
        ),
        const SizedBox(height: 16),

        // 3 Khối điều khiển thiết bị
        _deviceCard(
          title: '💦 Máy bơm nước',
          subtitle: 'Relay Kênh 1 (GPIO 26)',
          isOn: _pump,
          onToggle: (v) => _sendControlPayload({'pump': v, 'source': 'mobile_app'}),
          extraAction: OutlinedButton(
            onPressed: () => _sendControlPayload(
              {'pump': true, 'duration_s': 5, 'source': 'mobile_app'},
            ),
            child: const Text('Tưới 5s'),
          ),
        ),
        const SizedBox(height: 10),
        _deviceCard(
          title: '🌀 Quạt tản nhiệt',
          subtitle: 'Relay Kênh 2 (GPIO 27)',
          isOn: _fan,
          onToggle: (v) => _sendControlPayload({'fan': v, 'source': 'mobile_app'}),
        ),
        const SizedBox(height: 10),
        _deviceCard(
          title: '💡 Đèn LED quang hợp (x2)',
          subtitle: 'Cắm chung GPIO 25',
          isOn: _led,
          onToggle: (v) => _sendControlPayload({'led': v, 'source': 'mobile_app'}),
        ),
      ],
    );
  }

  Widget _sensorTile(String title, String value, IconData icon, Color color) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.symmetric(vertical: 14, horizontal: 10),
        child: Column(
          children: [
            Icon(icon, color: color, size: 26),
            const SizedBox(height: 6),
            Text(
              value,
              style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold, color: color),
            ),
            const SizedBox(height: 2),
            Text(title, style: const TextStyle(fontSize: 12, color: Colors.white70)),
          ],
        ),
      ),
    );
  }

  Widget _deviceCard({
    required String title,
    required String subtitle,
    required bool isOn,
    required ValueChanged<bool> onToggle,
    Widget? extraAction,
  }) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(14),
        child: Row(
          children: [
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(title, style: const TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
                  Text(subtitle, style: const TextStyle(fontSize: 12, color: Colors.white60)),
                ],
              ),
            ),
            if (extraAction != null) ...[
              extraAction,
              const SizedBox(width: 8),
            ],
            Switch(value: isOn, onChanged: onToggle),
          ],
        ),
      ),
    );
  }

  Widget _buildSettingsGeminiTab() {
    final deepLinks = <Map<String, String>>[
      {'title': 'Bật máy bơm 5 giây', 'uri': 'smartgarden://control?device=pump&state=on&duration=5'},
      {'title': 'Tắt máy bơm', 'uri': 'smartgarden://control?device=pump&state=off'},
      {'title': 'Bật quạt tản nhiệt', 'uri': 'smartgarden://control?device=fan&state=on'},
      {'title': 'Tắt quạt tản nhiệt', 'uri': 'smartgarden://control?device=fan&state=off'},
      {'title': 'Bật đèn LED quang hợp', 'uri': 'smartgarden://control?device=led&state=on'},
      {'title': 'Tắt đèn LED quang hợp', 'uri': 'smartgarden://control?device=led&state=off'},
      {'title': 'Chuyển chế độ AUTO', 'uri': 'smartgarden://control?mode=AUTO'},
    ];

    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        // Danh sách Deep Link cho Gemini Routine
        Card(
          child: Padding(
            padding: const EdgeInsets.all(14),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text(
                  '🎙️ Kết nối Gemini trên điện thoại (Deep Link)',
                  style: TextStyle(fontSize: 15, fontWeight: FontWeight.bold, color: Colors.greenAccent),
                ),
                const SizedBox(height: 6),
                const Text(
                  'Chạm nút Copy để dán vào Google Assistant / Gemini Routine (hoặc bấm Test để chạy thử ngay):',
                  style: TextStyle(fontSize: 12, color: Colors.white70),
                ),
                const SizedBox(height: 10),
                ...deepLinks.map((item) => ListTile(
                      dense: true,
                      contentPadding: EdgeInsets.zero,
                      title: Text(item['title']!, style: const TextStyle(fontSize: 13)),
                      subtitle: Text(
                        item['uri']!,
                        style: const TextStyle(fontSize: 11, color: Colors.lightBlueAccent),
                      ),
                      trailing: Row(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          IconButton(
                            icon: const Icon(Icons.play_arrow, size: 20, color: Colors.greenAccent),
                            tooltip: 'Test lệnh',
                            onPressed: () => _handleDeepLink(Uri.parse(item['uri']!)),
                          ),
                          IconButton(
                            icon: const Icon(Icons.copy, size: 18),
                            tooltip: 'Copy Deep Link',
                            onPressed: () {
                              Clipboard.setData(ClipboardData(text: item['uri']!));
                              ScaffoldMessenger.of(context).showSnackBar(
                                const SnackBar(content: Text('Đã copy Deep Link!')),
                              );
                            },
                          ),
                        ],
                      ),
                    )),
              ],
            ),
          ),
        ),
        const SizedBox(height: 12),

        // Ngưỡng tự động
        Card(
          child: Padding(
            padding: const EdgeInsets.all(14),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text('⚙️ Ngưỡng tự động (AUTO)',
                    style: TextStyle(fontSize: 15, fontWeight: FontWeight.bold)),
                const SizedBox(height: 10),
                Row(
                  children: [
                    Expanded(
                      child: TextField(
                        controller: _soilDryCtrl,
                        keyboardType: TextInputType.number,
                        decoration: const InputDecoration(labelText: 'Đất khô (%)', border: OutlineInputBorder()),
                      ),
                    ),
                    const SizedBox(width: 10),
                    Expanded(
                      child: TextField(
                        controller: _soilWetCtrl,
                        keyboardType: TextInputType.number,
                        decoration: const InputDecoration(labelText: 'Đất đủ ẩm (%)', border: OutlineInputBorder()),
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 10),
                Row(
                  children: [
                    Expanded(
                      child: TextField(
                        controller: _tempHighCtrl,
                        keyboardType: const TextInputType.numberWithOptions(decimal: true),
                        decoration: const InputDecoration(labelText: 'Nhiệt cao (°C)', border: OutlineInputBorder()),
                      ),
                    ),
                    const SizedBox(width: 10),
                    Expanded(
                      child: TextField(
                        controller: _tempLowCtrl,
                        keyboardType: const TextInputType.numberWithOptions(decimal: true),
                        decoration: const InputDecoration(labelText: 'Nhiệt mát (°C)', border: OutlineInputBorder()),
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 12),
                SizedBox(
                  width: double.infinity,
                  child: FilledButton(
                    onPressed: _saveConfig,
                    child: const Text('Lưu & Đồng bộ xuống ESP32'),
                  ),
                ),
              ],
            ),
          ),
        ),
        const SizedBox(height: 12),

        // Cấu hình địa chỉ Server
        Card(
          child: Padding(
            padding: const EdgeInsets.all(14),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text('🌐 Địa chỉ Server', style: TextStyle(fontSize: 15, fontWeight: FontWeight.bold)),
                const SizedBox(height: 8),
                TextField(
                  controller: _serverCtrl,
                  decoration: const InputDecoration(
                    hintText: 'https://iot.mlem.food',
                    border: OutlineInputBorder(),
                  ),
                ),
                const SizedBox(height: 8),
                SizedBox(
                  width: double.infinity,
                  child: OutlinedButton(
                    onPressed: _saveServerUrl,
                    child: const Text('Cập nhật & Kết nối lại'),
                  ),
                ),
              ],
            ),
          ),
        ),
      ],
    );
  }
}
