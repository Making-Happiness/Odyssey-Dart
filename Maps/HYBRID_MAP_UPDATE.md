# Hybrid maps delivery

Changed scope: MapTiler online tiles and SEA geocoding, existing local assets as
fallback; local/API/straight-line routing; gallery; story widgets; local trail.
Only Maps/ source/config/docs/test files are edited for this delivery.

Routing host verified against official ORS migration notice and API docs:
https://ask.openrouteservice.org/t/reducing-the-quota-of-deprecated-api-api-openrouteservice-org/8013
https://giscience.github.io/openrouteservice/api-reference/endpoints/directions/requests-and-return-types
The supported host is api.heigit.org, endpoint /v2/directions/{profile}/geojson.
No deprecated-host routing request is made.

Implemented APIs and flags are documented in README.md. Proxy source and atomic
per-user quota SQL are under supabase_functions/route/. Client URL/key defaults
for routing are intentionally empty. MapTiler Default, Satellite and Manila
geocoding were checked live and returned HTTP 200 with the supplied key.

Pending owner work: deploy the proxy/SQL and set its URL (or provide a separate
ORS key/base URL). Live authenticated ORS routing cannot be tested without those.
Provide a gallery repository for real photos and place exported story buttons
in the host UI; this task does not edit app story screens. Native host location
permissions must be supplied by the app. Browser GPS still depends on permission.
No background recording, live traffic, spoken guidance or native turn navigation.

Verification on this device: plain native flutter test passed 41 tests. The
Chrome suite passed 14 checks covering all-country land rendering, damaged tile
Retry, local pilot routes, resolver/cache/quota behavior and Gallery/story UI.
A further story GPS-success case confirms a three-point road geometry is fetched
only after a tap, with From and To prefilled. Journey recording/photo attachment
and local restoration passed their tests. flutter analyze reported no issues.
Standalone example release web build passed with local renderer resources.
The Edge Function passed deno check and deno lint. Its dependency lock is included.
The original KML and offline country tile pack are unchanged. Geographic assets
remain 368,552,940 bytes (about 369 MB). No root app source files were edited.
