# Development guide (Windows)

Run commands from the repository root, the folder containing `app.py` and `requirements.txt`.

## Set up Python

Use Python 3.10 or newer. In PowerShell:

```powershell
py -3 --version
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install pytest
```

If PowerShell blocks activation, use `.\.venv\Scripts\python.exe` and `.\.venv\Scripts\streamlit.exe` directly; changing execution policy is not required. `pytest` is a development tool installed separately, not listed in runtime requirements.

## Launch, stop, restart

```powershell
python -m streamlit run app.py
```

Open the local URL printed by Streamlit (normally `http://localhost:8501`). Stop with `Ctrl+C` in the terminal running Streamlit. To restart, run the same command again. The application defaults to Real-data pilot; choose Synthetic demonstration explicitly in the sidebar to inspect the synthetic dashboard.

## Tests and checks

```powershell
python -m pytest -q
python -m compileall -q app.py draintrace_engine.py osm_data.py rainfall_data.py rainfall_station_map.py rainfall_analysis.py tests
```

Dashboard smoke check with Streamlit `AppTest` (run from repository root):

```powershell
@'
from streamlit.testing.v1 import AppTest
for label in ("Real-data pilot", "Synthetic demonstration"):
    app = AppTest.from_file("app.py", default_timeout=30).run()
    app.radio[0].set_value(label).run()
    print(label, "exceptions:", len(app.exception), "tabs:", [tab.label for tab in app.tabs])
    assert not app.exception
'@ | python -
```

Expected at this handoff snapshot: 23 pytest tests. AppTest should have no exceptions in either mode. If current package behavior changes, inspect the actual widgets before adapting the smoke check; do not hide errors by deleting functionality.

## Common debugging

- **ImportError / wrong module:** check `Get-Location`, `python -c "import osm_data; print(osm_data.__file__)"`, and whether the imported function exists. Inspect definitions and every call site before changing an import.
- **Different environment:** `python -m pip show streamlit folium streamlit-folium` and `python -c "import sys; print(sys.executable)"` should point to `.venv`.
- **Old map or tile warning:** confirm the page is served by this checkout and inspect the Folium tile config in `app.py`; restart Streamlit after source changes. The current configured basemap is OpenStreetMap.
- **OSM refresh/API issue:** the live Overpass service can time out or rate-limit; the local cache avoids a call on each rerun. Inspect data metadata/timestamps and error messages. Do not manufacture substitute OSM records.
- **Rainfall gaps:** absent telemetry slots are missing data, not zero rainfall. Check `rainfall_metadata.json`, station coverage and the original resource schema before processing.
- **Map placement:** check GeoJSON uses `[longitude, latitude]`, while tabular values are often separate latitude/longitude fields. NWIC source CRS/axis semantics remain provisional.

## Git workflow

```powershell
git status --short
git log --oneline --decorate -10
git diff --check
git diff
```

Before edits, check the current branch and uncommitted changes. Preserve existing history. Stage/commit only when requested; use small descriptive commits/checkpoints and never rewrite published history without authorization.

## Deployment prerequisites

Deployment requires an approved hosting target, supported Python version, pinned/reviewed dependencies, secrets handling (none should be committed), an operational data-refresh strategy, tested real and synthetic modes, working external network access for map tiles, clear attribution and data limitations, and a documented update/rollback process. Public accessibility of NWIC data does not establish its license. Do not describe the current heuristic as a validated forecast or use it for operational decisions without appropriate validation and approval.
