"""Build a local-only car pilot with directed roads and forbidden transitions."""
import argparse
import hashlib
import heapq
import json
from pathlib import Path
from build_walking_pilot import BOUNDS, metres
from walking_source import read_local_extract
from car_access import allowed_way, directions, speed, usable_node
from car_turns import restrictions, compile_turns

ROOT = Path(__file__).resolve().parents[1]


def build(raw, source_hash):
    elements = raw['elements']
    nodes = {e['id']: e for e in elements if e['type'] == 'node'}
    rules, excluded = restrictions(elements)
    points, lookup, edges = [], {}, []
    def inside(n):
        return BOUNDS[0] <= n['lat'] <= BOUNDS[2] and BOUNDS[1] <= n['lon'] <= BOUNDS[3]
    def index(n):
        if n['id'] not in lookup:
            lookup[n['id']] = len(points)
            points.append([n['lat'], n['lon']])
        return lookup[n['id']]
    for way in elements:
        tags = way.get('tags', {})
        if way['type'] != 'way' or way['id'] in excluded or not allowed_way(tags):
            continue
        for a, b in zip(way['nodes'], way['nodes'][1:]):
            if a not in nodes or b not in nodes:
                continue
            na, nb = nodes[a], nodes[b]
            if not all(inside(n) and usable_node(n) for n in (na, nb)):
                continue
            length = round(metres((na['lat'], na['lon']), (nb['lat'], nb['lon'])), 2)
            if length <= 0:
                continue
            for direction in directions(tags):
                kph = speed(tags, direction)
                if kph <= 0:
                    continue
                ia, ib = index(na), index(nb)
                if direction == -1:
                    ia, ib = ib, ia
                edges.append([ia, ib, length, round(length * 3.6 / kph, 3),
                              tags.get('name', 'Unnamed public road'), way['id']])
    bans = compile_turns(rules, lookup, edges)
    result = dict(schema=1, profile='car', name='Intramuros driving pilot',
                  bounds=BOUNDS, nodes=points, edges=edges, forbiddenTurns=bans,
                  sourceSha256=source_hash, license='ODbL-1.0',
                  source='Local OSM snapshot; see PILOT_LICENSE.txt',
                  unsupportedRestrictionWaysExcluded=len(excluded))
    result.update(sample_route(points, edges, bans))
    return result


def sample_route(points, edges, bans):
    if not edges:
        raise ValueError('No usable public roads in the local extract')
    start = min(range(len(points)), key=lambda i: metres(points[i], (14.5914, 120.9736)))
    outgoing, forbidden = {}, set(map(tuple, bans))
    for i, edge in enumerate(edges):
        outgoing.setdefault(edge[0], []).append(i)
    costs, distances, queue = {-1: 0}, {-1: 0}, [(0, -1)]
    while queue:
        cost, previous = heapq.heappop(queue)
        if cost != costs[previous]:
            continue
        node = start if previous == -1 else edges[previous][1]
        for i in outgoing.get(node, []):
            edge = edges[i]
            if (previous, i) in forbidden or (previous >= 0 and edge[1] == edges[previous][0]):
                continue
            candidate = cost + edge[3]
            if candidate < costs.get(i, float('inf')):
                costs[i], distances[i] = candidate, distances[previous] + edge[2]
                heapq.heappush(queue, (candidate, i))
    best = {}
    for edge, cost in costs.items():
        if edge >= 0:
            node = edges[edge][1]
            if node not in best or cost < costs[best[node]]:
                best[node] = edge
    candidates = [i for n, i in best.items() if n != start and 500 <= distances[i] <= 1800]
    if not candidates:
        raise ValueError('No connected driving sample in this extract')
    end = min(candidates, key=lambda i: abs(distances[i] - 1000))
    return dict(sample=[points[start], points[edges[end][1]]],
                sampleNetworkMetres=round(distances[end], 2), sampleSeconds=round(costs[end], 3))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--source', default='.data/intramuros_walk_source.json')
    source = (ROOT / parser.parse_args().source).resolve()
    if not source.is_relative_to(ROOT) or not source.is_file():
        raise FileNotFoundError('Provide an existing local .osm or .json file inside Maps. No network fallback.')
    data = source.read_bytes()
    raw = json.loads(read_local_extract(source) if source.suffix == '.osm' else data)
    if raw.get('remark') or not raw.get('elements'):
        raise ValueError('Incomplete local OSM snapshot')
    result = build(raw, hashlib.sha256(data).hexdigest())
    output = ROOT / 'assets/atlas/pilot_drive.json'
    output.write_text(json.dumps(result, ensure_ascii=False, separators=(',', ':')), encoding='utf8')
    print(json.dumps(dict(nodes=len(result['nodes']), edges=len(result['edges']),
                         forbiddenTurns=len(result['forbiddenTurns']), bytes=output.stat().st_size,
                         sampleMetres=result['sampleNetworkMetres'], sampleSeconds=result['sampleSeconds'])))


if __name__ == '__main__':
    main()
