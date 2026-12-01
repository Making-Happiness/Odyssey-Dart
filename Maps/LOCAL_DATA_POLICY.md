# Current hybrid map data policy

The latest hybrid-map request supersedes the earlier no-map-API policy.
MapTiler tiles/geocoding are now permitted and primary. OpenRouteService road
routing is permitted, preferably through the included authenticated proxy.
Client flags/URLs live in lib/config/map_config.dart; routing credentials default
to empty. The supplied MapTiler key is used only through that config.

The downloaded SEA pack remains the tile fallback when online tiles/key fail.
Offline search, pins and coordinate picking remain available. Local Intramuros
road graphs take priority for both covered endpoints. Outside the pilot, cached
or configured API directions are used, otherwise an explicitly dashed distance
estimate. No straight line is labelled as a usable driving/walking road path.

Map builders still require local snapshots and do not download replacements.
Existing source provenance and licenses remain unchanged. Supabase auth/feed
APIs elsewhere in the app are unaffected. Journey trails are stored locally.
