# Local car-routing pilot and password visibility

## Available now

Map → Directions includes Walk and Drive. Driving uses a separate graph built
from the existing local OSM snapshot, not from display-tile lines or a hosted
routing service. It covers the same Intramuros box: latitude 14.579–14.598,
longitude 120.967–120.985. The basemap/search still cover all 11 SEA countries.

The car graph has 2,787 nodes, 4,085 directed edges and 30 forbidden transitions.
It is 287,882 bytes. The real sample is 1,005.81 m, with 130.894 seconds of
estimated road-travel time. Python and Dart independently search directed edge
states, so arriving at a junction along a different road preserves turn rules.
Selection minimizes estimated time, whereas Walk minimizes mapped distance.

The builder considers motorcar/motor_vehicle/vehicle/access precedence,
one-way directions, implicit roundabout direction, vehicle barriers and numeric
speed limits, including mph and directional limits. Footways and restricted
roads are excluded. Known node-via no/only-turn relations produce forbidden
transitions. Unsupported/conditional restrictions conservatively close affected
ways. Immediate U-turns are excluded, including when they could be legal.
Destination-only roads and unsupported access cases are omitted rather than
assumed open. These rules can leave a route unavailable.

Times are estimates, not live ETAs: traffic, signals, parking, road closures,
local conditions and unmapped endpoint approaches are excluded. Default road
speeds are estimates, not a statement of local legal limits. Endpoint snapping
is limited to 80 m; offsets are disclosed and excluded from route distance.
Motorcycle routing, GPS following and turn-by-turn navigation remain absent.

Switching mode invalidates pending work and clears the prior route. From/To
selection, search, saved pins and map picking work in either mode. Outside or
disconnected locations produce an error, with no fabricated straight-line route.

## Local source policy and remaining coverage

No external map/routing API or API key is used. Both builders require existing
local files. The original snapshot's acquisition/provenance is documented in
LOCAL_DATA_POLICY.md and PILOT_LICENSE.txt. The new car graph uses that same
snapshot without another download.

All-country driving is not complete. No country-scale .osm.pbf road extracts
or prebuilt routing graphs were found in this project. Expanding coverage needs
those inputs plus a regional preprocessing/storage strategy and validation for
each country's road rules. The small JSON pilot builder is not a country-scale
PBF processor. Do not treat the installed 11-country display pack as driving
coverage. No source download is authorized by merely running a map builder.

Rebuild only the current pilot, from the project root:

```powershell
python Maps/tool/build_driving_pilot.py --source .data/intramuros_walk_source.json
python Maps/tool/test_driving_builder.py
```

OSM tag references used for implementation:
[vehicle access](https://wiki.openstreetmap.org/wiki/Key:motorcar),
[one-way roads](https://wiki.openstreetmap.org/wiki/Key:oneway),
[turn restrictions](https://wiki.openstreetmap.org/wiki/Relation:restriction),
[speed limits](https://wiki.openstreetmap.org/wiki/Key:maxspeed).
These are documentation links, not runtime endpoints.

## Login

The shared password field now keeps its eye button even when a custom trailing
action is present. Login offers Show/Hide password alongside Forgot; signup
retains its eye button. Passwords remain hidden initially. Supabase's URL/key
and authentication flow are unchanged; the local-only restriction is for maps.
An invalid email/password response still requires checking the credentials or
using Forgot to reset the account password.

## Validation

Targeted routing tests pass with networking disabled: real graph/sample,
forbidden turns, different arrivals at the same junction, fastest-time choice,
one-way reverse rejection, disconnected/outside endpoints and malformed data.
The driving builder's five rule/input checks pass; the existing three local
source policy checks pass. The password visibility regression test passes.
Full app tests: 58 passed. Native map tests: 28 passed. Chrome tests: 4 passed,
including driving and walking calculations and land rendering for all 11 countries.
The release web build passed using local renderer resources. The built graph and
license match their source hashes. Geographic assets/fonts total 368,552,940 bytes
(about 369 MB), under the 500 MB target. Existing country tiles, KML and Supabase
configuration are unchanged. Visual artifacts stay ignored under .data; the
driving view is `.data/driving_preview.png`.
