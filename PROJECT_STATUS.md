# DrainTrace project status

**Baseline date:** 2026-12-07

**Project version:** v0.3-real-data-pilot
**Purpose:** Record the current, tested application state before v1.0 development begins.

## 1. Current architecture

- `app.py` is the Streamlit entry point. It selects either the default real-data pilot or the explicitly labelled synthetic demonstration mode and builds the Folium maps.
- `draintrace_engine.py` holds the original weighted priority calculation, risk bands and what-if calculation. It is unchanged in this baseline.
- `osm_data.py` builds Overpass queries, converts OSM response geometries to GeoJSON, and reads/writes locally cached results and metadata.
- `rainfall_data.py` validates the downloaded NWIC CSV schema and produces normalized observations, daily summaries, observed-reading clusters, station GeoJSON and metadata. It is a data preparation module, not called on each dashboard rerun.
- `data/` contains the source snapshots, derived tables, geometry and provenance metadata used by the app and audit.
- `tests/` contains scoring, OSM, rainfall and real-data spatial audit tests.

### Python source files

Application/source modules: `app.py`, `draintrace_engine.py`, `osm_data.py`, `rainfall_data.py`.

Test modules: `tests/test_draintrace_engine.py`, `tests/test_osm_data.py`, `tests/test_rainfall_data.py`, `tests/test_real_data_audit.py`.

## 2. Implemented features

### Real-data pilot (default mode)

- Minto Bridge–ITO, Central Delhi study extent derived from six sourced/geocoded place references with a 1,000 m context buffer; the original demo extent remains selectable.
- Folium map with an explicit OpenStreetMap tile URL, visible contributor attribution, mapped drainage, waterways, access points and road layers, approximate published waterlogging references, and geocoded study-area references.
- Separate rainfall analysis, Delhi-wide rainfall station map and data-audit tabs.
- OSM cache reuse on normal reruns and a manual refresh button. Empty or failed downloads are reported without synthetic substitution.
- Source, retrieval date, bounding box, time/spatial coverage and data limitations are exposed in metadata/audit views.

### Synthetic demonstration mode (opt-in)

- Existing candidate map, synthetic corridor and report overlays, weighted priority queue, score-contribution chart and what-if intervention control.
- Synthetic records are labelled and do not load in the default real-data pilot.

## 3. Real datasets currently available

- **OpenStreetMap via Overpass:** `data/osm_features_central_delhi_pilot.geojson` and metadata record 3,192 converted features for the Central Delhi pilot extent; retrieved 2026-12-06, OSM snapshot `2026-12-06T19:40:19Z`. This includes mapped roads and community-mapped drainage/waterway objects. See `data/osm_metadata_central_delhi_pilot.json` for the query bounds and counts. The earlier study-area cache is also present as `data/osm_features.geojson` and `data/osm_metadata.json`.
- **NWIC rainfall telemetry:** raw files `data/rainfall_telemetry_2021_2025.csv` (838 rows) and `data/rainfall_telemetry_2026_2030.csv` (342 observed rows), plus normalized outputs and metadata. There are 1,180 observations from six station names, spanning 2023-06-25 through 2026-11-13. `data/rainfall_metadata.json` records resource URLs, schema, temporal/spatial coverage, gaps and coordinate caveats.
- **Publicly reported waterlogging references:** five named Central Delhi locations in `data/waterlogging_evidence.csv`, with source URLs, reported periods, repeat-hotspot wording and location uncertainty. `data/waterlogging_metadata.json` documents the curated scope and limitations.
- **Pilot place references:** six sourced/geocoded reference features in `data/pilot_study_locations.geojson`, with metadata in `data/pilot_locations_metadata.json` and study-area bounds in `data/study_area_metadata.json`.
- The consolidated snapshot assessment is `data/data_audit_report.md`.

These files retain provenance and are suitable to track in Git: they are public/source-attributed snapshots or derived files required to reproduce and audit the current app. The pilot OSM GeoJSON is about 4.6 MB. No private dataset or credential file was found in the project inventory.

## 4. Synthetic datasets

The following CSVs remain synthetic demonstration data and are used only by the opt-in mode:

- `data/demo_hotspots.csv` — six illustrative inspection candidates and scoring inputs.
- `data/demo_drainage_segments.csv` — six illustrative drainage corridor segments.
- `data/demo_reports.csv` — six illustrative waterlogging reports.

They are retained to preserve the current demonstration features and must not be presented as real observations.

## 5. Known data limitations

- The NWIC rainfall CSVs do not include a station ID, declared coordinate reference system or timestamp timezone. Their `Latitude`/`Longitude` values appear reversed by value range; the raw fields are retained and normalized coordinates are provisional pending confirmation by NWIC.
- The six NWIC station positions are outside the Minto–ITO pilot bounding box. Hour-slot coverage is sparse; missing hours are unknown, not zero. The date labels on the source resources are not evidence that readings exist for each year in the label.
- The five waterlogging locations form a curated set from news reporting, not an exhaustive official incident dataset. Their map points are approximate place/corridor references; precise incident coordinates and dates are not supplied.
- OSM is community mapping, not verified underground or operational infrastructure. A feature missing from OSM does not establish absence on the ground. Overpass can rate-limit or time out.
- No Copernicus DEM GLO-30 or ESA WorldCover raster has been acquired or processed. There is no real-data-derived drainage risk score or labelled training dataset.
- The current priority formula is a heuristic over synthetic indicators. The what-if slider is a sensitivity demonstration, not a hydraulic prediction.

## 6. Known application/code issues

- No blocking application error reproduced in this baseline. `bbox_from_point_geojson` exists in `osm_data.py`, is imported by `app.py`, and is exercised by the test suite. A previous import failure may have come from a stale server or a different project copy; the current module resolves from this project directory.
- The dashboard explicitly uses OpenStreetMap tiles and attribution. No CartoDB tile layer is configured.
- `osm_data.bbox_from_dataframes` remains as a legacy helper exercised by a test, but the current pilot derives its bounds from the sourced GeoJSON points.
- `pytest` is not listed in runtime `requirements.txt`; the README instructs installing it separately for tests. The current project virtual environment has it installed.
- The README's project-tree code block has a minor connector-formatting typo on the `data_audit_report.md` entry; it does not affect application behavior.

## 7. Test and environment baseline

- Complete test suite: **23 passed** on 2026-12-07.
- Python compilation: **8 Python files compiled successfully**.
- Streamlit `AppTest`, real-data mode: **0 exceptions**, four tabs (`Central Delhi map`, `Rainfall analysis`, `Rainfall station map`, `Data audit`).
- Streamlit `AppTest`, synthetic mode: **0 exceptions**; dashboard metrics and controls rendered.
- Streamlit server startup: successful from this project folder. Current launch command is `streamlit run app.py` after activating `.venv`.
- Declared runtime dependencies: Streamlit `>=1.50,<2.0`, Pandas `>=2.0,<3.0`, Folium `>=0.16,<1.0`, Streamlit-Folium `>=0.22,<1.0`, Requests `>=2.31,<3.0`. `pytest` is a separate development/test dependency.

## 8. Pending development phases

1. Confirm NWIC station coordinate order, CRS, timezone and station metadata; seek a verified gauge location serving the pilot area.
2. Validate the OSM and publicly reported waterlogging layers against authoritative sources or field observations.
3. Acquire and audit valid DEM and land-cover source rasters before any raster processing.
4. Reassess data coverage and data quality before connecting real evidence to the priority model.
5. Consider statistical or machine-learning work only after suitable verified labels exist; none is implemented.

## 9. Next approved development task

**No next task is approved yet.** Wait for the user to approve the next phase before making further feature changes. A reasonable proposed next task is an NWIC station-metadata/coordinate validation investigation, since no currently mapped station position falls inside the pilot extent.
