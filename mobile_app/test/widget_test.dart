import 'package:flutter_test/flutter_test.dart';
import 'package:smart_garden_app/main.dart';

void main() {
  testWidgets('SmartGardenApp renders dashboard', (WidgetTester tester) async {
    await tester.pumpWidget(const SmartGardenApp());
    expect(find.text('🌿 Vườn Thông Minh IoT'), findsOneWidget);
  });
}
