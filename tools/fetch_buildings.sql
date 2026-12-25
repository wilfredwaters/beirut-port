-- Overture buildings within about 2.4 km of hangar 12: the port, Karantina, Mar Mikhael, Gemmayzeh, Achrafieh,
-- Bourj Hammoud (a box about 5 x 5 km centered on hangar 12, wide enough for the 2,292 m AMAT distance).
-- Run: duckdb < tools/fetch_buildings.sql   (writes data/overture_port.csv)
LOAD spatial; LOAD httpfs; SET s3_region='us-west-2';
COPY (SELECT id, sources[1].dataset ds, height, num_floors, class, names.primary nm, ST_AsGeoJSON(geometry) g
 FROM read_parquet('s3://overturemaps-us-west-2/release/2026-11-18.0/theme=buildings/type=building/*', hive_partitioning=1)
 WHERE bbox.xmin BETWEEN 35.4925 AND 35.5458 AND bbox.ymin BETWEEN 33.8792 AND 33.9238) TO 'data/overture_port.csv' (HEADER);
