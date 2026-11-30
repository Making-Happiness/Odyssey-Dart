# Local map data policy

Map display, place search and route calculation must not call foreign/third-party
map or routing APIs. Map builders must read local input snapshots, with no
automatic external-service fallback. Missing inputs produce an actionable error.

Local HTTP asset serving for Chrome and local browser-test tools are permitted;
they are not foreign map services. Attribution and source URLs are descriptive
links. They do not authorize requests to fetch data or calculate routes.

The initial pilot source was acquired from OpenStreetMap's map API during
development before the stricter policy was clarified. It is retained as a local
snapshot, with provenance; no credentials were used. API download code was then
removed. Existing country tiles/GeoNames snapshots also remain local data.

The production routing pilot is pure Dart over bundled graph edges. It does not
use the isolated experimental Valhalla WASM tool, hosted routing servers, traffic
APIs or API keys. Existing non-map account/feed services are outside this module.
The no-API restriction applies only to maps. Supabase authentication, account,
storage and feed APIs remain permitted and retain their existing configuration.

Current builder inputs under Maps/.data:
- sea_z11.pmtiles and matching builds.json metadata
- GeoNames country ZIPs for the 11 countries
- Local .osm XML or JSON for walking and car graph generation

Tests block networking while parsing local inputs, calculating walking routes
and performing local searches. A failed or disconnected route must remain an
error, never a straight-line fallback labelled as directions.
