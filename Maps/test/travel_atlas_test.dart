import 'dart:convert';
import 'dart:io';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_map/flutter_map.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:latlong2/latlong.dart';
import 'package:odyssey_map/odyssey_map.dart';
import 'package:odyssey_map/src/services/offline_assets.dart';
import 'package:odyssey_map/src/services/travel_atlas.dart';
import 'support/tiny_assets.dart';
import 'support/workspace_assets.dart';
import 'support/widget_pumps.dart';

class AtlasFixture extends TinyAssets {
  @override
  Future<ByteData> load(String key) async {
    if (key.endsWith('tourist_spots.json')) {
      return ByteData.sublistView(
        Uint8List.fromList(
          utf8.encode(
            jsonEncode([
              {
                'id': '1',
                'name': 'Test museum',
                'lat': 9,
                'lng': 116.5,
                'kind': 'MUS',
                'country': 'PH',
                'category': 'Culture',
              },
            ]),
          ),
        ),
      );
    }
    return super.load(key);
  }
}

void main() {
  test(
    'real atlas covers all countries, obeys viewport/category and stays under budget',
    () async {
      final previous = HttpOverrides.current;
      HttpOverrides.global = NoNetwork();
      addTearDown(() => HttpOverrides.global = previous);
      final bundle = WorkspaceAssets();
      final assets = await OfflineAssets.open(bundle: bundle);
      final atlas = TravelAtlas(assets);
      expect(bundle.reads.any((p) => p.contains('tourist_spots')), isFalse);
      await atlas.toggle();
      final all = atlas
          .visible(LatLngBounds(const LatLng(-11, 92), const LatLng(29, 141)))
          .toList();
      expect(all.length, 4363);
      expect(all.map((p) => p.place.country).toSet().length, 11);
      expect(all.map((p) => p.category).toSet().length, 6);
      final small = LatLngBounds(
        const LatLng(14.4, 120.8),
        const LatLng(14.9, 121.2),
      );
      atlas.filter('Health');
      final local = atlas.visible(small).toList();
      expect(local, isNotEmpty);
      expect(
        local.every(
          (p) => p.category == 'Health' && small.contains(p.place.point),
        ),
        isTrue,
      );
      final bytes = File(
        '${bundle.root}/assets/atlas/tourist_spots.json',
      ).lengthSync();
      expect(assets.manifest.dataBytes + bytes, lessThan(500000000));
      await atlas.toggle();
      expect(atlas.visible(small), isEmpty);
      atlas.dispose();
    },
  );

  testWidgets(
    'explore places loads on request and opens sourced details with pin saving',
    (tester) async {
      final bundle = AtlasFixture();
      final pins = MemoryPins();
      await tester.pumpWidget(
        MaterialApp(
          home: Scaffold(
            body: OdysseyMapScreen(assetBundle: bundle, pinRepository: pins),
          ),
        ),
      );
      await untilVisible(tester, find.byType(FlutterMap));
      expect(bundle.reads.any((p) => p.contains('tourist_spots')), isFalse);
      await tester.tap(find.text('Explore places'));
      await untilVisible(tester, find.byTooltip('Test museum'));
      await tester.tap(find.byTooltip('Test museum'));
      await advanceMap(tester);
      await untilVisible(tester, find.text('Save place'));
      await tester.tap(find.text('Details'));
      await advanceMap(tester);
      expect(find.text('https://www.geonames.org/1/'), findsOneWidget);
      await tester.ensureVisible(find.text('Save place'));
      await tester.tap(find.text('Save place').hitTestable());
      await advanceMap(tester);
      await untilVisible(tester, find.text('Save pin').hitTestable());
      await tester.tap(find.text('Save pin').hitTestable());
      await advanceMap(tester);
      expect(pins.pins.single.name, 'Test museum');
      await tester.pumpWidget(const SizedBox());
    },
  );
}
