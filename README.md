# DrainTrace — Urban Drainage Intelligence Prototype

DrainTrace is a HackRush 2026 concept prototype for prioritising locations that may deserve urban-drainage field inspection.

**Current status:** an incremental real-data pilot for Minto Bridge–ITO, Central Delhi, alongside an explicitly opt-in synthetic demonstration mode. The real-data view loads community-mapped OpenStreetMap records, observed NWIC rainfall telemetry and published waterlogging location references. It does not calculate risk scores from these real datasets yet.

> **Important limitation:** The demonstration candidates, illustrative corridors, reports and score indicators remain synthetic and are available only after selecting **Synthetic demonstration mode**. They are not real incidents or measurements. The default **Real-data pilot** does not silently substitute demo data. OSM features are community-mapped, not field-verified underground infrastructure. Missing OSM features do not establish that infrastructure is absent on the ground. Publicly reported waterlogging coordinates are approximate place references, not event coordinates.

## 1. What is implemented

- Default **Real-data pilot** view for a Minto Bridge–ITO bounding box. Geocoded reference names, coordinate sources, uncertainty notes and the original synthetic-study extent are kept in `data/pilot_study_locations.geojson` and `data/study_area_metadata.json`.
- National Water Data Portal (NWIC) hourly rainfall CSVs downloaded locally. The source columns are inspected before processing. `data/rainfall_metadata.json` retains source URLs, download date, schema findings, date coverage, missingness, spatial extent and coordinate caveats. The CSV has no station ID or declared CRS; its latitude/longitude labels appear reversed by their values, so the app retains the raw columns and marks normalized coordinates as provisional.
- Rainfall charts, daily sums of received measurements, gap/coverage summaries and computed wet-reading clusters. Missing hours are never filled as zero; clusters are derived groupings, not official storm labels.
- Five publicly documented Central Delhi waterlogging location references in `data/waterlogging_evidence.csv`, with the report period/source and geocoding uncertainty. They are approximate locators; no incident date or exact incident coordinate is invented.
- Separate map groups for community-mapped drainage, waterways, access points and roads, plus separately styled published waterlogging references. Synthetic map layers and scoring are not loaded in real-data mode.
- A data audit tab that exposes source metadata and limitations, plus a snapshot report at `data/data_audit_report.md`. No DEM or land-cover raster has been acquired or processed yet.

- Interactive Folium map embedded in Streamlit.
- Real OSM features retrieved from the Overpass API: mapped drains, ditches and pressurised waterways; streams, rivers and canals; mapped drain manholes and grated inlets.
- OSM features grouped into drainage infrastructure, other waterways and drainage access points, with community-mapping labels and popups.
- Local GeoJSON and JSON metadata cache with the source, UTC retrieval date, query bounding box, and retrieved/converted feature counts. Normal Streamlit reruns use this cache rather than querying Overpass again.
- **Refresh OSM data** button to request a current copy. If refresh fails, the app reports the error and continues to use the previous local cache when one exists.
- Six synthetic candidate locations with high/moderate/low priority bands.
- Synthetic illustrative drainage corridors and waterlogging report markers.
- A transparent weighted score:

  `Priority = 0.30 × runoff convergence + 0.30 × waterlogging evidence + 0.25 × drainage gap + 0.15 × population exposure`

- Evidence-completeness indicator.
- Ranked inspection queue and indicator-contribution chart.
- What-if slider that reduces the selected candidate's drainage-gap indicator by an assumed percentage and recomputes its score.

The scoring formula is a baseline heuristic, not a trained machine-learning model or hydraulic simulation. The what-if control is a sensitivity demonstration, not a prediction of actual flood reduction.

### OSM coverage and attribution

The real pilot query bounding box comes from the six sourced/geocoded pilot reference points with a 1,000 m context buffer. The previous demo extent is kept as a separate area option, and its old OSM cache is not treated as data for the new pilot. The query requests mapped drains, ditches, pressurised waterways, streams, rivers, canals, drain manholes, grated inlets and selected road classes.

OSM GeoJSON and metadata are cached separately for the pilot and previous demo extent (for example `data/osm_features_central_delhi_pilot.geojson`). The app reads the cache on reruns. Use **Refresh OSM data** in the sidebar to request an update. Public Overpass services can time out or rate-limit requests; the app displays an error and does not create substitute features when data is unavailable.

OSM is contributed by the OpenStreetMap community and distributed under the Open Database License (ODbL). The map and dashboard show [**© OpenStreetMap contributors**](https://www.openstreetmap.org/copyright). OSM tags indicate what has been mapped; they do not confirm that a drain is underground, operational, or physically present today. Lack of a mapped feature is not evidence that no infrastructure exists.

### Real datasets currently in the project

| Dataset | Actual coverage in downloaded files | Limitations |
|---|---|---|
| NWIC rainfall telemetry, 2021–2025 resource | 838 records, 6 station names; observed timestamps 2023-06-25 through 2025-10-08 | Resource label is not actual coverage; no station ID/CRS/timezone; hourly-slot coverage is sparse. |
| NWIC rainfall telemetry, 2026–2030 resource | 342 records, 6 station names; observed timestamps 2026-01-01 through 2026-11-13 | Only observed records are included; no future observations are presumed. Same coordinate/time caveats. |
| Combined rainfall analysis | 1,180 records; 6 stations; 2023-06-25 through 2026-11-13 | Values normalized from source CSVs; missing hours are unknown, not zero. No station coordinate currently falls inside the Minto–ITO pilot bounds. |
| Public waterlogging references | 5 named locations in Central Delhi | Curated source references, not exhaustive; approximate geocoded locators and no precise incident dates. |
| OSM pilot query | See `data/osm_metadata_central_delhi_pilot.json` when a successful fetch is cached | Community-mapped coverage only; empty or missing results do not prove infrastructure absence. |

The source files, processed outputs and metadata live under `data/`. The dashboard shows the retrieval/source information and the **Data audit** tab lists the caveats. Rainfall station points are plotted in a separate Delhi-wide map and explicitly marked provisional because the source does not declare a CRS and its coordinate labels appear swapped.

### DEM and land-cover preparation

No Copernicus DEM GLO-30 or ESA WorldCover raster is included yet. A practical next acquisition path is the Copernicus Data Space Ecosystem for DEM GLO-30 (registration and current access eligibility may be required) and the ESA WorldCover 2021 public Cloud-Optimized GeoTIFF tiles/AWS bucket for land cover. Before adding either raster, record its tile/product/version and retrieval date, then inspect the actual CRS, pixel size, nodata value and extent and confirm it overlaps the pilot. GLO-30 is about 30 m and WorldCover is about 10 m; neither resolves individual underground drains. See the [Copernicus DEM access guide](https://documentation.dataspace.copernicus.eu/Data/Others/CCM.html) and [ESA WorldCover download instructions](https://esa-worldcover.org/en/data-access).

## 2. Run it locally

You need Python 3.10 or newer.

### Windows PowerShell

```powershell
cd draintrace_prototype
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

If PowerShell blocks virtual-environment activation, use Command Prompt instead:

```bat
.venv\Scripts\activate.bat
```

Then run `pip install -r requirements.txt` and `streamlit run app.py`.

### macOS / Linux

```bash
cd draintrace_prototype
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

Streamlit will print a local URL, usually `http://localhost:8501`. Open it in your browser. Keep the terminal open while using the app.

## 3. Test the scoring logic

```bash
pip install pytest
python -m pytest -q
```

## 4. Suggested demo flow

1. Open the dashboard and point out the synthetic-data warning.
2. Explain that circles are candidate inspection locations and lines are illustrative drainage corridors.
3. Show the ranked inspection queue.
4. Select a candidate in the sidebar.
5. Turn on **Apply hypothetical repair scenario**.
6. Change the assumed reduction slider and show how the candidate's weighted priority score changes.
7. Point out the separate community-mapped OSM layers and metadata date. Explain that they are not verified underground assets and do not replace field checks.

## 5. Publish the code on GitHub

Create an empty public repository on GitHub named `draintrace` (do not add a README there because this folder already has one). From the project folder, run:

```bash
git init
git add .
git commit -m "Build DrainTrace demonstration prototype"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/draintrace.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub username. Do not upload `.venv`, secrets or API keys.

## 6. Optional live demo deployment

A public GitHub repository can be connected to Streamlit Community Cloud. Select the repository, branch `main`, and main file `app.py`. The deployed app is useful as the demo link in the PPT. Verify the public URL in an incognito browser before submitting.

## 7. Roadmap — clearly separate from implemented features

- **Next:** confirm NWIC station coordinate order, CRS and timezone with the data provider, and seek station metadata because station IDs are absent.
- **Next:** assess OSM coverage against authoritative drainage records or field checks; OSM alone cannot verify completeness or underground asset status.
- **Next:** acquire and inspect valid DEM and land-cover rasters before adding any raster processing.
- **Later:** validate candidate locations through official records and field inspection.
- **Later:** consider a calibrated statistical/ML model only if trustworthy, georeferenced labels become available.
- **Later:** test intervention scenarios using an appropriate hydraulic model and engineering assumptions.

Potential public data references for research and future integration:

- Copernicus DEM: <https://doi.org/10.5270/esa-c5d3d65>
- IMD daily gridded rainfall dataset in Google Earth Engine: <https://developers.google.com/earth-engine/datasets/catalog/IMD_RAINFALL>
- IMD 0.25-degree gridded rainfall description: <https://www.imdpune.gov.in/cmpg/Griddata/Rainfall_25_NetCDF.html>
- OpenStreetMap: <https://www.openstreetmap.org/>

Check each dataset's licence, resolution, date range, coverage and access conditions before using it. A coarse rainfall grid or surface model is not equivalent to street-level drainage truth.

## 8. Project structure

```text
draintrace_prototype/
├── app.py
├── draintrace_engine.py
├── osm_data.py
├── rainfall_data.py
├── requirements.txt
├── CODEX_PROMPT.md
├── README.md
├── data/
│   ├── demo_hotspots.csv
│   ├── demo_drainage_segments.csv
│   ├── demo_reports.csv
│   ├── pilot_study_locations.geojson
│   ├── study_area_metadata.json
│   ├── rainfall_telemetry_2021_2025.csv
│   ├── rainfall_telemetry_2026_2030.csv
│   ├── rainfall_observations.csv
│   ├── rainfall_daily_summary.csv
│   ├── rainfall_event_clusters.csv
│   ├── rainfall_stations.geojson
│   ├── rainfall_metadata.json
│   ├── waterlogging_evidence.csv
│   ├── waterlogging_metadata.json
│   ├── osm_features_central_delhi_pilot.geojson
│   └── osm_metadata_central_delhi_pilot.json
│   └── data_audit_report.md
└── tests/
    ├── test_draintrace_engine.py
    ├── test_osm_data.py
    ├── test_rainfall_data.py
    └── test_real_data_audit.py
```
