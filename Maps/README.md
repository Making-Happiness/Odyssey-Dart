# Odyssey local map

Offline Southeast Asia vector basemap, place search and device-local pins.
Requires Flutter 3.44 / Dart 3.12 or newer. Integrated into the existing Map
navbar page, route previews and place picker. No MapTiler key is required.

Use **Explore places** on the Map page to enable the local travel catalog, select
a category, zoom into clusters and open source details or save a pin. The atlas
adds 755 KB; combined geographic assets are about 369 MB. See
[MILESTONE_1.md](MILESTONE_1.md) for coverage, styling changes and the isolated
keyless routing experiment. The current local walking pilot and redesigned UI
are described in [MILESTONE_2.md](MILESTONE_2.md). Use **Directions → Try sample
walk** on the Map page. Routing coverage is Intramuros only; full navigation is
not implemented. The **Drive** selector now uses a separate local car-road graph,
with one-way streets and forbidden turns, within the same Intramuros pilot area.
Use **Directions → Drive → Try sample drive**. See [MILESTONE_3.md](MILESTONE_3.md).
Full-country driving packs are not installed; the country basemap is not a
driving graph. [LOCAL_DATA_POLICY.md](LOCAL_DATA_POLICY.md) prohibits external
map/routing API calls, including automatic builder fallbacks.

Browser tile loading inflates embedded gzip streams before the web renderer
receives them. Native platforms keep off-thread inflation. A corrupt tile raises
the map's error/Retry state; the pack badge describes installed coverage only.

## Run Odyssey

From the Odyssey project directory in PowerShell:

```powershell
.\Maps\tool\run_odyssey.ps1
```

The launcher uses release mode, local Flutter renderer resources, the project's
package cache and localhost port 52374. Add `-Debug` for hot reload or
`-Device edge` / `-Device windows`. It runs dependency setup only when the
package configuration is missing; first-time dependency setup needs internet.

Standalone map, with no account or Supabase dependency:

```powershell
.\Maps\tool\run_odyssey.ps1 -Example
```

Stop a previous run before reusing the same port. Keep the same browser and port
to retain the same browser storage for pins. The local server must remain running
for the browser app; no external map service is used. Hosted web deployments must
serve/install the full asset pack separately; this change does not add a PWA
offline installer. Account/feed features elsewhere in Odyssey still use Supabase.

## Included pack

- 366,834,097 bytes (about 367 MB / 350 MiB), including map data, search and fonts.
- 22,366 vector tiles, native zoom 0–11; displayed up to zoom 16 by overzooming.
- 689,284 searchable records in 3,134 name-prefix shards.
- All 11 countries: Brunei, Cambodia, Indonesia, Laos, Malaysia, Myanmar,
  Philippines, Singapore, Thailand, Timor-Leste and Vietnam.
- Country geometry derived from the supplied KML; the original KML is preserved.
- Protomaps/OpenStreetMap snapshot `20261129`, schema 4.15.2; GeoNames country
  extracts collected for this pack. The data is a snapshot, not a live service.
- Coastlines, water, borders, available roads/paths, railway/ferry links, green
  spaces and settlement labels. Individual building detail, hillshading,
  satellite imagery and 3D terrain are not displayed.

Search coverage is independent of map detail: settlements and selected natural/
cultural features are searchable even when their names are not drawn. It is not
a complete business or street-address directory. Search supports normalized names
and aliases; at least two characters are required. Tap a result to name/save a
pin, or tap anywhere in the permitted map region to pin coordinates manually.
The bookmark button opens saved pins, with rename and remove actions.

Pins are stored on the device using SharedPreferences. Browser site-data clearing
removes them. They are not uploaded or synchronized with a cloud account.

## Loading and memory

Opening Map reads its small manifest and tile index, not the entire archive.
Only visible tiles are requested. Tile bytes are in roughly 2 MB asset chunks;
the provider retains at most eight chunks. Decoded vector data is capped at
32 MiB per source; raster memory is sized for the viewport with 25% headroom and
capped between 32–192 MiB. Two search shards are cached, and concurrent search
requests are serialized with stale work skipped. Aliases are normalized at build
time; only the best 20 matches are materialized. Hidden Map tabs release chunk
and search caches and stop tile work while retaining camera position.

The 500 MB target applies to shipped map assets and fonts. `.tools`, `.data`,
Flutter build outputs and source downloads are build-only caches and can make
the development folder larger. They are not shipped as map assets.

## Rebuild / verify

The build tools are under `tool/`; build-only Python packages and the official
PMTiles CLI are installed under the ignored `.tools/` directory. Source downloads
are cached under `.data/`. With those tools installed:

```powershell
python Maps/tool/build_offline_pack.py --zoom 11
$env:PUB_CACHE = "$PWD\.pub-cache"
flutter analyze --no-pub
Push-Location Maps
flutter test --no-pub
Pop-Location
flutter build web --no-pub --no-wasm-dry-run --no-web-resources-cdn
```

The builder enforces a 500,000,000-byte runtime-data budget including fonts.
See `assets/offline/CREDITS.txt` and `vendor/ODYSSEY_CHANGES.md` for sources,
licenses and the limited renderer modifications. Local walking and car routing
are limited to the Intramuros pilot; GPS location and full navigation are not implemented.
Builders require existing local source snapshots and never download replacements;
see `LOCAL_DATA_POLICY.md`.

## Chrome regression tests

From the project root, keep the local public-asset server running in one terminal:

```powershell
python Maps/tool/serve_test_assets.py
```

Run the browser tests in another terminal:

```powershell
$env:PUB_CACHE = "$PWD\.pub-cache"
Push-Location Maps
flutter test --no-pub --platform chrome --reporter expanded test/browser_tile_test.dart test/browser_error_test.dart test/browser_directions_test.dart
Pop-Location
```

These tests decode real tiles for all 11 countries, check actual land pixels at
the SEA overview and each country viewport, exercise damaged-gzip Retry, and
calculate the real local walking/car samples with coverage-error handling.
They fetch only bundled public assets from localhost, not a map API.

On this device Flutter's test server returns 404 for its CanvasKit files, stalling
at suite loading. After the headless test browser opens, run this helper from the
project root in a third terminal if that issue occurs:

```powershell
.\Maps\tool\enable_test_renderer.ps1
```

The helper supplies renderer files from the existing `build/web/canvaskit` output
to that test browser for up to three minutes. Build web first if those files are
absent. It changes no SDK/system files. Normal app runs already serve renderer
files locally through `run_odyssey.ps1` and do not need the helper.
