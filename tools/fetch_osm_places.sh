#!/bin/sh
# OpenStreetMap hospitals, schools, nurseries and universities within about 2.4 km of hangar 12 (Overpass API),
# as points (ways and relations by their center). Writes data/osm_places.csv: osm,kind,name,name_ar,lon,lat.
# Run: sh tools/fetch_osm_places.sh
set -e
TMP=$(mktemp)
cd "$(dirname "$0")/.."
Q='[out:json][timeout:60];(nwr["amenity"~"^(hospital|school|kindergarten|university|college)$"](33.8792,35.4925,33.9238,35.5458););out center tags;'
curl -s -A 'esj-map-builder/1.0' --data-urlencode "data=$Q" https://overpass-api.de/api/interpreter > $TMP
python3 - "$TMP" <<'PY'
import csv, json, sys
d = json.load(open(sys.argv[1]))
with open('data/osm_places.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['osm', 'kind', 'name', 'name_ar', 'lon', 'lat'])
    for e in d['elements']:
        c = e.get('center', e)
        t = e.get('tags', {})
        w.writerow([e['type'][0] + str(e['id']), t['amenity'], t.get('name:en') or t.get('name', ''), t.get('name:ar', ''), round(c['lon'], 6), round(c['lat'], 6)])
print(len(d['elements']))
PY
rm $TMP
