\set ON_ERROR_STOP on
BEGIN;
CREATE SCHEMA IF NOT EXISTS outreach_osm;
COMMENT ON SCHEMA outreach_osm IS '© OpenStreetMap contributors • ODbL 1.0 https://www.openstreetmap.org/copyright • Geofabrik Morocco';
CREATE TABLE IF NOT EXISTS outreach_osm.city (label text, lat float8, lon float8, kind text);
CREATE TABLE IF NOT EXISTS outreach_osm.poi (ref text primary key, label text, category text, city text, lat float8, lon float8, website text, phone text, email text);
TRUNCATE outreach_osm.poi,outreach_osm.city;
\copy outreach_osm.city FROM '/tmp/cities.csv' CSV
\copy outreach_osm.poi FROM '/tmp/poi.csv' CSV
CREATE INDEX IF NOT EXISTS osm_coords ON outreach_osm.poi(lat,lon);
ANALYZE outreach_osm.poi;
COMMIT;
