# Odyssey hybrid Southeast Asia maps

All current code changes are inside Maps/. The 11-country KML, local vector pack,
offline search, saved pins and coordinate picking remain. Previous MILESTONE_*.md
files describe historical offline-only versions; HYBRID_MAP_UPDATE.md is current.

MapTiler Default (streets-v2) and Satellite (satellite-v2) are primary. Tile/key
errors switch to the downloaded local basemap. Camera position survives style
changes. Local tiles are requested only for visible areas; the pack is about
369 MB. The local pack has no satellite images. Search merges country-restricted
MapTiler geocoding with the local name index and deduplicates nearby names.
Landmark discovery bubbles and their Explore control are no longer rendered.

## Run

```powershell
.\Maps\tool\run_odyssey.ps1
.\Maps\tool\run_odyssey.ps1 -Example
.\Maps\tool\run_odyssey.ps1 -RoutingProxyUrl "https://YOUR-PROJECT.supabase.co/functions/v1/route"
```

The launcher refreshes package configuration if the new location dependency is
missing. Normal hosted web GPS requires HTTPS; localhost is suitable for testing.
Keep the local web server running. Account/login configuration is not changed.

## Configuration

Maps/lib/config/map_config.dart is the single client config source.

- MAPTILER_KEY: defaults to the supplied MapTiler key; can be overridden.
- ROUTING_PROXY_URL: preferred full Edge Function URL; no default.
- ROUTING_BASE_URL: direct-mode base URL, currently https://api.heigit.org; no default.
- ROUTING_API_KEY: separate OpenRouteService key in direct mode; no default.
- MAP_NETWORK_ENABLED=false: deterministic offline verification only; default true.

For proxy mode, do not compile ROUTING_API_KEY into the client. The default
provider reads the host's existing Supabase SDK session for its Bearer token.
Standalone hosts can inject ApiRoutingProvider(token: ...). No Supabase project
is initialized by this package. See supabase_functions/route/README.md.

MapTiler credentials do not authorize OpenRouteService directions. Without proxy
configuration or a routing key, the app still draws local pilot road routes and
clearly labelled straight-line estimates elsewhere, with no invented ETA.

## Public integration

Import package:odyssey_map/odyssey_map.dart. Existing OdysseyMapScreen embedding
continues to work. New APIs: GetDirectionsButton(destination, label: ...),
DistanceChip(destination), MapGalleryPage(repository: ..., privacy: ...),
GalleryPhotoRepository / MockGalleryPhotoRepository, GalleryPhoto,
LocationPrivacy, JourneyTrailController, RoutingProvider, ApiRoutingProvider,
HybridRoutingProvider, StraightLineProvider and RouteResult.

Gallery data/Supabase wiring is supplied by the host through galleryRepository.
The default mock gallery is empty. The map never loads full images as markers.
Approximate locations are rounded to a roughly 1 km grid before clustering and
rendering; exact coordinates are not used for cluster positions in that mode.
Photo-hosting owners must also remove GPS EXIF from public image files.

Journey recording is opt-in, foreground only and local to this browser/device.
Start trail replaces the previous single trail. Stop persists it. Photo links
store IDs and nearest track-point indices, not images. No track is uploaded.

## Directions

Inside the Intramuros pilot: local graph first. Otherwise: cached/API road route,
then dashed straight-line estimate. Car and Walk have separate profiles;
Motorcycle approx. uses car routing and may not reflect motorcycle restrictions.
A straight line is never represented as a road route, and has no travel-time ETA.
Save to trip creates a saved destination pin, not an app trip record.

Cache: LRU plus device persistence, 7-day TTL, rounded endpoints and mode.
Protection: 300 ms UI debounce, identical request deduplication, 30 requests/min,
and a one-minute client cooldown after 403/429. Proxy has authenticated per-user
quota enforcement using the included SQL. Cached fallbacks are not persisted.

## Verify from Maps/

```powershell
flutter analyze --no-pub
flutter test --no-pub --dart-define=MAP_NETWORK_ENABLED=false
```

Chrome verification needs the public local asset server. From the project root:

```powershell
python Maps/tool/serve_test_assets.py
```

Then, from Maps/:

```powershell
flutter test --no-pub --platform chrome --dart-define=MAP_NETWORK_ENABLED=false test/browser_tile_test.dart test/browser_error_test.dart test/browser_directions_test.dart test/hybrid_routing_test.dart test/gallery_story_test.dart
```

This device's Flutter test server may return 404 for CanvasKit; the existing
Maps/tool/enable_test_renderer.ps1 helper supplies only local renderer files.
The example can be built from Maps/example with flutter build web --no-pub
--no-wasm-dry-run --no-web-resources-cdn. No root app files need editing here.
