"""Compile node-via OSM restrictions; close unsupported relation ways."""
MODES = {'motorcar', 'motor_vehicle', 'vehicle'}
KINDS = {'no_left_turn', 'no_right_turn', 'no_straight_on', 'no_u_turn',
         'no_entry', 'no_exit', 'only_left_turn', 'only_right_turn', 'only_straight_on'}


def restrictions(elements):
    rules, excluded = [], set()
    for row in elements:
        tags = row.get('tags', {})
        if row['type'] != 'relation' or tags.get('type') != 'restriction':
            continue
        if MODES.intersection(tags.get('except', '').replace(' ', '').split(';')):
            continue
        key = next((k for k in ('restriction:motorcar', 'restriction:motor_vehicle',
                               'restriction:vehicle', 'restriction') if k in tags), None)
        conditional = any(k.startswith('restriction') and 'conditional' in k
                          and not any(x in k for x in (':foot', ':bicycle', ':bus', ':hgv')) for k in tags)
        if key is None and not conditional:
            continue
        ways = [m['ref'] for m in row['members'] if m['type'] == 'way']
        via = [m for m in row['members'] if m['role'] == 'via']
        source = [m['ref'] for m in row['members'] if m['role'] == 'from' and m['type'] == 'way']
        target = [m['ref'] for m in row['members'] if m['role'] == 'to' and m['type'] == 'way']
        kind = tags.get(key)
        if conditional or kind not in KINDS or len(via) != 1 or via[0]['type'] != 'node' or not source or not target:
            excluded.update(ways)
            continue
        rules.append((via[0]['ref'], set(source), set(target), kind))
    return rules, excluded


def compile_turns(rules, lookup, edges):
    incoming, outgoing = {}, {}
    for i, e in enumerate(edges):
        outgoing.setdefault(e[0], []).append(i)
        incoming.setdefault(e[1], []).append(i)
    bans = set()
    for via, sources, targets, kind in rules:
        node = lookup.get(via)
        if node is None:
            continue
        for a in incoming.get(node, []):
            if edges[a][5] not in sources:
                continue
            for b in outgoing.get(node, []):
                matches = edges[b][5] in targets
                if kind == 'no_u_turn':
                    matches = matches and edges[b][1] == edges[a][0]
                if (kind.startswith('only_') and not matches) or (kind.startswith('no_') and matches):
                    bans.add((a, b))
    return [list(pair) for pair in sorted(bans)]
