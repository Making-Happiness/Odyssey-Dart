"""Parse a local OSM XML snapshot. No network access."""
import json
import xml.etree.ElementTree as ET


def read_local_extract(path):
    root = ET.parse(path).getroot()
    elements = []
    for n in root:
        if n.tag not in {'node', 'way', 'relation'}:
            continue
        row = dict(type=n.tag, id=int(n.attrib['id']),
                   tags={t.attrib['k']:t.attrib['v'] for t in n.findall('tag')})
        if n.tag == 'node':
            row.update(lat=float(n.attrib['lat']),lon=float(n.attrib['lon']))
        if n.tag == 'way':
            row['nodes']=[int(x.attrib['ref']) for x in n.findall('nd')]
        if n.tag == 'relation':
            row['members']=[dict(type=x.attrib['type'],ref=int(x.attrib['ref']),role=x.attrib['role']) for x in n.findall('member')]
        elements.append(row)
    if not elements:
        raise RuntimeError('No OSM data')
    return json.dumps(dict(elements=elements,sourceFile=path.name),separators=(',',':')).encode()
