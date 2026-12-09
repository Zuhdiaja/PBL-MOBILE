import 'package:appium_flutter_server/appium_flutter_server.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/widgets.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:pbl_semester5/app/auth_dependencies.dart';
import 'package:pbl_semester5/app/theme_dependencies.dart';
import 'package:pbl_semester5/features/auth/data/datasources/demo_auth_data_source.dart';
import 'package:pbl_semester5/main.dart';
import 'package:shared_preferences/shared_preferences.dart';

/// Build target for Appium (`appium-flutter-integration-driver`).
///
/// Default runs in offline demo mode so E2E tests do not require a live server:
///   flutter build apk --debug --target=integration_test/appium_test.dart
///
/// To run against the live LinkGuard backend instead:
///   flutter build apk --debug --target=integration_test/appium_test.dart \
///     --dart-define=APPIUM_DEMO_MODE=false \
///     --dart-define=API_BASE_URL=http://localhost:7000
const bool _useDemoMode = bool.fromEnvironment(
  'APPIUM_DEMO_MODE',
  defaultValue: true,
);

void main() {
  initializeTest(
    callback: (WidgetTester tester) async {
      final theme = ThemeDependencies();
      await theme.controller.load();
      final preferences = await SharedPreferences.getInstance();
      final auth = _useDemoMode
          ? AuthDependencies(authSource: DemoAuthDataSource())
          : null;
      if (kDebugMode) {
        debugPrint(
          'Appium test target starting (demoMode=$_useDemoMode)',
        );
      }
      await tester.pumpWidget(
        MyApp(
          theme: theme.controller,
          auth: auth,
          preferences: preferences,
        ),
      );
    },
  );
}
