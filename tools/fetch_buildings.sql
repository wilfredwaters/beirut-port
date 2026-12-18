-- Overture buildings around the Port of Beirut: the port, Karantina, Mar Mikhael, Gemmayzeh, Achrafieh
-- (a box about 3 x 2.6 km centered on hangar 12).
-- Run: duckdb < tools/fetch_buildings.sql   (writes data/overture_port.csv)
LOAD spatial; LOAD httpfs; SET s3_region='us-west-2';
COPY (SELECT id, sources[1].dataset ds, height, num_floors, class, names.primary nm, ST_AsGeoJSON(geometry) g
 FROM read_parquet('s3://overturemaps-us-west-2/release/2026-11-18.0/theme=buildings/type=building/*', hive_partitioning=1)
 WHERE bbox.xmin BETWEEN 35.503 AND 35.536 AND bbox.ymin BETWEEN 33.888 AND 33.912) TO 'data/overture_port.csv' (HEADER);
