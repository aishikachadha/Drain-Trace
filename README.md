# DrainTrace

DrainTrace is a geospatial drainage-intelligence prototype for the Minto Bridge–ITO corridor in Central Delhi. The real-data pilot presents NWIC rainfall telemetry, community-mapped OpenStreetMap features, and approximate locations described in public waterlogging reports. A separate synthetic demonstration remains available for exploring the original candidate scoring dashboard.

This is a research prototype, not a verified inventory of underground infrastructure or a validated flood prediction system. Real, approximate, community-mapped, and synthetic information is labelled separately. Missing OSM features do not establish that infrastructure is absent on the ground.

## Run locally

From the repository root on Windows, create/activate a virtual environment, install requirements, then start Streamlit:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The default view is Real-data pilot. Synthetic demonstration is an explicit option in the sidebar. For tests, troubleshooting, AppTest checks, and shutdown steps, see [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md).

## Repository guide

- [AGENTS.md](AGENTS.md) — permanent instructions for future Codex agents.
- [PROJECT_STATUS.md](PROJECT_STATUS.md) — current implementation, limitations, verification, and pending work.
- [docs/HANDOFF.md](docs/HANDOFF.md) — first-read handoff for a new account/session.
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — modules, data flow, dashboard, modes, and score.
- [docs/DATA_CATALOG.md](docs/DATA_CATALOG.md) — actual files, schemas, counts, sources, coverage, uncertainty, and attribution.
- [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md) — Windows setup, run, test, debug, Git, and deployment notes.
- [docs/DECISIONS.md](docs/DECISIONS.md) — technical choices evidenced by the current repository.
- [docs/ROADMAP.md](docs/ROADMAP.md) — planned phases, dependencies, acceptance criteria, risks, and prohibited claims.
- [CHANGELOG.md](CHANGELOG.md) — milestones supported by available Git history.
- [CODEX_PROMPT.md](CODEX_PROMPT.md) — original project context retained for useful constraints and background.

## Project layout

```text
app.py                   Streamlit dashboard and Folium maps
draintrace_engine.py     Demonstration priority score and what-if calculation
osm_data.py              Overpass retrieval, GeoJSON conversion and local cache
rainfall_data.py         NWIC CSV validation and offline processing
rainfall_analysis.py     Station/date filters and observed-record statistics
rainfall_station_map.py  Conservative station validation and Delhi map
data_audit.py            File-backed dataset registry and quality indicators
data/                    Source snapshots, derived files, GeoJSON and metadata
tests/                   Pytest coverage for engine, OSM, rainfall and data audit
docs/                    Architecture, data catalog, development and project handoff
```

## Data and attribution

OSM-derived features are community-mapped and provided under ODbL; attribution is © OpenStreetMap contributors. NWIC's source license and some source spatial/time semantics are not established in the local metadata. News-reported waterlogging references are approximate and not an exhaustive official incident dataset. See the [data catalog](docs/DATA_CATALOG.md) for file-level details and limitations.
