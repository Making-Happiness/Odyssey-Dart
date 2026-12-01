# Current hybrid update (supersedes historical notes below)

Only Maps/ is edited. See README.md and HYBRID_MAP_UPDATE.md for current online
configuration, routing proxy deployment, Gallery repositories and public story
widgets. The original Map navbar integration remains. No root app files were
changed. Existing host previews automatically use online-first basemaps through
the existing adapter. Native host GPS permissions, when absent, remain owner work:

Android (inside manifest):
```xml
<uses-permission android:name="android.permission.ACCESS_FINE_LOCATION" />
<uses-permission android:name="android.permission.ACCESS_COARSE_LOCATION" />
```
iOS (inside Info.plist dict):
```xml
<key>NSLocationWhenInUseUsageDescription</key>
<string>Show your location and record a journey when you choose.</string>
```

Host widgets, once the owner chooses placement:
```dart
GetDirectionsButton(storyPoint, label: storyName)
DistanceChip(storyPoint)
MapGalleryPage(repository: yourGalleryRepository)
OdysseyMapScreen(galleryRepository: yourGalleryRepository)
```

The package reads an existing Supabase session for proxy authentication without
initializing a backend or importing main-app files. RoutingProvider injection
supports other token/session sources. Current behavior is local pilot first,
then road API/cache, then a labelled dashed estimate. A MapTiler key alone does
not enable road API directions. Save to trip saves a pin only, as requested.

---
Historical implementation record follows; earlier offline-only statements are
superseded by the current hybrid update above.

# Applied local-map integration

No manual integration is needed.

The first keyless detail milestone is applied through the existing package:
shared basemap styling plus an on-demand, filtered travel atlas on the Map page.
See `MILESTONE_1.md` for data sizes, provenance and routing feasibility limits.

`MILESTONE_2.md` documents the implemented local walking pilot, new place/search
UI and the stricter local-data policy. The parent Map page uses
`onDirectionsChanged` to hide cards while routing is open. The shared story/trip
place picker calls the package's `searchOdysseyPlace` function. These are the only
new outside-package changes for this milestone.

`MILESTONE_3.md` adds a Drive/Walk selector and a separate local car graph in
the same Map page. One-way/access rules and forbidden turns are applied within
the Intramuros pilot only. All 11-country driving graphs are not installed.
The separately requested password visibility fix is in `lib/auth/auth_widgets.dart`;
Supabase configuration is preserved. No manual integration is required.

Root `pubspec.yaml` has the path dependency:

```yaml
odyssey_map:
  path: Maps
```

`lib/app/map/map_screen.dart` embeds the package in the existing Map navbar page:

```dart
OdysseyMapScreen(
  mapController: _map,
  active: widget.active,
  onMapReady: _onMapReady,
  theme: Theme.of(context),
  showZoomControls: false,
  controlsTop: top + 76,
  attributionBottom: cardBottom + 104,
  layers: existingStoryAndPlanLayers,
)
```

The root screen keeps story/plan filters, cards, focus requests and existing
navigation. Package layers add the local basemap, offline search and local pins.
`AppShell` creates Map only on first activation and supplies its active state.
Camera position survives tab changes; hidden tabs stop tile work. Camera edges
remain within latitude -11…29 / longitude 92…141; effective minimum zoom adapts
to screen size. Rotation is disabled.

`lib/widgets/map_bits.dart` now uses the exported `odysseyLocalTiles()` adapter
inside existing FlutterMap previews and the place picker. Those views no longer
fetch CARTO tiles. All package imports go through `lib/odyssey_map.dart`; the
package imports no main-app code. Existing theme and other modules are preserved.

### Map coverage throughout the app

All current map entry points use the same downloaded pack, without an online
basemap fallback:

| Entry point | Local map integration |
| --- | --- |
| Map navbar page, story/plan markers and focused items | `OdysseyMapScreen` |
| Plan details and numbered route previews | `_RouteMap` → `PosterTiles` → `odysseyLocalTiles()` |
| Creating a story or changing its place | `pickPlace()` → `PosterTiles` → `odysseyLocalTiles()` |
| Adding or editing a trip stop | The same `pickPlace()` flow |
| Story “See on map” | Opens the local Map navbar page |

The shared place picker and route previews also use `SeaCameraConstraint`, zoom
3–16 and bundled attribution. The picker rejects taps outside SEA coverage.
The picker retains its existing manual pin/name flow and now offers local catalog
search with country/type filters. Saved pins are available on the Map navbar page.
Future embedded maps should use the
shared `PosterTiles` adapter and camera limits in `lib/widgets/map_bits.dart`.

## API / local data

`OdysseyMapScreen` is the public screen widget. Optional `ThemeData`, controller,
host layers, active state, `AssetBundle`, and `PinRepository` inputs support host
integration and tests. `MapPin`, `OfflinePlace` and `PinRepository` are exported.
There is no map API-key requirement or automatic online fallback.

The source KML is unchanged. Its 11-country geometry is simplified for extraction;
it is not parsed during app startup. The local pack provides 22,366 tiles and
689,284 GeoNames search records. `manifest.json` records source, size, countries,
native zoom and search format. The core pack is 366,834,097 bytes; the travel atlas,
walking/car graphs and their license bring geographic assets/fonts to 368,552,940 bytes.
Tiles are read from small bundled chunks, with no whole-pack read on startup.

The lightweight style draws major roads, water, borders and place labels.
Native detail ends at zoom 11; overzoom to 16 does not introduce more detail.
Search data includes settlements and selected landmarks, not complete businesses
or addresses. Search labels use Unicode-normalized aliases; country and original
display names are retained. The bundled Noto font families cover Latin/Vietnamese,
Thai, Lao, Khmer and Myanmar. Sources/licenses are in `assets/offline/CREDITS.txt`.

## Pin storage and failures

Pins store ID, name, coordinates, optional source-place ID and country separately
from any images. They are serialized under `odyssey.map.localPins.v1` using
SharedPreferences, scoped to this device/browser origin. Writes are serialized,
validated and applied to memory only after persistence succeeds. Failed writes
preserve old pins; unreadable storage disables saving and exposes an error.
Browser clearing of site data removes pins. There is no cloud sync in this change.

Map-pack failures display Retry. Unknown search results display an empty state
with manual-pinning guidance. Tile/source reads are local; missing or damaged
assets do not silently fall back to network requests. Theme selection remains
controlled by the host app.

## Run and platform scope

```powershell
.\Maps\tool\run_odyssey.ps1
.\Maps\tool\run_odyssey.ps1 -Example
```

Web runs use local renderer resources and fixed port 52374. The local server must
remain running. The standalone example needs no sign-in; Odyssey's existing
account/feed services retain their own connectivity requirements. No location
permission is requested because GPS is not implemented. Walking directions cover
the Intramuros pilot only, as do car directions. The current repository has no iOS target. A hosted web/PWA
installation strategy for the large asset pack is separate from local use here.

## Verification

Tests cover real-country search with HTTP disabled, native tile decoding,
viewport rendering and label presence, cache bounds, hidden-tab behavior,
manual/search-result pinning, persistence, write failures and pack recovery.
The real-data render test writes an ignored preview to `.data/offline_preview.png`.

Validated on this device on 2026-12-01 with Flutter 3.44 / Dart 3.12:

- `flutter analyze --no-pub`: no issues.
- Root tests: 58 passed; native map package tests: 28 passed;
  Chrome tests: 4 passed; Python rule/local-input tests: 8 passed.
  See `MILESTONE_3.md` for current feature checks.
- The repaired main app release web build passed with
  `--no-web-resources-cdn`.
- The main app output contains all 3,234 pack files, five packaged map font families and
  local renderer configuration. Shipped pack file sizes match the source assets.
- Runtime geographic assets plus fonts measure exactly 368,552,940 bytes.

Chrome checks decode actual tiles from all 11 countries and verify rendered land
pixels at the regional overview and each country viewport. A damaged gzip tile
exposes Retry; a native renderer test confirms invalid MVT reaches the error UI.
See README for the local asset server and this SDK's test-renderer workaround.

### Browser blank-map repair

The pack stores gzip streams inside `.bin` chunks. The renderer's web pipeline
expects providers to supply plain MVT, while its native worker inflates gzip.
Previously the provider returned gzip to both, leaving Chrome unable to decode
the map. The provider now inflates requested gzip tiles on web with CRC checks
and a 32 MiB output cap. Native decoding remains off-thread. Chunks, pack size,
viewport loading and the eight-chunk cache are unchanged.

Read/inflate failures set the provider's error state. The local renderer adds an
`onDecodeError()` provider hook for MVT preparation failures; the map exposes
these failures with Retry. The badge now reads `Local pack · 11 countries`,
describing installed coverage rather than claiming successful rendering.
