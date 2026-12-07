# Data catalog

This catalog describes the checked-in `data/` directory as inspected on 2026-12-07. Counts refer to the files in this repository snapshot, not live source totals. Coordinate order in GeoJSON is longitude, latitude (WGS 84 / EPSG:4326 where stated). “Not recorded” means local metadata does not establish the value; it is not an assumption.

## Synthetic demonstration inputs

| Filename | Source, format, schema and count | Coverage, provenance and limitations |
|---|---|---|
| `demo_hotspots.csv` | Local synthetic example; CSV, 6 records. Columns: `site_id, site_name, lat, lon, runoff_convergence, waterlogging_evidence, drainage_gap, population_exposure, evidence_confidence, report_count, inspection_note`. | No real temporal coverage. Coordinates/values are demonstration inputs and not verified observations. No external license applies; label synthetic. |
| `demo_drainage_segments.csv` | Local synthetic example; CSV, 6 records. `segment_name,start_lat,start_lon,end_lat,end_lon,status`. | Synthetic line endpoints/status; not a mapped infrastructure inventory. No external license applies. |
| `demo_reports.csv` | Local synthetic example; CSV, 6 records. `report_id,lat,lon,report_type`. | Synthetic points/reports; not observed incidents. No external license applies. |

## OpenStreetMap and pilot geography

| Filename | Source, format, schema and count | Coverage, retrieval, CRS, limitations and attribution |
|---|---|---|
| `osm_features.geojson` | Overpass API (`https://lz4.overpass-api.de/api/interpreter`); GeoJSON FeatureCollection, 13 features: 7 points and 6 lines. Properties preserve OSM tags/identifiers. | Older/original study extent: south 28.5992, west 77.1955, north 28.641, east 77.246. Snapshot noted 2026-12-06 07:26:19Z; retrieval 2026-12-06 07:28:37Z. WGS84 lon/lat. Community mapping is incomplete and does not verify underground assets or condition. ODbL 1.0; attribute © OpenStreetMap contributors. Metadata: `osm_metadata.json`. |
| `osm_features_central_delhi_pilot.geojson` | Overpass API; 3,192 features: 3,184 LineString, 1 MultiLineString, 7 Point. Included mapped classes: 1,596 service roads, 703 residential, 521 secondary, 122 tertiary, 83 pedestrian, 80 living street, 29 trunk, 26 unclassified, 13 primary; 7 drain manholes, 5 drains, 5 streams, 2 rivers. | Bbox S 28.60602008825009, W 77.20882332507647, N 28.64616211174991, E 77.26130967492352. Snapshot 2026-12-06T19:40:19Z; retrieval 2026-12-06T19:41:45Z. WGS84 lon/lat. No mapped ditch, pressurised pipe, canal, or grated inlet is in this response; this is not evidence of on-ground absence. ODbL 1.0; © OpenStreetMap contributors. Metadata: `osm_metadata_central_delhi_pilot.json`. |
| `pilot_study_locations.geojson` | Six geocoded pilot reference points; GeoJSON Points, with names, reference type, source/OSM identifiers and uncertainty details. | Central Delhi Minto Bridge–ITO pilot. Geocoded 2026-12-06; WGS84 lon/lat. Includes a PWD-published Minto reference and OSM-geocoder references. These are study anchors or approximate report locators, not exact incident points. OSM-derived items require © OpenStreetMap contributors / ODbL; PWD source licensing is not stated. Metadata: `pilot_locations_metadata.json`, `study_area_metadata.json`. |
| `pilot_locations_metadata.json` | JSON provenance for the six pilot points; records source/geocoder, retrieval date, CRS and limitations. | 6 references; geocoded 2026-12-06. Minto is a PWD site reference, not an incident coordinate. Other matches can be a station node, representative road point, or building centroid. No universal accuracy radius is claimed. OSM-derived geocoding: ODbL / © OpenStreetMap contributors. |
| `study_area_metadata.json` | JSON study-area definition and source metadata. | Pilot bbox is based on selected geocoded references and a 1,000 m buffer; original demo extent is retained for inspection. WGS 84 / EPSG:4326. Retrieval date inherited from pilot geocoding metadata (2026-12-06). Bbox is an analysis boundary, not a jurisdictional boundary. |
| `osm_metadata.json` | JSON source, retrieval, query bbox and feature count for `osm_features.geojson`. | See matching GeoJSON row. OSM/Overpass; retrieved 2026-12-06. ODbL / © OpenStreetMap contributors. |
| `osm_metadata_central_delhi_pilot.json` | JSON source, retrieval, query bbox and feature count for pilot OSM GeoJSON. | See matching GeoJSON row. OSM/Overpass; retrieved 2026-12-06. ODbL / © OpenStreetMap contributors. |

## Rainfall telemetry and derivatives

Source: National Water Data Portal (NWIC), Delhi Surface Water & Groundwater Department resource, [Rainfall Telemetry Hourly Delhi](https://nwdp.nwic.gov.in/dataset/rainfall-telemetry-hourly-delhi-surface-water-groundwater-department). Local metadata says downloaded 2026-12-06 and portal last updated 2026-12-04T00:31Z. The live resource page identifies the license as “Other (Open)”, but the exact terms need clarification. The resource uses field labels `Latitude` and `Longitude`; no CRS or explicit coordinate-order convention was found. Source time zone is also unspecified.

| Filename | Format/schema/count | Coverage, missingness, CRS and limitations |
|---|---|---|
| `rainfall_telemetry_2021_2025.csv` | Raw CSV, 838 rows, 20 columns: `SlNo, Station, Agency, State LGD Code, State, District LGD Code, District, Tehsil, Block, Village, River, Basin, Tributary, Subtributary, SubSubtributary, Local River, Latitude, Longitude, Data Acquisition Time, Telemetry Hourly Rainfall (mm)`. | Six station names; actual parsed times 2023-06-25 13:30 to 2025-10-08 10:00 (local-naive source strings). 0 null cells and 0 duplicate station/timestamps in inspected file. Resource label does not mean observations cover all of 2021–2025. Rainfall 0.1–47 mm. CRS/time zone/license not fully specified. The source field labels are preserved; axis order is not inferred.
| `rainfall_telemetry_2026_2030.csv` | Raw CSV, same 20-column schema, 342 rows. | Six stations; actual records 2026-01-01 04:00 to 2026-11-13 10:00, not a complete 2026–2030 forecast. 0 null cells / duplicate station-times; rainfall 0.5–40.5 mm. Same CRS, time zone, licensing, and coordinate-order limitations.
| `rainfall_observations.csv` | Normalized/combined CSV, 1,180 rows, columns: `source_file,resource_period,source_row_number,station_name,agency,source_latitude_column,source_longitude_column,latitude,longitude,timestamp_local_naive,rainfall_mm`. | Combined observed times 2023-06-25 13:30 to 2026-11-13 10:00; six stations. Source coordinate fields are preserved. `latitude` and `longitude` are empty because no axis/CRS interpretation has been verified; no spatial extent is claimed. Rainfall/time processing is unchanged.
| `rainfall_daily_summary.csv` | Derived CSV, 6,799 rows. `station_name,date,observed_rainfall_sum_mm,received_records,unique_hour_slots,expected_hour_slots,hour_slot_coverage_percent,daily_total_is_complete`. | Derived from normalized observations; 6,308 missing rainfall sums where no observation exists; 0 days marked complete. Missing is not zero rainfall. Local-naive dates; source timestamp timezone unspecified. |
| `rainfall_event_clusters.csv` | Derived CSV, 509 clusters. `station_name,event_number_within_station,event_start_local_naive,event_end_local_naive,observed_rainfall_sum_mm,maximum_reported_reading_mm,positive_readings,event_rule`. | Derived clusters split by a gap greater than 6 hours; recorded zero readings also separate clusters. These are analytical wet-reading groups, not official storm/event declarations. Same temporal/coordinate uncertainty as source. |
| `rainfall_stations.geojson` | GeoJSON FeatureCollection with 6 station features and null geometries. Properties include raw source Latitude/Longitude values, unresolved status/note, observation count, first/last timestamps, and absent station ID. | No station geometry is currently verified or plotted. Null geometry prevents raw coordinate values from being misread as map points; no CRS is assigned. The source CSVs have no station-ID field.
| `rainfall_metadata.json` | JSON provenance, schema/processing notes, temporal coverage and quality summary for prepared rainfall files. | Downloaded 2026-12-06; local portal update snapshot 2026-12-04T00:31Z. Combined 1,180 observations. Live resource page says license “Other (Open)”; exact terms unclear. Source timezone, CRS, and coordinate order remain unconfirmed. Sparse coverage: per-station hourly-slot coverage over each first-to-last span is about 0.5226–1.0432%; no complete 24-hour days in derived output. Zero verified station locations.

## Reported waterlogging evidence

Sources are the articles [Hindustan Times, repeat trouble zones](https://www.hindustantimes.com/cities/delhi-news/21-delhi-spots-emerge-as-repeat-waterlogging-trouble-zones-traffic-police-101787105799479.html), published 2026-08-19 as recorded locally, and [Times of India, Minto and underpasses](https://timesofindia.indiatimes.com/city/delhi/minto-bridge-168-more-underpasses-declared-prone-to-waterlogging/articleshow/131976209.cms), published 2026-06-25 as recorded locally. These are public reports, not a complete official incident dataset. Geocoding/provenance collected 2026-12-06. Article copyright/reuse terms are not recorded; attribute the source and follow its terms.

| Filename | Format/schema/count | Position/period/limitations |
|---|---|---|
| `waterlogging_evidence.csv` | CSV, 5 rows. `location_id,location_name,latitude,longitude,geocoding_accuracy_uncertainty,reported_period,source_url,source_published_date,repeat_hotspot_status,reported_context,data_provenance,geocoding_service,geocoding_result,geocoder_osm_reference,incident_date_available`. No missing fields in inspected file. | Minto Bridge underpass (28.637179, 77.222333): official PWD site point; no accuracy radius, not incident point. Janpath–Tolstoy (28.6265764, 77.2190574): nearby Metro Gate 2 node, not junction event point. Purana Quila–C-Hexagon (28.6150032, 77.2360171): representative OSM road segment point. Near Secretariat (28.6298547, 77.2510756) and IG Indoor Stadium gates 6–22 (28.6311624, 77.2495544): building centroids used for “near”/gate corridor reports. Reported periods vary by row and are stated in the file; no row has an exact incident date. Repeat hotspot only marked yes where a cited report explicitly calls the site repeat. Coordinates approximate/provisional references, not exact incident locations. WGS84 interpretation; source reporting/geocoding uncertainty applies. |
| `waterlogging_metadata.json` | JSON provenance, count, CRS interpretation, extent and limitations. | 5 reported references. Describes data source/geocoding and warns no precise event dates/coordinates. WGS84 interpretation; approximate locations. Source terms not recorded. |

## Audit report

`data/data_audit_report.md` is a human-readable snapshot/report, not an independent dataset. It records status and limitations of files above. Treat file-level metadata and the source files as the evidence of record.

## Coordinate confidence labels

- **Mapped feature:** OSM community mapping; real database feature, but not ground-verified and not proof of underground/operational infrastructure.
- **Unresolved station position:** NWIC raw `Latitude` and `Longitude` values are retained as supplied. No plotting or axis reordering occurs without authoritative CRS/order and station confirmation.
- **Approximate reported reference:** Geocoder or official site landmark used to locate a news description; not an incident coordinate.
- **Synthetic demonstration:** example records only; never evidence about Delhi.

No Copernicus DEM GLO-30 or ESA WorldCover raster is currently present. No labels or model-training dataset are present.
