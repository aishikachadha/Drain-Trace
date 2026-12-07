# Codex instructions for DrainTrace

You are helping a beginner build DrainTrace, a prototype for the HackRush 2026 idea round.

## Product purpose
DrainTrace is an urban drainage inspection-prioritisation concept. It compares terrain/runoff indicators, waterlogging evidence, drainage-network gaps and population exposure to identify locations that may deserve field inspection.

## Current application
- Python + Streamlit + Folium + Pandas.
- `app.py` renders the interactive dashboard.
- `draintrace_engine.py` contains the transparent weighted scoring and hypothetical intervention functions.
- `osm_data.py` fetches and caches community-mapped OSM features.
- `rainfall_data.py` validates and processes the downloaded NWIC rainfall CSV schema.
- The default dashboard mode is a real-data pilot for Minto Bridge–ITO, Central Delhi. The synthetic demonstration mode is separate, opt-in, and disabled by default.
- `data/` contains source rainfall CSVs and metadata, OSM caches, geocoded study references, and a separate explicitly synthetic demo dataset.
- `tests/` covers the scoring engine, OSM GeoJSON conversion/cache behavior, and rainfall normalization/coverage calculations.

## Non-negotiable truthfulness rules
1. Clearly separate real sourced evidence from synthetic demo records. Synthetic candidates, illustrative lines, reports and indicators are not real incidents or measurements.
2. Preserve each real dataset's source, retrieval date, spatial/temporal coverage and limitations. Do not invent coordinates, rainfall values, incidents or training labels.
3. OSM is community mapping, not proof of underground infrastructure. Missing OSM objects do not establish that infrastructure is absent.
4. Report approximate geocoding uncertainty. Do not present place-reference markers as exact incident points.
5. The existing score is a transparent weighted heuristic, not a trained ML model. The intervention slider is a sensitivity demonstration, not a prediction of real flood reduction.
6. Do not claim underground pipes can be detected from satellite imagery.
7. Keep the app runnable locally and preserve a clear beginner-friendly README.

## Development rules
- Make small, testable changes.
- Explain each change in plain language before or after implementing it.
- Do not add unnecessary frameworks or paid APIs.
- Do not replace the current working app with a large architecture.
- Run tests after changing the scoring engine.
- Clearly label any new sample/demo data as synthetic.
- Ask before removing existing features or changing the scoring formula.
- Do not implement machine learning until real datasets are audited and suitable labels exist.

## Not yet implemented
1. Copernicus DEM GLO-30 or ESA WorldCover raster acquisition, inspection, and analysis.
2. Confirmation from NWIC of rainfall station coordinate order, CRS, timezone, and station metadata.
3. Field or authoritative validation of OSM features and published waterlogging location references.
4. Any risk scoring derived from these newly integrated real datasets.
5. Any statistical/ML model.
