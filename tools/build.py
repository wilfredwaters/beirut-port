"""Build data.js from the tables in data/.

  python3 tools/build.py

Reads places.csv, events.csv, flows.csv, routes.csv, rings.csv, incidents.csv, overture_port.csv,
port_outline.geojson, osm_places.csv, ghsl.csv and narration.csv; checks that every reference resolves, every date parses and every source has a link;
counts what stood inside the safety distances (the zones step); writes data.js and stamps index.html's local
scripts with their content's hash. Exits with a message on the first problem, so a bad row never reaches the page.
Arabic text sits in *_ar columns beside the English.
"""
import csv, hashlib, json, math, re, sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'

KINDS = {'rule', 'warning', 'voyage', 'port', 'ruling', 'claim', 'fire', 'blast', 'reach', 'response', 'probe', 'obstruction', 'world'}
PLACE_KINDS = {'site', 'port', 'state', 'court', 'hospital', 'place', 'seaport', 'origin', 'owner', 'heard', 'recorded',
               'home', 'foreign', 'warned'}
TIERS = {'record', 'reported', 'unverified'}
LINES = {'land', 'sea', 'warning', 'reply', 'owner', 'response', 'felt', 'recorded', 'hospital', 'dead', 'justice'}
MODES = {'land', 'sea'}
COORD_DP = 5                 # footprint coordinates: about 1 m
HOME = 'hangar12'
ZONE_EVENT = 'rules'         # the safety distances are the rings of this step (rings.csv)
KEEP_M = 2400                # footprints drawn: within this distance of hangar 12
M_PER_DEG_LAT = 110574
NOT_HOSPITALS = ('Red Cross',)   # OSM tags the Red Cross's Gemmayzeh center a hospital; it is not one


def fail(msg):
    sys.exit('build.py: ' + msg)


def rows(name):
    with open(DATA / name, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def sources(text, where):
    # "label|url ;; label|url" -> [[label, url], ...]
    out = []
    for part in text.split(';;'):
        bits = part.strip().rsplit('|', 1)
        if len(bits) != 2 or not bits[1].startswith('http'):
            fail(f'{where}: a source without a link: {part!r}')
        out.append([bits[0].strip(), bits[1].strip()])
    return out


def arabic(r, fields, where, lists=None):
    """The row's Arabic text, from its *_ar columns: {} when it has none.
    lists: name -> the English list it must match item for item (split on ' ;; ')."""
    out = {k: r[k + '_ar'].strip() for k in fields if r.get(k + '_ar', '').strip()}
    for k, en in (lists or {}).items():
        v = r.get(k + '_ar', '').strip()
        if v:
            parts = [x.strip() for x in v.split(';;')]
            if len(parts) != len(en):
                fail(f'{where}: {k}_ar has {len(parts)} items, {k} has {len(en)}')
            out[k] = parts
    return out


def places():
    out = {}
    for r in rows('places.csv'):
        if r['kind'] not in PLACE_KINDS:
            fail(f"place {r['key']}: unknown kind {r['kind']}")
        lat, lon = float(r['lat']), float(r['lon'])
        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            fail(f"place {r['key']}: coordinates out of range")
        out[r['key']] = {'name': r['name'], 'lat': lat, 'lon': lon, 'kind': r['kind'], 'note': r['note'],
                         'ar': arabic(r, ('name', 'note'), 'place ' + r['key'])}
    return out


def media(text, where):
    """Videos and pictures under a step's text, joined by ' ;; ':
    'video|YouTube id|label', 'vimeo|Vimeo id|label' or 'image|url|caption|link'."""
    out = []
    for item in filter(None, (x.strip() for x in text.split(';;'))):
        f = [x.strip() for x in item.split('|')]
        if f[0] == 'video' and len(f) == 3 and re.fullmatch(r'[\w-]{11}', f[1]):
            out.append({'video': f[1], 'label': f[2]})
        elif f[0] == 'vimeo' and len(f) == 3 and f[1].isdigit():
            out.append({'vimeo': f[1], 'label': f[2]})
        elif f[0] == 'image' and len(f) == 4 and f[1].startswith('https://') and f[3].startswith('https://'):
            out.append({'image': f[1], 'label': f[2], 'link': f[3]})
        else:
            fail(f'{where}: bad media item {item!r}')
    return out


def media_ar(parts, en, where):
    # Each Arabic media item is a caption, or 'YouTube id|caption' for a video with its own Arabic version.
    out = []
    for p, m in zip(parts, en):
        f = p.split('|', 1)
        if len(f) == 2 and re.fullmatch(r'[\w-]{11}', f[0]):
            if 'video' not in m:
                fail(f'{where}: an Arabic video for a non-video item')
            out.append({'video': f[0], 'label': f[1].strip()})
        else:
            out.append({'label': p})
    return out


def events(pl):
    out, last = [], ''
    for r in rows('events.csv'):
        where = 'event ' + r['id']
        date.fromisoformat(r['date'])
        if r['date'] < last:
            fail(f'{where}: out of date order')
        last = r['date']
        if r['kind'] not in KINDS:
            fail(f"{where}: unknown kind {r['kind']}")
        if r['place'] not in pl:
            fail(f"{where}: unknown place {r['place']}")
        e = {k: r[k] for k in ('id', 'date', 'shown', 'kind', 'place', 'title', 'text')}
        for k in ('dead', 'injured'):
            e[k] = int(r[k]) if r[k] else None
        e['sources'] = sources(r['sources'], where)
        e['media'] = media(r.get('media', ''), where)
        e['ar'] = arabic(r, ('shown', 'title', 'text'), where, {'media': e['media'], 'sources': e['sources']})
        if 'media' in e['ar']:
            e['ar']['media'] = media_ar(e['ar']['media'], e['media'], where)
        for k in ('title', 'text'):
            if k not in e['ar']:
                fail(f'{where}: no Arabic {k}')
        e['also'] = (r.get('also') or '').split()
        bad = [k for k in e['also'] if k not in pl]
        if bad:
            fail(f'{where}: unknown also places {bad}')
        out.append(e)
    ids = [e['id'] for e in out]
    if len(set(ids)) != len(ids):
        fail('event ids repeat')
    return out


def routes():
    out = {}
    for r in rows('routes.csv'):
        if r['mode'] not in MODES:
            fail(f"route {r['key']}: unknown mode {r['mode']}")
        pts = [[float(v) for v in p.split()] for p in r['points'].split(';') if p.strip()]
        if len(pts) < 2 or any(len(p) != 2 for p in pts):
            fail(f"route {r['key']}: bad points")
        out[r['key']] = {'mode': r['mode'], 'pts': pts}
    return out


def flows(pl, ev, rt):
    ids, out = {e['id'] for e in ev}, []
    for n, r in enumerate(rows('flows.csv'), 2):
        where = f'flows.csv line {n}'
        if r['event'] not in ids:
            fail(f"{where}: unknown event {r['event']}")
        legs = r['legs'].split('>')
        bad = [k for k in legs if k not in pl]
        if bad or len(legs) < 2:
            fail(f'{where}: bad legs {r["legs"]}')
        if r['tier'] not in TIERS or r['line'] not in LINES:
            fail(f'{where}: unknown tier or line')
        if r['route'] and r['route'] not in rt:
            fail(f"{where}: unknown route {r['route']}")
        out.append({'event': r['event'], 'legs': legs, 'tier': r['tier'], 'line': r['line'], 'label': r['label'],
                    'tag': r.get('tag', ''), 'route': r['route'], 'ar': arabic(r, ('label', 'tag'), where)})
    return out


def rings(ev):
    # color and dash are optional: the blast's rings take their colors in the page.
    ids, out = {e['id'] for e in ev}, []
    for n, r in enumerate(rows('rings.csv'), 2):
        if r['event'] not in ids:
            fail(f'rings.csv line {n}: unknown event')
        out.append({'event': r['event'], 'm': float(r['radius_m']), 'label': r['label'], 'col': r.get('color', ''),
                    'dash': r.get('dash', '') == '1', 'part': r.get('part', ''), 'ar': arabic(r, ('label',), f'rings.csv line {n}')})
    return out


class Meters:
    # Meters east and north of hangar 12: fine at this scale (a few km).
    def __init__(self, lon, lat):
        self.lon, self.lat, self.kx = lon, lat, M_PER_DEG_LAT * 1.00675 * math.cos(math.radians(lat))

    def xy(self, lon, lat):
        return (lon - self.lon) * self.kx, (lat - self.lat) * M_PER_DEG_LAT

    def dist(self, lon, lat):
        return math.hypot(*self.xy(lon, lat))

    def area(self, ring):
        pts = [self.xy(x, y) for x, y in ring]
        return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:]))) / 2


def inside(pt, ring):
    # Even-odd test: is the point inside the polygon's ring?
    x, y, hit = pt[0], pt[1], False
    for (x1, y1), (x2, y2) in zip(ring, ring[1:]):
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            hit = not hit
    return hit


def zone_of(d, zones):
    # The smallest safety distance a building reaches into (0 = the innermost), or len(zones) when outside all.
    for n, m in enumerate(zones):
        if d <= m:
            return n
    return len(zones)


def zone_stats(m, zones, feet, port):
    """Within each safety distance of hangar 12: buildings (Overture, outside the port's fence), their footprint,
    people (GHS-POP 2020), built-up land outside the fence in 1975 and 2015 (GHS-BUILT-S), and OSM's hospitals and schools."""
    out = [{'m': z, 'buildings': 0, 'foot_ha': 0, 'people': 0, 'built1975_ha': 0, 'built2015_ha': 0, 'hospitals': [], 'schools': []} for z in zones]
    for b in feet:
        for n in range(len(zones)):
            if 0 <= b['z'] <= n:
                out[n]['buildings'] += 1
                out[n]['foot_ha'] += b['a'] / 1e4
    for r in rows('ghsl.csv'):
        lon, lat = float(r['lon']), float(r['lat'])
        if inside((lon, lat), port):
            continue                 # the port's own land and sheds are not the city round it
        d = m.dist(lon, lat)
        key = 'people' if r['what'] == 'pop' else f"built{r['year']}_ha"
        v = float(r['v']) if r['what'] == 'pop' else float(r['v']) / 1e4
        for n, z in enumerate(zones):
            if d <= z:
                out[n][key] += v
    for r in rows('osm_places.csv'):
        lon, lat = float(r['lon']), float(r['lat'])
        d = m.dist(lon, lat)
        if inside((lon, lat), port):
            continue
        hosp = r['kind'] == 'hospital'
        if hosp and any(w in r['name'] for w in NOT_HOSPITALS):
            continue
        item = {'name': r['name'] or r['name_ar'], 'ar': r['name_ar'] or r['name'], 'm': round(d), 'kind': r['kind'], 'lon': lon, 'lat': lat}
        for n, z in enumerate(zones):
            if d <= z:
                out[n]['hospitals' if hosp else 'schools'].append(item)
    for z in out:
        for k in ('hospitals', 'schools'):   # OSM maps some twice (a campus, its faculty): one per name within 300 m
            keep = []
            for i in z[k]:
                at = m.xy(i['lon'], i['lat'])
                twin = any(j['name'] == i['name'] and math.dist(m.xy(j['lon'], j['lat']), at) < 300 for j in keep)
                if not i['name'] or not twin:
                    keep.append(i)
            z[k] = keep
        for k in ('foot_ha', 'people', 'built1975_ha', 'built2015_ha'):
            z[k] = round(z[k], 1) if k != 'people' else round(z[k], -2)
        for k in ('hospitals', 'schools'):
            z[k].sort(key=lambda i: i['m'])
    return out


def incidents(pl):
    """Accidental ammonium nitrate disasters elsewhere, and Barič: a date to the day, month or year."""
    out = []
    for n, r in enumerate(rows('incidents.csv'), 2):
        where = f'incidents.csv line {n}'
        if not re.fullmatch(r'\d{4}(-\d{2}(-\d{2})?)?', r['date']):
            fail(f"{where}: bad date {r['date']}")
        if r['place'] not in pl:
            fail(f"{where}: unknown place {r['place']}")
        if r['what'] not in ('an', 'warned'):
            fail(f"{where}: what must be an or warned")
        i = {'date': r['date'], 'place': r['place'], 'what': r['what'], 'text': r['text'],
             'dead': int(r['dead']) if r['dead'] else None, 'sources': sources(r['sources'], where)}
        i['ar'] = arabic(r, ('text',), where, {'sources': i['sources']})
        out.append(i)
    return sorted(out, key=lambda i: i['date'])


def outline():
    # Crater, silos and port from OpenStreetMap: one ring each.
    f = DATA / 'port_outline.geojson'
    return [{'part': ft['properties']['part'], 'r': ft['geometry']['coordinates'][0]}
            for ft in json.loads(f.read_text(encoding='utf-8'))['features']]


def footprints(m, zones, port):
    """Overture footprints within KEEP_M of hangar 12, flat: outer rings, rounded, each with its zone z (the
    smallest safety distance it reaches into; len(zones) outside them all; -1 inside the port's fence, the
    port's own sheds, never counted) and its area a in square meters."""
    out = []
    for r in rows('overture_port.csv'):
        g = json.loads(r['g'])
        polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        for p in polys:
            d = min(m.dist(x, y) for x, y in p[0])
            if d > KEEP_M:
                continue
            ring = [[round(x, COORD_DP), round(y, COORD_DP)] for x, y in p[0]]
            cx, cy = sum(x for x, _ in p[0][:-1]) / (len(p[0]) - 1), sum(y for _, y in p[0][:-1]) / (len(p[0]) - 1)
            out.append({'r': ring, 'z': -1 if inside((cx, cy), port) else zone_of(d, zones), 'a': round(m.area(p[0]))})
    return out


def narration():
    """The voice-over: each script line and its clip's length, per language (tools/narrate.py makes the clips)."""
    f, df = DATA / 'narration.csv', DATA / 'narration_dur.csv'
    if not f.exists():
        return {}
    dur = {}
    if df.exists():
        for r in csv.DictReader(df.open(newline='', encoding='utf-8')):
            dur[(r['id'], r['lang'])] = float(r['s'])
    out = {}
    for r in csv.DictReader(f.open(newline='', encoding='utf-8')):
        out[r['id']] = {lang: [r[lang], dur.get((r['id'], lang), 0)] for lang in ('en', 'ar') if (ROOT / 'audio' / lang / (r['id'] + '.mp3')).exists()}
    return out


def stamp_scripts():
    """Give each local script in index.html a ?v= of its content's hash: GitHub Pages lets browsers keep a file
    10 minutes, and a new page with an old translation file shows English (Barič, LL-123)."""
    page = ROOT / 'index.html'
    if not page.exists():
        return                       # the tests build a copy of tools/ and data/ only
    html = page.read_text(encoding='utf-8')
    def sub(mt):
        f = ROOT / mt.group(1)
        return mt.group(0) if not f.exists() else f'<script src="{mt.group(1)}?v={hashlib.md5(f.read_bytes()).hexdigest()[:8]}"'
    new = re.sub(r'<script src="([\w./-]+\.js)(?:\?v=\w+)?"', sub, html)
    if new != html:
        page.write_text(new, encoding='utf-8')


def main():
    pl = places()
    ev = events(pl)
    rt = routes()
    fl = flows(pl, ev, rt)
    rg, ol = rings(ev), outline()
    zones = sorted(r['m'] for r in rg if r['event'] == ZONE_EVENT and not r['dash'])
    if not zones:
        fail(f'rings.csv: no safety distances for {ZONE_EVENT}')
    port = next(o['r'] for o in ol if o['part'] == 'port')
    m = Meters(pl[HOME]['lon'], pl[HOME]['lat'])
    fp = footprints(m, zones, port)
    zs = zone_stats(m, zones, fp, port)
    body = json.dumps({'narr': narration(), 'places': pl, 'events': ev, 'flows': fl, 'routes': rt, 'rings': rg, 'incidents': incidents(pl),
                       'buildings': fp, 'zones': zs, 'outline': ol}, ensure_ascii=False, separators=(',', ':'))
    (ROOT / 'data.js').write_text('// Built by tools/build.py from data/. Do not edit.\nwindow.DATA = ' + body + ';\n', encoding='utf-8')
    stamp_scripts()
    print(f'{len(ev)} events, {len(fl)} flows, {len(rt)} routes, {len(fp)} footprints, {len(body)//1024} KB')
    for z in zs:
        print(f"  within {z['m']:.0f} m: {z['buildings']} buildings, {z['foot_ha']} ha, {z['people']:.0f} people, "
              f"built {z['built1975_ha']} ha (1975) {z['built2015_ha']} ha (2015), {len(z['hospitals'])} hospitals, {len(z['schools'])} schools")


if __name__ == '__main__':
    main()
