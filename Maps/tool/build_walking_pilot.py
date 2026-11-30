"""Build a conservative walking graph exclusively from a local source file."""
import argparse
import hashlib
import heapq
import json
import math
from datetime import datetime, timezone
from pathlib import Path
from walking_source import read_local_extract

ROOT = Path(__file__).resolve().parents[1]
BOUNDS = [14.579, 120.967, 14.598, 120.985]  # south, west, north, east
WALKABLE = {'footway', 'pedestrian', 'path', 'steps', 'living_street',
            'residential', 'service', 'unclassified', 'tertiary', 'secondary'}
ALLOW = {'yes', 'designated', 'permissive'}


def allowed(tags):
    if tags.get('highway') not in WALKABLE or tags.get('area') == 'yes':
        return False
    if any(k in tags for k in ('foot:conditional', 'access:conditional', 'oneway:foot:conditional')):
        return False
    foot = tags.get('foot')
    if foot and foot not in ALLOW:
        return False
    return foot in ALLOW or tags.get('access', 'yes') in ALLOW


def metres(a, b):
    lat1, lon1, lat2, lon2 = map(math.radians, [*a, *b])
    h = math.sin((lat2-lat1)/2)**2 + math.cos(lat1)*math.cos(lat2)*math.sin((lon2-lon1)/2)**2
    return 6371000 * 2 * math.asin(min(1, math.sqrt(h)))


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--source',default='.data/intramuros_walk_source.json',
                        help='Local .osm XML or .json snapshot, relative to Maps')
    source=(ROOT/parser.parse_args().source).resolve()
    if not source.is_relative_to(ROOT):
        raise ValueError('Source must be inside Maps')
    if not source.is_file():
        raise FileNotFoundError(f'Local source missing: {source}. No network fallback is permitted.')
    data=read_local_extract(source) if source.suffix=='.osm' else source.read_bytes()
    raw=json.loads(data)
    if raw.get('remark') or not raw.get('elements'):
        raise ValueError('Incomplete local OSM snapshot')
    nodes = {n['id']: n for n in raw['elements'] if n['type'] == 'node'}
    excluded = set()
    for r in raw['elements']:
        t = r.get('tags', {})
        if r['type'] == 'relation' and ('restriction:foot' in t or t.get('type') == 'restriction:foot'):
            excluded.update(m['ref'] for m in r['members'] if m['type'] == 'way')
    points, lookup, edges = [], {}, []
    def index(node):
        if node['id'] not in lookup:
            lookup[node['id']] = len(points)
            points.append([node['lat'], node['lon']])
        return lookup[node['id']]
    def usable(n):
        t = n.get('tags', {})
        if not (BOUNDS[0] <= n['lat'] <= BOUNDS[2] and BOUNDS[1] <= n['lon'] <= BOUNDS[3]):
            return False
        if t.get('foot', 'yes') not in ALLOW or t.get('access', 'yes') not in ALLOW:
            return False
        if t.get('barrier') in {'wall', 'fence', 'block', 'stile'}:
            return False
        if t.get('barrier') in {'gate', 'lift_gate', 'swing_gate'} and t.get('foot') not in ALLOW:
            return False
        return not any(k in t for k in ('access:conditional', 'foot:conditional'))
    for w in raw['elements']:
        t = w.get('tags', {})
        if w['type'] != 'way' or w['id'] in excluded or not allowed(t):
            continue
        for a, b in zip(w['nodes'], w['nodes'][1:]):
            if a not in nodes or b not in nodes or not usable(nodes[a]) or not usable(nodes[b]):
                continue
            na, nb = nodes[a], nodes[b]
            distance = round(metres((na['lat'], na['lon']), (nb['lat'], nb['lon'])), 2)
            if distance <= 0:
                continue
            ia, ib = index(na), index(nb)
            name = t.get('name', 'Steps' if t['highway'] == 'steps' else 'Unnamed public way')
            seconds = round(distance / (0.7 if t['highway'] == 'steps' else 1.25), 2)
            direction = t.get('oneway:foot', 'no')
            if direction not in {'yes', '1', 'true', '-1', 'no', '0', 'false'}:
                continue
            if direction != '-1':
                edges.append([ia, ib, distance, seconds, name])
            if direction not in {'yes', '1', 'true'}:
                edges.append([ib, ia, distance, seconds, name])
    # Select a connected sample from actual graph nodes, never imaginary roads.
    adjacency = {}
    for a,b,d,s,n in edges:
        adjacency.setdefault(a, []).append((b,d))
    start = min(adjacency, key=lambda i: metres(points[i], (14.5914,120.9736)))
    dist, queue = {start: 0}, [(0,start)]
    while queue:
        cost, a = heapq.heappop(queue)
        if cost != dist[a]: continue
        for b,d in adjacency.get(a, []):
            if cost+d < dist.get(b, math.inf):
                dist[b] = cost+d; heapq.heappush(queue,(cost+d,b))
    candidates = [i for i in dist if 400 <= dist[i] <= 900]
    end = min(candidates, key=lambda i: abs(dist[i]-650))
    result = dict(name='Intramuros walking pilot', bounds=BOUNDS,
        created=datetime.now(timezone.utc).isoformat(),
        osmTimestamp=raw.get('osm3s',{}).get('timestamp_osm_base'),
        source='https://www.openstreetmap.org/', license='ODbL-1.0',
        sourceSha256=hashlib.sha256(source.read_bytes()).hexdigest(),
        nodes=points, edges=edges, sample=[points[start],points[end]],
        sampleNetworkMetres=round(dist[end],2))
    output = ROOT / 'assets/atlas/pilot_walk.json'
    output.write_text(json.dumps(result,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    print(json.dumps({k:v for k,v in result.items() if k not in {'nodes','edges'}},indent=2))
    print(f'{len(points)} nodes; {len(edges)} directed edges; {output.stat().st_size} bytes')


if __name__ == '__main__':
    main()
