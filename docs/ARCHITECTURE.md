# Architecture

## Entry point and modules

- `app.py` is the Streamlit entry point (`streamlit run app.py`). It selects the real-data pilot or explicitly opted-in synthetic demonstration, loads local datasets, renders metrics/charts/maps, and builds Folium feature groups and layer controls.
- `draintrace_engine.py` contains the demonstration priority score, risk bands, and what-if calculation. The real-data pilot does not use this score as a validated prediction.
- `osm_data.py` builds Overpass requests, converts OSM elements to GeoJSON, manages local cache/metadata, and exposes helpers used to locate the study bounds and load mapped features.
- `rainfall_data.py` validates and processes NWIC CSV resources into normalized observations, daily summaries, event clusters, station GeoJSON, and metadata. This is an offline processing module; the dashboard loads its prepared files rather than downloading and reprocessing the portal on each rerun.
- `rainfall_analysis.py` provides testable station/date filtering, observed-record statistics, duplicate/missing-value checks, and between-record gap summaries. It does not interpolate readings or calculate new daily/event totals.
- `rainfall_station_map.py` validates station coordinate evidence conservatively, creates the Delhi-centered station map, and prepares the station information table. A point is plotted only when CRS, coordinate order, and authoritative station location are confirmed.
- `data_audit.py` builds the file-backed dataset registry and quality indicators used by the Data Audit tab. It reads source counts and missingness from local files and keeps unresolved or unavailable facts explicit.
- `tests/` contains pytest tests for the scoring engine, OSM conversion/cache and empty-data handling, rainfall processing and analysis, station-map validation, and Data Audit calculations/rendering.

## Dashboard and navigation

The sidebar mode selector defaults to **Real-data pilot**. Its tabs are Central Delhi map, Rainfall analysis, Rainfall station map, and Data audit. The Data Audit tab presents plain-language status cards, a registry of actual source and demonstration datasets, and observed missingness, duplicate, coordinate, CRS, timezone, and gap indicators. Expanded technical sections retain CSV schemas, full metadata, retrieval/provenance details, validation notes, attribution, licensing, and the audit report. Raster rows remain explicitly unavailable until authentic files are acquired.

The separately selectable **Synthetic demonstration** retains the original candidate dashboard: controls, map, priority queue, selected-candidate details, evidence confidence, weighted contribution explanation, and what-if simulation. Its example records are synthetic and must not be interpreted as observations.

Folium provides the interactive map, with an OpenStreetMap basemap and separate styled feature groups/layer control. OSM infrastructure is community-mapped and does not verify an underground asset or its condition.

## Data flow

```text
NWIC portal CSVs ──(offline validation/normalization: rainfall_data.py)──> prepared CSV/GeoJSON + metadata ─┐
                                                                                                          ├─> app.py tabs/charts/maps
Overpass API ───────(osm_data.py, local cached GeoJSON + metadata)─────────────────────────────────────────┤
News/PWD + OSM geocoding ──(curated approximate references + metadata)────────────────────────────────────┤
Synthetic CSVs ───────────────────────────────────────────────────────> opt-in demonstration branch ───────┘
Local data + metadata ──(data_audit.py)───────────────────────────────> Data Audit registry and checks
```

The checked-in prepared data has provenance files in `data/`. Refresh or regeneration procedures and limitations are summarized in [DATA_CATALOG.md](DATA_CATALOG.md). Failure to find a mapped feature does not establish that infrastructure is absent.

## Current scoring algorithm

The existing demonstration score is `P = 0.30R + 0.30W + 0.25D + 0.15E`, where each input is on a 0–100 scale: runoff convergence (`R`), waterlogging evidence (`W`), drainage gap (`D`), and population exposure (`E`). Bands are High at 70 or greater, Moderate at 45 or greater, and Low below 45. The what-if control changes the selected demonstration candidate's drainage-gap input by the chosen reduction and recalculates the same weighted score. See `draintrace_engine.py`; do not change it without explicit approval. It is a heuristic, not a model trained on verified outcomes.

## Data modes and tests

Mode selection is explicit, defaults to real pilot data, and does not silently fall back to synthetic records. The synthetic mode is an opt-in demonstration. The test suite uses pytest, with separate modules for the engine, OSM, rainfall, and real-data audit. Dashboard smoke checks can use Streamlit's `AppTest` for both mode paths; instructions are in [DEVELOPMENT.md](DEVELOPMENT.md).
