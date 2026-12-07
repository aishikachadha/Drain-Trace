# DrainTrace project status

**Status date:** 2026-12-07
**Repository version label:** `v0.3-real-data-pilot`
**Baseline commit:** `afca914921b863ea693af0e7958c5b55b091b586`
**Current task changes:** uncommitted; no commit was created.

## Architecture and features

DrainTrace is a Streamlit/Folium Central Delhi geospatial pilot. `app.py` defaults to a real-data view with four tabs (map, rainfall analysis, station map, data audit) and retains a separate opt-in synthetic candidate dashboard. `osm_data.py` fetches/caches Overpass features; `rainfall_data.py` validates and processes NWIC CSV resources offline; `rainfall_analysis.py` filters and summarizes received readings; `draintrace_engine.py` contains the original synthetic weighted score and what-if calculation. The current score is not applied as a validated real-world prediction. Details: [architecture](docs/ARCHITECTURE.md).

## Data currently available

- NWIC Delhi hourly rainfall resource snapshots labelled 2021–2025 and 2026–2030, plus 1,180 observations, six station records, and metadata. Daily-summary/event-cluster files remain as legacy derivatives and are not used by the upgraded analysis view. Actual observed coverage is 2023-06-25 through 2026-11-13. Raw station coordinate columns are preserved; no locations are currently verified or plotted because source axis order and CRS are unconfirmed.
- Central Delhi pilot OSM snapshot: 3,192 community-mapped features, with source/retrieval metadata. An older 13-feature OSM snapshot and metadata remain available.
- Five approximate, sourced waterlogging references and six pilot location anchors, with provenance/uncertainty metadata.
- Three explicitly synthetic demonstration CSVs (six rows each).
- No Copernicus DEM/WorldCover raster, verified incident-coordinate dataset, training labels, or trained AI model is present.

See the [data catalog](docs/DATA_CATALOG.md) for schemas, counts, coverage, source URLs, attribution, and per-file limitations.

## Known limitations and issues

- Rainfall source CRS, station coordinate field semantics, and timezone are not confirmed. The original values labelled Latitude/Longitude do not locate stations in Delhi as labelled; range-based axis swapping was removed. The live NWIC resource page says “Other (Open)” for the license, but exact terms remain unclear. No rainfall station is currently geographically verified; telemetry coverage is sparse, with 747 between-record gaps longer than one hour across these files.
- News reports identify landmarks or corridors rather than exact incident coordinates/dates. Geocoded references are approximate, and the records are not exhaustive or an official incident inventory.
- OSM is community mapping; it does not verify whether a feature is underground, operational, or complete. An absent mapped feature is not evidence of physical absence.
- The demonstration score's weights are heuristic, not calibrated from labels. No machine-learning model exists.
- The available Git history contains three commits through 2026-12-07; earlier implementation dates cannot be verified.
- No unresolved application startup issue is recorded in the current baseline report. Verify with the commands in the development guide before relying on that status in another environment.

## Tests and verification

Verified 2026-12-07: 45 pytest tests passed; Python compilation succeeded for all source and test modules. Streamlit AppTest exercised the real-data dashboard and confirmed that the Rainfall Analysis observation table renders 1,180 rows with its source timestamp column and a CSV download control. The app server reported startup, but the in-app browser could not connect to its localhost port in this environment. The processed rainfall file has 1,180 rows and includes the preserved raw `source_timestamp` column.

## Pending phases and next task

The roadmap in [docs/ROADMAP.md](docs/ROADMAP.md) covers repository handover, existing dashboard/data quality, real-data validation, terrain, feature data, model evaluation, explainability, and deployment. Phase 1 Task 1 (station map correction) is complete; Phase 1 Task 2 (historical rainfall analysis, including the observation-table timestamp bug fix) is complete pending user review. The recommended next task is the Data Audit redesign named in the development plan, but it has not started and requires review/approval after this task.

## Documentation and handoff

- [New-session handoff](docs/HANDOFF.md)
- [Windows development guide](docs/DEVELOPMENT.md)
- [Recorded decisions](docs/DECISIONS.md)
- [Agent instructions](AGENTS.md)
- [Changelog](CHANGELOG.md)
