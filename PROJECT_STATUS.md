# DrainTrace project status

**Status date:** 2026-12-07
**Repository version label:** `v0.3-real-data-pilot`
**Baseline commit:** `afca914921b863ea693af0e7958c5b55b091b586`
**Current handoff docs:** prepared in the working tree; not committed.

## Architecture and features

DrainTrace is a Streamlit/Folium Central Delhi geospatial pilot. `app.py` defaults to a real-data view with four tabs (map, rainfall analysis, station map, data audit) and retains a separate opt-in synthetic candidate dashboard. `osm_data.py` fetches/caches Overpass features; `rainfall_data.py` validates and processes NWIC CSV resources offline; `draintrace_engine.py` contains the original synthetic weighted score and what-if calculation. The current score is not applied as a validated real-world prediction. Details: [architecture](docs/ARCHITECTURE.md).

## Data currently available

- NWIC Delhi hourly rainfall resource snapshots labelled 2021–2025 and 2026–2030, plus 1,180 normalized observations, daily summaries, event clusters, six provisional station points, and metadata. Actual observed coverage is 2023-06-25 through 2026-11-13; station coordinate/CRS and timezone semantics are unresolved.
- Central Delhi pilot OSM snapshot: 3,192 community-mapped features, with source/retrieval metadata. An older 13-feature OSM snapshot and metadata remain available.
- Five approximate, sourced waterlogging references and six pilot location anchors, with provenance/uncertainty metadata.
- Three explicitly synthetic demonstration CSVs (six rows each).
- No Copernicus DEM/WorldCover raster, verified incident-coordinate dataset, training labels, or trained AI model is present.

See the [data catalog](docs/DATA_CATALOG.md) for schemas, counts, coverage, source URLs, attribution, and per-file limitations.

## Known limitations and issues

- Rainfall source CRS, station coordinate field semantics, timezone, and source license are not confirmed from the local portal metadata. The input coordinate values are axis-normalized provisionally; six stations are outside the pilot and telemetry coverage is sparse.
- News reports identify landmarks or corridors rather than exact incident coordinates/dates. Geocoded references are approximate, and the records are not exhaustive or an official incident inventory.
- OSM is community mapping; it does not verify whether a feature is underground, operational, or complete. An absent mapped feature is not evidence of physical absence.
- The demonstration score's weights are heuristic, not calibrated from labels. No machine-learning model exists.
- The original repository history available here contains only one baseline commit, so earlier feature dates cannot be verified.
- No unresolved application startup issue is recorded in the current baseline report. Verify with the commands in the development guide before relying on that status in another environment.

## Tests and verification

Verified 2026-12-07: 23 pytest tests passed; `compileall` succeeded for the four source modules and tests; Streamlit AppTest completed without exceptions in real-data and synthetic modes. Re-run [the documented checks](docs/DEVELOPMENT.md) after changes; results in a new environment may differ.

## Pending phases and next task

The roadmap in [docs/ROADMAP.md](docs/ROADMAP.md) covers repository handover, existing dashboard/data quality, real-data validation, terrain, feature data, model evaluation, explainability, and deployment. The handover documentation is being prepared now; no subsequent development task is approved. A candidate next task for owner approval is confirming NWIC station IDs, coordinate/CRS semantics, and timezone from authoritative source metadata. Do not begin it without approval.

## Documentation and handoff

- [New-session handoff](docs/HANDOFF.md)
- [Windows development guide](docs/DEVELOPMENT.md)
- [Recorded decisions](docs/DECISIONS.md)
- [Agent instructions](AGENTS.md)
- [Changelog](CHANGELOG.md)
