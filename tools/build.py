"""Build data.js from the tables in data/.

  python3 tools/build.py

Reads places.csv, events.csv, flows.csv, routes.csv, rings.csv, incidents.csv, overture_port.csv and
port_outline.geojson; checks that every reference resolves, every date parses and every source has a link;
writes data.js. Exits with a message on the first problem, so a bad row never reaches the page.
Arabic text sits in *_ar columns beside the English.
"""
import csv, json, re, sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'

KINDS = {'warning', 'voyage', 'port', 'ruling', 'claim', 'fire', 'blast', 'reach', 'response', 'probe', 'obstruction', 'world'}
PLACE_KINDS = {'site', 'port', 'state', 'court', 'hospital', 'place', 'seaport', 'origin', 'owner', 'heard', 'recorded',
               'home', 'foreign', 'warned'}
TIERS = {'record', 'reported', 'unverified'}
LINES = {'land', 'sea', 'warning', 'reply', 'owner', 'response', 'felt', 'recorded', 'hospital', 'dead', 'justice'}
MODES = {'land', 'sea'}
COORD_DP = 5                 # footprint coordinates: about 1 m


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
    ids, out = {e['id'] for e in ev}, []
    for n, r in enumerate(rows('rings.csv'), 2):
        if r['event'] not in ids:
            fail(f'rings.csv line {n}: unknown event')
        out.append({'event': r['event'], 'm': float(r['radius_m']), 'label': r['label'],
                    'ar': arabic(r, ('label',), f'rings.csv line {n}')})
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


def footprints():
    # Every Overture footprint around the port: outer rings, rounded; height where Overture has one.
    out = []
    for r in rows('overture_port.csv'):
        g = json.loads(r['g'])
        polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        for p in polys:
            ring = [[round(x, COORD_DP), round(y, COORD_DP)] for x, y in p[0]]
            out.append({'r': ring, 'h': float(r['height']) if r['height'] else None})
    return out


def main():
    pl = places()
    ev = events(pl)
    rt = routes()
    fl = flows(pl, ev, rt)
    fp = footprints()
    body = json.dumps({'places': pl, 'events': ev, 'flows': fl, 'routes': rt, 'rings': rings(ev), 'incidents': incidents(pl),
                       'buildings': fp, 'outline': outline()}, ensure_ascii=False, separators=(',', ':'))
    (ROOT / 'data.js').write_text('// Built by tools/build.py from data/. Do not edit.\nwindow.DATA = ' + body + ';\n', encoding='utf-8')
    print(f'{len(ev)} events, {len(fl)} flows, {len(rt)} routes, {len(fp)} footprints, {len(body)//1024} KB')


if __name__ == '__main__':
    main()
