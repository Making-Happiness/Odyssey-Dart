# Keyless map improvements — milestone 1

Implemented on 2026-11-30. All changes remain under Maps; no API keys or runtime
external map services are introduced. Existing saved pins and KML are preserved.

## Delivered

- Shared tile styling adds parks/forests, beaches, local roads/paths, railways,
  ferry connections, available road labels and larger country/region names.
  Layers appear at suitable zooms. Geometry remains the existing z0–11 snapshot;
  overzooming cannot invent extra streets or individual buildings.
- The existing cached GeoNames country ZIPs produce 4,363 travel-place records in
  six groups: Nature, Culture, Transport, Health, Camping and Markets.
- Explore places on the Map page loads this atlas only on request. One-degree
  spatial cells restrict queries to the viewport; 64-pixel grouping clusters
  markers, capped at 160 cells. Zoom/filter to inspect dense areas. Coincident
  places at maximum zoom open a selection list.
- Detail sheets show the source, country, coordinates, coordinate copying and
  entry into the existing saved-pin flow. No opening hours, photos, seasons or
  descriptions are invented. This is a partial GeoNames catalog, not a complete
  business directory; country coverage is uneven (Brunei has one selected record).
- New atlas size: 755,134 bytes. Existing map/search/fonts: 366,834,097 bytes.
  Combined runtime geographic data: 367,589,231 bytes, below 500 MB.

Rebuild the atlas, without network access, from the existing cached inputs:

```powershell
python Maps/tool/build_travel_atlas.py
```

GeoNames is CC BY 4.0; existing attribution is retained. The source ZIP snapshots
under `.data` remain build-only. Basemap detail is shared by the main Map page,
trip previews and manual place picker. Explore controls belong to the Map page.

## Routing feasibility

The isolated MIT-licensed `valhalla-server@0.2.1` WASM runtime (Valhalla 3.8.3)
instantiated on this Windows device with networking disabled and exposed
`_vb_init` and `_vb_route`. WASM size: 9,861,835 bytes. Initial startup measured
139 ms in the first probe; this is not a route calculation benchmark.

Reproduce from the project root:

```powershell
npm install --prefix ./Maps/.tools/routing --cache ./Maps/.tools/npm-cache --ignore-scripts --no-audit --no-fund valhalla-server@0.2.1
node Maps/tool/probe_local_routing.mjs
```

The probe verifies the package's WASM checksum and writes an ignored report to
`.data/routing_probe.json`. Dependencies are build-only and excluded from the
Flutter app. The experiment does not download routing graphs or call a routing
service. No fabricated route, distance or ETA is shown in Odyssey.

Remaining gates before enabling directions:

1. Obtain/build a compatible regional SEA graph. Basemap tiles are not a routing
   graph. No compatible local builder/Docker command is currently available.
2. Validate real routes, access restrictions, coverage edges, graph size,
   memory and cold/warm timings; then test the browser worker and Flutter bridge.
3. This SDK advertises auto, pedestrian, bicycle and truck profiles only. Its
   current wrapper does not support motorcycle/scooter. Evaluate another binding
   or engine before exposing these modes; do not substitute car routes.
4. Test complete local graph serving/caching with external networking disabled.
   Engine initialization alone does not establish offline routing or Chrome
   integration. Traffic-aware ETA requires a separate suitable data source.

Upstream references:
- https://github.com/tobilg/valhalla-wasm
- https://github.com/tobilg/valhalla-wasm/blob/main/docs/building-graph-data.md
- https://docs.protomaps.com/basemaps/layers

The remaining plan stages (directions, navigation, download management and richer
regional data) are not represented as delivered by this milestone.

## Validation

- 17 native map tests passed, including real atlas coverage, viewport/category
  filtering, on-demand loading, place details and saved-pin integration.
- 3 Chrome tests passed: actual tile decoding for all countries, visible land in
  all 11 country viewports and the overview, and corrupt-gzip Retry.
- Static analysis: no issues. Main app release web build succeeded; the bundled
  travel atlas checksum matches the source.
- Basemap and original KML are unchanged; edits are confined to Maps.
