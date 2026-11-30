# Discovery design and local directions pilot

## Delivered

- Discovery clusters use stacked category glyphs, not large numeric bubbles.
  Marker density adapts to zoom; icons have light/dark category colors and
  44-pixel hit areas. Tooltip counts remain available for accessibility.
- Desktop place cards sit at the side without dimming the map. Mobile uses a
  compact bottom sheet. Details contain coordinates, provenance and limitations;
  primary actions are Directions here, Save place and Use as start.
- Search is capped at a readable desktop width and filters by country/type.
  It combines existing name shards with the travel atlas, deduplicating by ID.
  The shared story/trip location picker now exposes the same local name search.
- A visible Directions action opens From/To selection, swapping, saved-place
  selection, local search and picking endpoints on the map.
- A bundled walking graph covers latitude 14.579–14.598, longitude
  120.967–120.985 (Intramuros, Manila). It has 5,817 nodes and 12,501 directed
  edges; JSON size 674,766 bytes. The independent builder and Dart shortest-path
  implementation agree on a 650.23 m sample route.
- Route lines follow the stored OSM node/way topology. Distance, approximate
  walking duration, an arrival estimate and named route segments are shown.
  Endpoint offsets are disclosed; unmapped approaches are excluded from totals.
- The parent Map page hides story/plan cards while the Directions panel is open.

## Scope and rules

This is a walking-only pilot, not all-SEA routing or turn-by-turn navigation.
Car, motorcycle, GPS following, live traffic, spoken guidance, automatic rerouting
and saving a route into a trip are not exposed as working features.

Walking rules reject restricted access, unknown foot access values, conditional
access, motorway-like ways and pedestrian areas without an explicit line network.
Pedestrian one-way tags control directed edges; ordinary car one-way tags do not.
Explicit pedestrian turn-restriction relations conservatively exclude affected
ways. Gate/barrier filtering is conservative. Time assumes 4.5 km/h, with slower
steps; real conditions and elevation are not modelled. This is not wheelchair
accessibility routing. Missing graph connections yield a no-route error.

Endpoints must be inside the pilot bounds and within 80 m of a graph node.
The sample walk uses real connected nodes, not fabricated demonstration roads.

## No foreign API calls

See LOCAL_DATA_POLICY.md. All map builders now require local files. The pilot
source was obtained through OSM's map API before that stricter requirement was
clarified; the download/fallback code has been removed. Routing and search make
no external service calls. Local HTTP is used only to serve bundled assets in
Chrome and browser tests. API keys and production demo-server dependencies are
absent.

Rebuild the graph from an existing local snapshot, from the project root:

```powershell
python Maps/tool/build_walking_pilot.py --source .data/intramuros_walk_source.json
python Maps/tool/test_local_build_policy.py
```

The .osm XML alternative uses the same local parser. Build inputs remain ignored;
the derived graph, license and reproducible builder ship with the project.

## Inspect

Run Maps/tool/run_odyssey.ps1. Open Map → Directions → Try sample walk.
For discovery, use Explore places and zoom into a region. A single place opens
its card; a cluster expands with zoom, then offers a list at maximum zoom.

Ignored visual test artifacts under .data are discovery_preview.png,
place_card_preview.png and directions_preview.png. Native and Chrome tests
exercise the graph, errors, search filters, place saving and panel behavior.

## Verification results

- Static analysis: no issues. Main app release web build: passed with local
  renderer resources (`--no-web-resources-cdn`).
- Root tests: 57 passed. Native Maps tests: 23 passed. Chrome tests: 4 passed.
  Python local-input/access-policy checks: 3 passed.
- From/To interaction covers a saved start, country filter, destination picked
  on the map, route calculation, swapping endpoints and closing Directions.
- Actual graph paths follow stored edges; native Dart and the independent
  Python builder agree on the sample's 650.23 m distance. Uncovered,
  disconnected and distant endpoints return errors with networking disabled.
- Geographic assets/fonts total 368,264,728 bytes, below the 500 MB budget.
  Existing country tile data and the supplied KML are preserved.
- Reviewed discovery, place-card and directions screenshots from real bundled
  data. No external map/routing API is required by the app or builders.
