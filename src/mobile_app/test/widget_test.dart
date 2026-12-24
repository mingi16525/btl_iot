import 'package:flutter_test/flutter_test.dart';
import 'package:smart_garden_app/main.dart';

void main() {
  testWidgets('SmartGardenApp renders dashboard', (WidgetTester tester) async {
    await tester.pumpWidget(const SmartGardenApp());
    expect(find.text('🌿 Vườn Thông Minh IoT'), findsOneWidget);
  });

  group('isSmartGardenControlUri', () {
    test('accepts legacy smartgarden://control custom scheme', () {
      final uri = Uri.parse('smartgarden://control?device=pump&state=on&duration=5');
      expect(isSmartGardenControlUri(uri), isTrue);
    });

    test('accepts verified HTTPS Android App Link on iot.mlem.food', () {
      final uri = Uri.parse('https://iot.mlem.food/control?device=pump&state=on&duration=5');
      expect(isSmartGardenControlUri(uri), isTrue);
    });

    test('accepts custom configured server URL host on /control', () {
      final uri = Uri.parse('http://192.168.1.146:8910/control?mode=AUTO');
      expect(
        isSmartGardenControlUri(uri, serverUrl: 'http://192.168.1.146:8910'),
        isTrue,
      );
    });

    test('rejects unknown hosts and non-control paths', () {
      expect(
        isSmartGardenControlUri(Uri.parse('https://evil.example.com/control?device=pump&state=on')),
        isFalse,
      );
      expect(
        isSmartGardenControlUri(Uri.parse('https://iot.mlem.food/api/status')),
        isFalse,
      );
      expect(
        isSmartGardenControlUri(Uri.parse('smartgarden://other?device=pump')),
        isFalse,
      );
    });
  });

  group('parseFeatureCommand', () {
    test('parses canonical shortcut / App Actions feature keys', () {
      final pumpOn = parseFeatureCommand('pump_on');
      expect(pumpOn?['payload']['pump'], isTrue);
      expect(pumpOn?['payload']['duration_s'], equals(5));
      expect(pumpOn?['payload']['source'], equals('gemini_app_action'));

      final pumpOff = parseFeatureCommand('pump_off');
      expect(pumpOff?['payload']['pump'], isFalse);

      expect(parseFeatureCommand('fan_on')?['payload']['fan'], isTrue);
      expect(parseFeatureCommand('fan_off')?['payload']['fan'], isFalse);
      expect(parseFeatureCommand('led_on')?['payload']['led'], isTrue);
      expect(parseFeatureCommand('led_off')?['payload']['led'], isFalse);
      expect(parseFeatureCommand('mode_auto')?['payload']['mode'], equals('AUTO'));
      expect(parseFeatureCommand('mode_manual')?['payload']['mode'], equals('MANUAL'));
    });

    test('parses Vietnamese natural phrases and custom watering duration', () {
      final water12 = parseFeatureCommand('Tưới cây 12 giây');
      expect(water12?['payload']['pump'], isTrue);
      expect(water12?['payload']['duration_s'], equals(12));

      expect(parseFeatureCommand('Tắt máy bơm')?['payload']['pump'], isFalse);
      expect(parseFeatureCommand('Bật quạt vườn')?['payload']['fan'], isTrue);
      expect(parseFeatureCommand('Tắt đèn quang hợp')?['payload']['led'], isFalse);
      expect(parseFeatureCommand('Chế độ tự động')?['payload']['mode'], equals('AUTO'));
      expect(parseFeatureCommand('không rõ lệnh'), isNull);
    });
  });
}
