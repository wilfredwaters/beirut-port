#!/bin/sh
# GHSL people per 100 m cell (GHS-POP R2023A, JRC, CC BY 4.0) and built-up surface (GHS-BUILT-S R2023A), Mollweide
# (ESRI:54009), read straight from the cloud-optimized GeoTIFFs on AWS (jrc-ghsl bucket): only an 8 km box round
# hangar 12. Population for 2020 (the blast's year); built-up surface for 1975 and 2015, to show the city stood
# round the port long before the cargo came. Cell centers are turned into longitude and latitude here.
# Writes data/ghsl.csv: what,year,lon,lat,v   (people, or square meters of building; empty cells left out).
# Run: sh tools/fetch_ghsl.sh
set -e
cd "$(dirname "$0")/.."
BOX="3167400 4101000 3175400 4093000"   # ulx uly lrx lry: about 4 km round hangar 12 (3171428, 4096991)
OUT=data/ghsl.csv
TMP=$(mktemp -d)
echo "what,year,lon,lat,v" > $OUT
get(){   # what year url
  gdal_translate -q -projwin $BOX -of XYZ "/vsicurl/$3" /vsistdout/ | awk '$3 > 0' > $TMP/xyz
  awk '{print $1, $2}' $TMP/xyz | gdaltransform -s_srs ESRI:54009 -t_srs EPSG:4326 -output_xy > $TMP/ll
  paste -d' ' $TMP/ll $TMP/xyz | awk -v w=$1 -v y=$2 '{ printf "%s,%s,%.6f,%.6f,%.1f\n", w, y, $1, $2, $5 }' >> $OUT
}
S3=https://jrc-ghsl.s3.eu-central-1.amazonaws.com
get pop 2020 $S3/ghs-pop/r2023a/54009/100m/2020/GHS_POP_E2020_GLOBE_R2023A_54009_100_V1_0.tif
for Y in 1975 2015; do
  get built $Y $S3/ghs-built-s/r2023a/54009/100m/$Y/GHS_BUILT_S_E${Y}_GLOBE_R2023A_54009_100_V1_0.tif
done
rm -r $TMP
wc -l $OUT
