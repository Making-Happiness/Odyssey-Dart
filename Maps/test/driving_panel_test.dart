import 'dart:io';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:odyssey_map/odyssey_map.dart';
import 'package:odyssey_map/src/models/walking_route.dart';
import 'package:odyssey_map/src/widgets/route_summary.dart';
import 'support/workspace_assets.dart';
import 'support/tiny_assets.dart';
import 'support/widget_pumps.dart';

void main() {
  testWidgets('Drive sample calculates locally and switching modes clears it', (
    tester,
  ) async {
    HttpOverrides.global = NoNetwork();
    addTearDown(() => HttpOverrides.global = null);
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: OdysseyMapScreen(
            assetBundle: WorkspaceAssets(),
            pinRepository: MemoryPins(),
          ),
        ),
      ),
    );
    await untilVisible(tester, find.text('Directions'));
    await tester.tap(find.text('Directions'));
    await advanceMap(tester);
    await tester.ensureVisible(find.text('Drive'));
    await tester.tap(find.text('Drive'));
    await advanceMap(tester);
    expect(find.text('Drive · Intramuros pilot'), findsOneWidget);
    expect(
      find.textContaining('Full-country driving packs are not installed'),
      findsOneWidget,
    );
    await tester.ensureVisible(find.text('Try sample drive'));
    await tester.tap(find.text('Try sample drive'));
    await untilVisible(tester, find.byType(RouteSummary));
    expect(
      tester.widget<RouteSummary>(find.byType(RouteSummary)).route.mode,
      TravelMode.drive,
    );
    await tester.ensureVisible(find.text('Walk'));
    await tester.tap(find.text('Walk'));
    await tester.pump();
    expect(find.byType(RouteSummary), findsNothing);
    expect(find.text('Walk · Intramuros pilot'), findsOneWidget);
    await tester.pumpWidget(const SizedBox());
  });
}
