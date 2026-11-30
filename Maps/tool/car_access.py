"""Conservative car access and estimated speeds for the local pilot only."""
import re

SPEEDS = {'motorway': 70, 'motorway_link': 30, 'trunk': 50, 'trunk_link': 25,
          'primary': 40, 'primary_link': 25, 'secondary': 35, 'secondary_link': 20,
          'tertiary': 30, 'tertiary_link': 20, 'unclassified': 25,
          'residential': 20, 'living_street': 10, 'service': 10}
ACCESS = ('motorcar', 'motor_vehicle', 'vehicle', 'access')
ALLOWED = {'yes', 'permissive', 'designated'}


def public_access(tags):
    if any(k.split(':')[0] in ACCESS and 'conditional' in k for k in tags):
        return False
    return next((tags[k] in ALLOWED for k in ACCESS if k in tags), True)


def usable_node(node):
    tags = node.get('tags', {})
    if not public_access(tags) or tags.get('ford') == 'yes':
        return False
    barrier = tags.get('barrier')
    return not barrier or barrier in {'no', 'entrance', 'toll_booth', 'cattle_grid'}


def allowed_way(tags):
    return (tags.get('highway') in SPEEDS and tags.get('area') != 'yes'
            and public_access(tags) and tags.get('ford') != 'yes'
            and not any('conditional' in k for k in tags if k.startswith('oneway'))
            and not any(k.startswith('maxspeed') and ':conditional' in k for k in tags)
            and not any(k in tags for k in ('motorcar:forward', 'motorcar:backward',
                'motor_vehicle:forward', 'motor_vehicle:backward',
                'vehicle:forward', 'vehicle:backward', 'access:forward', 'access:backward')))


def directions(tags):
    value = next((tags[k] for k in ('oneway:motorcar', 'oneway:motor_vehicle',
                                  'oneway:vehicle', 'oneway') if k in tags), None)
    if value is None:
        value = 'yes' if tags.get('junction') == 'roundabout' or tags['highway'] == 'motorway' else 'no'
    if value in {'yes', '1', 'true'}:
        return (1,)
    if value == '-1':
        return (-1,)
    if value in {'no', '0', 'false'}:
        return (1, -1)
    return ()  # Reversible/alternating/unknown roads are not assumed open.


def speed(tags, direction):
    value = tags.get('maxspeed:forward' if direction == 1 else 'maxspeed:backward',
                     tags.get('maxspeed', ''))
    match = re.fullmatch(r'\s*(\d+(?:\.\d+)?)\s*(mph|km/h|kph)?\s*', value)
    limit = float(match[1]) * (1.609344 if match[2] == 'mph' else 1) if match else None
    estimate = SPEEDS[tags['highway']]
    if tags.get('surface') in {'unpaved', 'gravel', 'dirt', 'ground', 'sand'}:
        estimate = min(estimate, 10)
    return min(estimate, limit) if limit is not None else estimate
