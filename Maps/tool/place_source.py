"""Build small searchable name shards; original ZIPs stay out of runtime assets."""
import concurrent.futures
import io
import json
import unicodedata
import urllib.request
import zipfile
from collections import defaultdict
from pathlib import Path

COUNTRIES = ['BN', 'KH', 'ID', 'LA', 'MY', 'MM', 'PH', 'SG', 'TH', 'TL', 'VN']
SELECTED = {'AIRP', 'BCH', 'CAVE', 'CSTL', 'HSTS', 'ISL', 'ISLS', 'LK', 'MUS',
            'MT', 'MTS', 'NPK', 'PK', 'PKS', 'PRK', 'RSTN', 'RUIN', 'STM',
            'TMPL', 'VAL', 'VLC', 'WLL', 'WTRF', 'ZOO', 'MNMT', 'SHRN', 'RLG'}


def normalize(value):
    value = value.lower().replace('đ', 'd')
    value = ''.join(c for c in unicodedata.normalize('NFKD', value)
                    if not unicodedata.combining(c))
    return ' '.join(''.join(c if c.isalnum() else ' ' for c in value).split())


def download_country(root: Path, code):
    destination = root / f'.data/{code}.zip'
    if not destination.exists():
        print(f'Downloading GeoNames {code}', flush=True)
        with urllib.request.urlopen(
                f'https://download.geonames.org/export/dump/{code}.zip', timeout=90) as response:
            destination.write_bytes(response.read())
    with zipfile.ZipFile(destination) as archive:
        text = io.TextIOWrapper(archive.open(f'{code}.txt'), encoding='utf8')
        rows = []
        for line in text:
            fields = line.rstrip('\n').split('\t')
            if len(fields) < 19:
                continue
            feature = fields[7]
            if fields[6] != 'P' and feature not in SELECTED and feature not in {'ADM1', 'PCLI'}:
                continue
            if feature in {'PPLH', 'PPLQ', 'PPLW'}:
                continue
            lat, lng = float(fields[4]), float(fields[5])
            if not (-11 <= lat <= 29 and 92 <= lng <= 141):
                continue
            aliases = list(dict.fromkeys([fields[1], fields[2]] + fields[3].split(',')))[:6]
            aliases = [a for a in aliases if a and len(a) <= 100]
            population = int(fields[14] or 0)
            normalized = list(dict.fromkeys(normalize(alias) for alias in aliases))
            rows.append([fields[0], fields[1], round(lat, 5), round(lng, 5),
                         code, feature, population, normalized])
        return code, rows


def build_places(root: Path):
    shards = defaultdict(list)
    counts = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
        results = executor.map(lambda code: download_country(root, code), COUNTRIES)
        for code, rows in results:
            counts[code] = len(rows)
            for row in rows:
                prefixes = {word[:2] for alias in row[7]
                            for word in alias.split() if len(word) >= 2}
                for prefix in prefixes:
                    shards[prefix].append(row)
    files = {}
    output = root / 'assets/offline'
    for prefix, rows in sorted(shards.items()):
        name = 'search_' + prefix.encode('utf8').hex() + '.json'
        rows.sort(key=lambda r: (-r[6], r[1]))
        (output / name).write_text(json.dumps(rows, ensure_ascii=False,
                                            separators=(',', ':')), encoding='utf8')
        files[prefix] = name
    print(f'Search: {sum(counts.values()):,} places in {len(files)} shards', flush=True)
    return counts, files
