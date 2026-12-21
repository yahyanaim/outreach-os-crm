#!/bin/sh
set -eu
: "${STACK_DIR:?Set the absolute path to your verified Compose project}"
: "${OSM_DIR:?Set the absolute path containing the two generated CSV files}"
here=$(cd "$(dirname "$0")" && pwd)
cd "$STACK_DIR"
for f in poi cities; do
 test -s "$OSM_DIR/$f.csv"
 docker compose cp "$OSM_DIR/$f.csv" "postgres:/tmp/$f.csv"
done
docker compose exec -T postgres psql -X -U outreach -d outreach < "$here/install.sql"
