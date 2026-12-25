# Provenance

Where every input came from, how the output was made, and how to check it. Written 18 Dec 2026; safety distances, counts and narration added 25 Dec 2026.

## Inputs

| File | What | Made or retrieved | SHA-256 |
|---|---|---|---|
| `data/events.csv` | 43 steps, July 2013 – December 2026, English and Arabic, each with its sources (title and link) and media. Written from the sources linked in it, read 17–18 and 25 Dec 2026. Arabic translation by the author of the map, not a professional translator | 25 Dec 2026 | `a96da4037a2f5477d9c72eab3c25e5dec5428fed2db94d93e38021812fc74be3` |
| `data/flows.csv` | 62 lines: places, evidence tier, meaning, label and tag, English and Arabic | 18 Dec 2026 | `0c6706c317c7371dc591c3c3313f99c498a533ccf0b5036f8381921afeaed728` |
| `data/places.csv` | 75 places. Countries marked by their capitals; offices with no reliable location placed in central Beirut, approximately (see the note column) | 18 Dec 2026 | `51b90f829dc124787a69ce4e32f6d9c00abdba061b835df1a1ce9836cdbb0054` |
| `data/routes.csv` | 5 routes drawn by hand along Georgia's railway and the sea lanes; the ports are on the record, the paths between them are not | 18 Dec 2026 | `98e1083b17ab67b0a1da81412dbeb4c423797041bca92aa5bcdf379ab1785676` |
| `data/rings.csv` | 8 rings: crater, Saint George Hospital (1 km), homes damaged (10 km), Forensic Architecture's 1,750 m; the safety distances (890 m, 1,700 m, 2,292 m) and the nearest home (480 m), as Human Rights Watch (3 Aug 2021) and ASCE Civil Engineering (Nov 2020) report them | 25 Dec 2026 | `62e30fc23ad4034d3ab362c290cff3a081f4addac81fb32d01a9aae84c48e6bd` |
| `data/incidents.csv` | 18 accidental ammonium nitrate explosions with 10 or more dead, from Wikipedia's list (bombings left out), and Barič 2026 | 18 Dec 2026 | `45ef6c0fa330a721682577108191397c85c75154ed69374e428b807109fcb945` |
| `data/overture_port.csv` | Overture Maps buildings, release `2026-11-18.0`, box 35.4925–35.5458 E, 33.8792–33.9238 N (`tools/fetch_buildings.sql`); the page keeps those within 2,400 m of hangar 12 | 25 Dec 2026 | `7114ae73d40e79b31ef93effff0bbf7de1f635a16c5b5868b1599019b1c8fa81` |
| `data/port_outline.geojson` | OpenStreetMap via Overpass: crater (way 834164990), grain silos (way 1246767717), port (relation 12927915), © OpenStreetMap contributors, ODbL | 18 Dec 2026 | `6bf41f8bff7c72cdb70003846735d5eb8fa0a19834a1ae11551ead7f979329f2` |
| `data/ghsl.csv` | GHSL R2023A (European Commission JRC, CC BY 4.0), 100 m Mollweide cells round hangar 12, read from the AWS bucket `jrc-ghsl` (`tools/fetch_ghsl.sh`): GHS-POP 2020 people, GHS-BUILT-S 1975 and 2015 built-up square meters; cell centers turned to longitude and latitude with GDAL | 25 Dec 2026 | `96d3b5f206356297665c14bbd58b060dd2bdeb2fe3ced2289c7c91adb34f5f84` |
| `data/osm_places.csv` | OpenStreetMap via Overpass (`tools/fetch_osm_places.sh`): amenity hospital, school, kindergarten, university, college, same box as the buildings, © OpenStreetMap contributors, ODbL | 25 Dec 2026 | `95629c3a298659de46412e1a831409498c7c58735c02a69c4e574388f28de04f` |
| `data/narration.csv` | The narration script, one line a step (two steps in parts), English and Arabic, written from events.csv; voiced by `tools/narrate.py` with macOS voices Ava (Premium) and Majed into `audio/en`, `audio/ar` (lame, mono 48 kbps); clip lengths in `data/narration_dur.csv` | 25 Dec 2026 | `9dc96af59faafb3ff7d7559b3b2685e303180483d4151024dc6483daa780ef8e` |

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
- The safety distances' own rule texts (Western Australia's code, DESR 6055.09, the UK HSE and MoD rules, AMAT's
  estimate) were not read: the distances are as Human Rights Watch's report and the ASCE article state them.
  Forensic Architecture's investigation page did not render for an automated reader on 25 Dec 2026.
- No Lebanese rule on the distance of explosives stores from homes was found; Human Rights Watch cites none.

## How the counts were made (tools/build.py, zone_stats)

- Distances are measured on a local plane from hangar 12 (33.90148 N, 35.51911 E, OpenStreetMap's crater).
- A building is in the smallest circle that any vertex of its footprint reaches. Buildings whose center lies inside
  OpenStreetMap's port outline are the port's own and are not counted. 2026 footprints stand in for 2020's.
- People: GHS-POP 2020 cells whose centers lie inside a circle (not split at the edge), rounded to the hundred.
- Built-up land: GHS-BUILT-S cells the same way, outside the port outline.
- Hospitals and schools: OSM points (ways by their centers) inside a circle and outside the port; the Red Cross
  center at Gemmayzeh, tagged a hospital, is left out; a name repeated within 300 m is counted once.

## Steps

```
duckdb < tools/fetch_buildings.sql      # data/overture_port.csv (DuckDB)
sh tools/fetch_ghsl.sh                   # data/ghsl.csv (GDAL)
sh tools/fetch_osm_places.sh             # data/osm_places.csv (Overpass)
python3 tools/narrate.py                 # audio/en, audio/ar, data/narration_dur.csv (macOS say, lame)
python3 tools/build.py                   # data.js, with checks on places, dates, routes, tiers, links and Arabic
python3 tests/test_build.py              # the build refuses bad rows
```

Run on macOS with Python 3.13. The page loads CesiumJS 1.148.1 from jsDelivr with integrity hashes.

## The stack of warnings (index.html, WARNS and LETTERS)

- Eleven warnings from Lebanese officials, one per story step (Nehme Brax's of 24 October 2014 rides the hangar step). Each clock runs from its date to the blast, 4 August 2020; added together, 35.9 years.
- Customs' letters to the judge of urgent matters follow Human Rights Watch's Annex 1 chronology (read from the PDF, 2026-12-25): 5 Dec 2014, 5 Jun 2015 (reported; not in the judge's ledger), 30 Jun 2015, 20 May 2016, 13 Oct 2016, 19 Jul 2017, 28 Dec 2017. Step titles now say "of 7". Wikipedia's six dates differ; both are given in the letter 5 step.
- Offices under each warning: the sender's and recipients' places within 2,292 m of hangar 12, by straight-line distance from places.csv.
- The blast step plays a 9-second vertical street video of the blast with its sound (YouTube Short NvFIheTzak0, uploaded by Youssef Kawtharani, who says he filmed it; embedding allowed) at the top of the right panel, so the map stays clear. Its fireball starts about 4.1 s in (YouTube's frame sheet, 100 frames over 9 s); the map's detonation is timed to it, allowing 1.3 s for the player to start. The narration waits for the video to end.
- The end box: five large points and Barič, Serbia (December 2026) as another long-warned plant, with a link to that app. Barič's facts are from its own app: storage space reported inadequate by the plant since 2014; explosive over the permitted quantity per inspectors in 2025; at least 20 dead.

## The damage map (media/nasa-dpm.png)

- Source: NASA PIA23692, damage proxy map by NASA-JPL/Caltech ARIA and the Earth Observatory of Singapore from Copernicus Sentinel-1 radar (public domain; downloaded 2026-12-25 from assets.science.nasa.gov). NASA publishes no coordinates for it; the ARIA data links are dead.
- Placed by the picture's own grid: it is drawn in plain lat/lon, ticks every 0.1 degree at 487.6 px. The red box on the main map gives the close-up inset's bounds: 35.492299–35.552226 E, 33.880835–33.918431 N. The inset's 1 km bar (327 px) matches its width in longitude to within 1%.
- Only the damage colors (yellow to dark red) are kept; the inset's Google basemap is dropped. Error about one 30 m pixel. Shown only at the space step; the footprints hide there so it reads.

## Output

| File | SHA-256 at this writing |
|---|---|
| `data.js` | `9da30491aacc6fb7e3673c107a00ae60dfc53401795dc0fc9da5a9e9df81cbde` |
