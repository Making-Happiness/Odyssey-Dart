"""Reproducible local SEA pack. Run from Odyssey with build-only dependencies."""
import argparse
import hashlib
import json
import subprocess
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '.tools/python'))
from boundary_source import prepare_boundaries
from place_source import build_places
from pmtiles.reader import MmapSource, all_tiles


def tile_chunks(source, output):
    index, chunks, data = {}, [], bytearray()
    def flush():
        if data:
            name = f'tiles_{len(chunks):03}.bin'
            (output / name).write_bytes(data)
            chunks.append(name)
            data.clear()
    with source.open('rb') as stream:
        for (z, x, y), tile in all_tiles(MmapSource(stream)):
            if len(data) + len(tile) > 2 * 1024 * 1024:
                flush()
            index[f'{z}/{x}/{y}'] = [len(chunks), len(data), len(tile)]
            data.extend(tile)
    flush()
    (output / 'tile_index.json').write_text(json.dumps(index, separators=(',', ':')),
                                          encoding='utf8')
    print(f'Map: {len(index):,} tiles in {len(chunks)} chunks', flush=True)
    return chunks, len(index)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--zoom', type=int, default=11)
    args = parser.parse_args()
    output = ROOT / 'assets/offline'
    output.mkdir(parents=True, exist_ok=True)
    region = prepare_boundaries(ROOT)
    metadata = ROOT / '.data/builds.json'
    if metadata.exists():
        builds = json.loads(metadata.read_text(encoding='utf8'))
    else:
        with urllib.request.urlopen('https://build-metadata.protomaps.dev/builds.json', timeout=30) as response:
            builds = json.load(response)
    build = max(builds, key=lambda b: b['key'])
    url = 'https://build.protomaps.com/' + build['key']
    source = ROOT / f'.data/sea_z{args.zoom}.pmtiles'
    if not source.exists():
        subprocess.run([str(ROOT / '.tools/pmtiles/pmtiles.exe'), 'extract', url,
                        str(source), '--region=' + str(ROOT / '.data/sea.geojson'),
                        f'--maxzoom={args.zoom}', '--download-threads=4'], check=True)
    chunks, tiles = tile_chunks(source, output)
    counts, search = build_places(ROOT)
    (output / 'boundaries.json').write_text(json.dumps(region, separators=(',', ':')),
                                          encoding='utf8')
    manifest = {'version': 1, 'created': datetime.now(timezone.utc).isoformat(),
                'source': url, 'sourceVersion': build['version'],
                'maxZoom': args.zoom, 'tileCount': tiles, 'chunks': chunks,
                'countries': counts, 'placeCount': sum(counts.values()),
                'searchShards': search, 'searchFormat': 2,
                'attribution': '© OpenStreetMap contributors · Protomaps · GeoNames',
                'scope': 'Simplified overview map; settlements and selected natural/cultural features. No address or business completeness guarantee.'}
    payload = sum(p.stat().st_size for p in output.iterdir()
                  if p.is_file() and p.name != 'manifest.json')
    manifest['fontBytes'] = sum(p.stat().st_size for p in (ROOT / 'assets/fonts').iterdir())
    manifest['dataBytes'] = payload + manifest['fontBytes']
    for _ in range(3):
        encoded = json.dumps(manifest, ensure_ascii=False, separators=(',', ':')).encode('utf8')
        manifest['dataBytes'] = payload + manifest['fontBytes'] + len(encoded)
    if manifest['dataBytes'] > 500_000_000:
        raise RuntimeError('Pack exceeds 500 MB including fonts; lower --zoom and regenerate clean output')
    (output / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False,
                                        separators=(',', ':')), encoding='utf8')
    print(json.dumps({k: manifest[k] for k in ['tileCount', 'placeCount', 'countries', 'dataBytes']},
                     indent=2), flush=True)


if __name__ == '__main__':
    main()
