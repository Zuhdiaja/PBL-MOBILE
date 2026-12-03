import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:pbl_semester5/features/history/domain/entities/history_entry.dart';
import 'package:pbl_semester5/features/scan_results/domain/entities/scan_result.dart';
import 'package:pbl_semester5/features/scan_results/domain/entities/score_certainty.dart';
import 'package:pbl_semester5/features/scan_results/presentation/pages/scan_detail_screen.dart';
import 'package:pbl_semester5/theme/app_theme.dart';

ScanResult result({double? score, String? scoreKind = 'margin'}) => ScanResult(
  id: '1',
  url: 'https://contoh.com/masuk',
  category: 'Phishing',
  riskLevel: 'Tinggi',
  confidence: 0,
  isSafe: false,
  scanTime: '2 Desember 2026, 10.00 WIB',
  modelName: 'SVM + TF-IDF',
  method: 'LinearSVC',
  score: score,
  scoreKind: scoreKind,
);

void main() {
  group('ScoreCertainty.fromMargin', () {
    test('a margin of 1 or more is high', () {
      expect(ScoreCertainty.fromMargin(1), ScoreCertainty.high);
      expect(ScoreCertainty.fromMargin(3.2), ScoreCertainty.high);
    });

    test('a margin from 0 up to just below 1 is medium', () {
      expect(ScoreCertainty.fromMargin(0), ScoreCertainty.medium);
      expect(ScoreCertainty.fromMargin(0.9999), ScoreCertainty.medium);
    });

    test('a negative margin is low', () {
      expect(ScoreCertainty.fromMargin(-0.0001), ScoreCertainty.low);
      expect(ScoreCertainty.fromMargin(-2), ScoreCertainty.low);
    });
  });

  test('entities expose certainty only for margin scores', () {
    expect(result(score: 1.4).certainty, ScoreCertainty.high);
    expect(result(score: 1.4, scoreKind: 'probability').certainty, isNull);
    expect(result().certainty, isNull);

    const entry = HistoryEntry(
      id: '1',
      url: 'https://contoh.com',
      category: 'Benign',
      confidence: 0,
      isSafe: true,
      scanTime: '10.00',
      dayLabel: '2 Desember 2026',
      score: 0.4,
      scoreKind: 'margin',
    );
    expect(entry.certainty, ScoreCertainty.medium);
  });

  Future<void> pumpDetail(WidgetTester tester, ScanResult scan) =>
      tester.pumpWidget(
        MaterialApp(
          theme: linkGuardTheme(Brightness.light),
          home: Scaffold(
            body: ScanDetailScreen(result: scan, onReport: (_) {}),
          ),
        ),
      );

  testWidgets('detail shows a certainty label instead of the raw margin', (
    tester,
  ) async {
    await pumpDetail(tester, result(score: 1.2431));
    await tester.pumpAndSettle();

    expect(find.text('Kepastian hasil'), findsOneWidget);
    expect(find.text('Tinggi'), findsWidgets);
    expect(find.text('Skor margin'), findsNothing);
    expect(find.text('1.2431'), findsNothing);

    await tester.ensureVisible(find.text('Detail teknis'));
    await tester.tap(find.text('Detail teknis'));
    await tester.pumpAndSettle();
    expect(find.text('Skor margin SVM'), findsOneWidget);
    expect(find.text('1.2431'), findsOneWidget);
  });

  testWidgets('the meter fits a 320 px screen with doubled text', (
    tester,
  ) async {
    tester.view.physicalSize = const Size(320, 640);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    await tester.pumpWidget(
      MaterialApp(
        theme: linkGuardTheme(Brightness.light),
        builder: (context, child) => MediaQuery(
          data: MediaQuery.of(context)
              .copyWith(textScaler: const TextScaler.linear(2)),
          child: child!,
        ),
        home: Scaffold(
          body: ScanDetailScreen(result: result(score: 0.5), onReport: (_) {}),
        ),
      ),
    );
    await tester.pumpAndSettle();
    expect(find.text('Sedang'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  testWidgets('a negative margin explains that the result may be wrong', (
    tester,
  ) async {
    await pumpDetail(tester, result(score: -0.3));
    await tester.pumpAndSettle();

    expect(find.text('Rendah'), findsOneWidget);
    expect(
      find.textContaining('hasil ini bisa keliru', findRichText: true),
      findsOneWidget,
    );
  });
}
