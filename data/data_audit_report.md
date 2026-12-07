# DrainTrace real-data pilot audit

**Audit snapshot:** 2026-12-06 (UTC date recorded by the download metadata)

**Pilot:** Minto Bridge–ITO, Central Delhi
**Pilot bounding box:** WGS 84 interpretation, `(south, west, north, east)` = `(28.6060200883, 77.2088233251, 28.6461621117, 77.2613096749)`. It was built from six named/geocoded reference locations with a 1,000 m context buffer. The original synthetic-study extent and its old OSM cache remain separate.

## Dataset inventory

| Dataset | Source and retrieval | Records / spatial-temporal coverage | Audit result and limitations |
|---|---|---|---|
| OSM pilot map | OpenStreetMap contributors via Overpass API; retrieved 2026-12-06; OSM snapshot `2026-12-06T13:17:20Z` | 3,192 returned and GeoJSON-converted features in the pilot query bounds: 3,184 lines, 7 points, 1 multiline. Includes 3,173 selected road features, 12 mapped waterways and 7 drain manholes. | Actual community mappings, not ground-verified assets. No `ditch`, `pressurised`, `canal`, or `inlet=grate` object was returned by this query; this does not establish absence on the ground. Full way geometries may extend beyond the query rectangle when they intersect it. Attribution: © OpenStreetMap contributors; ODbL. |
| NWIC 2021–2025 resource | Delhi Surface Water Ground Water Department via NWIC; downloaded 2026-12-06 | 838 readings, 6 station names; actual timestamps 2023-06-25 13:30 to 2025-10-08 10:00 | 0 blank source cells and 0 duplicate station/time pairs. This resource's label does not mean observations exist for every year from 2021. |
| NWIC 2026–2030 resource | Same source; downloaded 2026-12-06 | 342 observed readings, 6 station names; actual timestamps 2026-01-01 04:00 to 2026-11-13 10:00 | Only records actually present in the download are used; no future values are assumed. 0 blank source cells and 0 duplicate station/time pairs. |
| Combined rainfall analysis | Two NWIC CSVs above | 1,180 readings; 6 station names; no verified spatial extent | CSV has no station ID, CRS declaration, or coordinate-order rule. Its raw `Latitude` values are around 76–77 and raw `Longitude` values around 28–29. Although swapping the fields produces Delhi-plausible coordinates, that plausibility does not verify axis order, CRS, or station identity. Raw values are preserved and no station coordinates are inferred. There are 6,799 daily-calendar rows, 6,308 days without a reading, and zero fully observed 24-hour days. Hour-slot coverage in each station's first-to-last span is only 0.5226%–1.0432%. Missing readings are unknown, never treated as zero. |
| NWIC station location layer | Coordinate fields supplied by the same rainfall CSVs | 6 station records with unresolved location; no map markers | The source coordinate order/CRS and station identities are not independently confirmed. Raw coordinate fields are shown in a table; validated coordinates and pilot membership remain unknown. No geocoded office address is substituted for a station point. |
| Published waterlogging references | Hindustan Times (2026-08-19) and Times of India (2026-06-25), with coordinates from cited official Delhi PWD record or explicitly identified OSM geocoder results; references collected 2026-12-06 | 5 named Central Delhi place/corridor references; all 5 locator points fall inside the pilot extent | Not an exhaustive or official incident dataset. Coordinates locate a named bridge, nearby gate, road segment or building area; none is represented as an exact incident location. No precise incident dates are available in these rows. Only locations explicitly called repeat hotspots are marked `Yes`; unknown wording stays unknown. |
| Pilot location references | Nominatim/Photon OpenStreetMap geocoding and official Delhi PWD coordinate appendix; geocoded 2026-12-06 | 6 named pilot anchors/references; all are inside the buffered study bbox | Minto Bridge uses a listed PWD site coordinate and keeps the nearby OSM bridge geocoder result for comparison. Other reference points retain geocoder object IDs and uncertainty. They define map context, not incident coordinates. |
| Copernicus DEM GLO-30 | Not acquired | No raster file | No raster CRS, resolution, nodata or overlap checks are claimed. Copernicus Data Space currently documents GLO-30 download access and eligibility; see README's acquisition guide. |
| ESA WorldCover 10 m 2021 | Not acquired | No raster file | No raster CRS, resolution, nodata or overlap checks are claimed. ESA provides public 2021 v200 COG tiles; see README's acquisition guide. |

## Spatial and integrity checks

- The pilot bounding box covers all six reference points used to define it.
- All five published waterlogging locator points fall inside the pilot extent; their uncertainty remains visible in the CSV and map popups.
- All 3,192 OSM features came from a successful Overpass request for the stored pilot bounding box. Line geometries are retained as returned and can extend outside the rectangle when a mapped object crosses it.
- No rainfall station point is currently verified, so no station markers are plotted. The station map keeps a Delhi-centered view and shows unresolved source values in a table rather than deriving or substituting points.
- No raster datasets are silently substituted, and the real-data view does not load the synthetic candidate/report CSVs or calculate synthetic scores.
- The scoring engine and original three synthetic demonstration CSVs were not changed for this integration.

## Files to inspect

- `osm_metadata_central_delhi_pilot.json` — Overpass source, retrieval time, OSM snapshot, bbox and counts.
- `rainfall_metadata.json` — both source URLs, actual periods, missingness, station and coordinate caveats.
- `waterlogging_metadata.json` and `waterlogging_evidence.csv` — reporting sources and per-place geocoding uncertainty.
- `pilot_locations_metadata.json` and `pilot_study_locations.geojson` — study-area geocoding and original names.
- `study_area_metadata.json` — current pilot and preserved original extent.

## Source links

- [NWIC Delhi hourly rainfall telemetry](https://nwdp.nwic.gov.in/dataset/rainfall-telemetry-hourly-delhi-surface-water-groundwater-department)
- [Hindustan Times repeat waterlogging locations](https://www.hindustantimes.com/cities/delhi-news/21-delhi-spots-emerge-as-repeat-waterlogging-trouble-zones-traffic-police-101787105799479.html)
- [Times of India Minto Bridge and other underpasses](https://timesofindia.indiatimes.com/city/delhi/minto-bridge-168-more-underpasses-declared-prone-to-waterlogging/articleshow/131976209.cms)
- [Delhi PWD appendix VII](https://ifc.delhi.gov.in/sites/default/files/inline-files/appendix_vii.pdf#page=1)
- [OpenStreetMap copyright and attribution](https://www.openstreetmap.org/copyright)
- [Copernicus DEM access documentation](https://documentation.dataspace.copernicus.eu/Data/Others/CCM.html)
- [ESA WorldCover data access](https://esa-worldcover.org/en/data-access)

This report describes the local data snapshot. Re-running **Refresh OSM data** changes the OSM cache and its metadata; review this report against the refreshed cache before sharing a later snapshot.
