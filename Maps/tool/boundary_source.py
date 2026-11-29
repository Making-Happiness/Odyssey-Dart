"""Convert the supplied KML into topology-preserving extraction geometry."""
import json
import xml.etree.ElementTree as ET
from pathlib import Path
from shapely.geometry import Polygon, MultiPolygon, mapping
from shapely import make_valid

NS = {'k': 'http://www.opengis.net/kml/2.2'}


def prepare_boundaries(root: Path):
    tree = ET.parse(root / 'SouthEastAsia_Country_Boundaries.kml')
    features = []
    for place in tree.findall('.//k:Placemark', NS):
        code = place.find('.//k:SimpleData[@name="ISO_A2"]', NS).text
        polygons = []
        for item in place.findall('.//k:Polygon', NS):
            rings = []
            for coords in item.findall('.//k:LinearRing/k:coordinates', NS):
                ring = [tuple(map(float, token.split(',')[:2]))
                        for token in coords.text.split()]
                if len(ring) >= 4:
                    rings.append(ring)
            if rings:
                shape = make_valid(Polygon(rings[0], rings[1:]))
                if shape.geom_type == 'Polygon':
                    polygons.append(shape)
                elif shape.geom_type == 'MultiPolygon':
                    polygons.extend(shape.geoms)
        shape = make_valid(MultiPolygon(polygons)).simplify(0.005, preserve_topology=True)
        features.append({'type': 'Feature', 'properties': {
            'country': code, 'name': place.find('k:name', NS).text},
            'geometry': mapping(shape)})
    if len(features) != 11:
        raise ValueError(f'Expected 11 countries, got {len(features)}')
    collection = {'type': 'FeatureCollection', 'features': features}
    destination = root / '.data/sea.geojson'
    destination.write_text(json.dumps(collection, separators=(',', ':')), encoding='utf8')
    return collection
