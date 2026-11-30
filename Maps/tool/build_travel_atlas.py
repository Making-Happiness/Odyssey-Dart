"""Build travel POIs from cached GeoNames country snapshots; no network or keys."""
import json
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATEGORIES = {
    'AIRP': 'Transport', 'RSTN': 'Transport', 'BCH': 'Nature',
    'PRK': 'Nature', 'NPK': 'Nature', 'CAVE': 'Nature',
    'HSTS': 'Culture', 'MUS': 'Culture', 'TMPL': 'Culture',
    'RUIN': 'Culture', 'MNMT': 'Culture', 'CSTL': 'Culture',
    'HSP': 'Health', 'CMP': 'Camping', 'MKT': 'Markets',
}


def main():
    rows = []
    for country in ['BN', 'KH', 'ID', 'LA', 'MY', 'MM', 'PH', 'SG', 'TH', 'TL', 'VN']:
        with zipfile.ZipFile(ROOT / f'.data/{country}.zip') as archive:
            for line in archive.read(f'{country}.txt').decode('utf8').splitlines():
                f = line.split('\t')
                if len(f) < 19 or f[7] not in CATEGORIES:
                    continue
                lat, lng = float(f[4]), float(f[5])
                if not (-11 <= lat <= 29 and 92 <= lng <= 141):
                    continue
                rows.append(dict(id=f[0], name=f[1], lat=lat, lng=lng,
                                 category=CATEGORIES[f[7]], country=country,
                                 kind=f[7], description='', photos=[], bestSeason=None))
    rows.sort(key=lambda r: (r['country'], r['name'], r['id']))
    output = ROOT / 'assets/atlas/tourist_spots.json'
    output.write_text(json.dumps(rows, ensure_ascii=False, separators=(',', ':')), encoding='utf8')
    print(json.dumps(dict(records=len(rows), bytes=output.stat().st_size,
                         countries=dict(Counter(r['country'] for r in rows))), indent=2))


if __name__ == '__main__':
    main()
