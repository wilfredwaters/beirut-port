# Provenance

Where every input came from, how the output was made, and how to check it. Written 18 Dec 2026.

## Inputs

| File | What | Made or retrieved | SHA-256 |
|---|---|---|---|
| `data/events.csv` | 41 steps, July 2013 – December 2026, English and Arabic, each with its sources (title and link) and media. Written from the sources linked in it, read 17–18 Dec 2026. Arabic translation by the author of the map, not a professional translator | 18 Dec 2026 | `925cc3d823517aef5d03dc5526bcfb88d60be89fb72d3f13d48c25bfcec73cba` |
| `data/flows.csv` | 62 lines: places, evidence tier, meaning, label and tag, English and Arabic | 18 Dec 2026 | `0c6706c317c7371dc591c3c3313f99c498a533ccf0b5036f8381921afeaed728` |
| `data/places.csv` | 75 places. Countries marked by their capitals; offices with no reliable location placed in central Beirut, approximately (see the note column) | 18 Dec 2026 | `51b90f829dc124787a69ce4e32f6d9c00abdba061b835df1a1ce9836cdbb0054` |
| `data/routes.csv` | 5 routes drawn by hand along Georgia's railway and the sea lanes; the ports are on the record, the paths between them are not | 18 Dec 2026 | `98e1083b17ab67b0a1da81412dbeb4c423797041bca92aa5bcdf379ab1785676` |
| `data/rings.csv` | 4 rings: crater, Saint George Hospital (1 km), homes damaged (10 km), Forensic Architecture's 1,750 m safety distance | 18 Dec 2026 | `52eff4220ad01c55cccb0004349e2d79bdc0aadbda0e2d0a02847996f9fbd49d` |
| `data/incidents.csv` | 18 accidental ammonium nitrate explosions with 10 or more dead, from Wikipedia's list (bombings left out), and Barič 2026 | 18 Dec 2026 | `45ef6c0fa330a721682577108191397c85c75154ed69374e428b807109fcb945` |
| `data/overture_port.csv` | Overture Maps buildings, release `2026-11-18.0`, box 35.503–35.536 E, 33.888–33.912 N | 18 Dec 2026 | `bf221110d330996c45530dd30b4c81e1adf3fa26a634468cc6c8e5124c185954` |
| `data/port_outline.geojson` | OpenStreetMap via Overpass: crater (way 834164990), grain silos (way 1246767717), port (relation 12927915), © OpenStreetMap contributors, ODbL | 18 Dec 2026 | `6bf41f8bff7c72cdb70003846735d5eb8fa0a19834a1ae11551ead7f979329f2` |

Pictures are linked from Wikimedia Commons, not copied: the Rhosus (HJP11, Frank Behrends; CC BY-SA 4.0), its
bill of lading (public domain), the USGS intensity map and NASA ARIA's damage map (public domain, US government),
the port after the blast (Anchal Vohra; public domain) and the first anniversary (Hassan Bahsoun; CC BY 4.0).
Credits are under each picture. Videos are YouTube embeds without cookies, from the publishers named under each;
none plays on its own. No press photographs are copied.

## Sources that could not be read or confirmed

- The CTBTO conference posters (Vergoz et al., Matos et al.) returned HTTP 520 on 18 Dec 2026; they were read
  earlier the same session. Links kept.
- Reuters, AP, Arab News, Al Arabiya, JURIST, UNHCR and The Guardian refuse automated link checks (401/403);
  the pages open in a browser.
- The Washington Post's copy of AP's interview with the captain is paywalled; AP's text is linked through KSL.
- Copernicus EMS vector damage data needs a login; the activation pages (EMSR452, EMSN081) are linked instead.
- NASA ARIA's damage raster is not draped on the map; NASA's public-domain image of it is shown in the step.

## Steps

```
duckdb < tools/fetch_buildings.sql      # data/overture_port.csv (DuckDB)
python3 tools/build.py                   # data.js, with checks on places, dates, routes, tiers, links and Arabic
python3 tests/test_build.py              # the build refuses bad rows
```

Run on macOS with Python 3.13. The page loads CesiumJS 1.148.1 from jsDelivr with integrity hashes.

## Output

| File | SHA-256 at this writing |
|---|---|
| `data.js` | `6d0e371aafe78a6bdcbfc517097bc82911dcff09747e023187e559cef713a892` |
