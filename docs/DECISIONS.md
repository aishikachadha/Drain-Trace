# Technical decisions recorded from the repository

This is a record of choices visible in code and existing documentation. Reasons not stated by the project are marked as inferred or unknown rather than presented as historical fact.

## Streamlit dashboard

**Observed:** `app.py` uses Streamlit for the application, controls, metrics, tabs, charts and mode selection. **Reason:** a Python dashboard framework makes the current prototype easy to run alongside its Python data tools (inference); the original decision record is not present.

## Folium maps

**Observed:** Folium and `streamlit-folium` render interactive maps, feature groups, popups and a layer control, using OpenStreetMap tiles with visible attribution. **Reason:** the code needs interactive geospatial layers within the Streamlit page (inference); a more specific original rationale is not recorded.

## OpenStreetMap / Overpass

**Observed:** `osm_data.py` retrieves community-mapped features through Overpass and caches GeoJSON plus query/retrieval metadata locally. The app includes roads and mapped waterways/drainage-related features. OSM-derived content uses ODbL attribution. **Reason:** the project uses an open mapping source for mapped context and separates it from reported incidents. OSM completeness and underground asset status are not established.

## NWIC rainfall

**Observed:** prepared data comes from the National Water Data Portal's Delhi rainfall telemetry resources. `rainfall_data.py` validates field names and processes the downloaded CSVs; app runtime reads prepared files. **Reason:** this is the official portal resource selected in the project objective/repository metadata. Source license, timezone, CRS and station coordinate semantics are not resolved.

## Real-data and synthetic modes

**Observed:** the real-data pilot is the default; synthetic demonstration is a separately selected mode. The code labels both categories and does not silently switch modes. **Reason:** keeping demonstration examples separate reduces the risk that examples are mistaken for observations (consistent with project documentation); the original historical rationale is not recorded.

## Existing scoring approach

**Observed:** the demonstration score uses fixed weights of 0.30 runoff convergence, 0.30 waterlogging evidence, 0.25 drainage gap and 0.15 population exposure; thresholds are High >=70, Moderate >=45, otherwise Low. A what-if changes drainage gap for a selected candidate. **Reason:** it is a transparent weighted heuristic in the starter dashboard. The source for the weights, calibration evidence, and a documented rationale for their values are absent. It is not a trained or validated model. Preserve it unless the user explicitly approves a change.

## Local OSM cache and prepared rainfall outputs

**Observed:** OSM results are cached locally to avoid repeated Overpass queries during Streamlit reruns; rainfall outputs are prepared in a separate processing step and loaded by the dashboard. **Reason:** the code avoids unnecessary network calls and makes reruns use stable local files (inference). Refresh cadence and scheduled automation are not established.

## Rainfall station coordinate handling

**Current rule:** preserve NWIC's source `Latitude` and `Longitude` values as labelled. Their values do not place the stations in Delhi when read in that order, but reversing them based on plausible ranges is not authoritative confirmation. Because the resource does not establish CRS, order, or sensor identity, station locations remain unresolved; no points are plotted. The station map uses a fixed Delhi center/zoom and reports raw values and coverage in a table. This conservative change avoids implying that a plausible guess is a verified measurement location.

## Terrain and machine learning

**Observed:** no DEM/land-cover raster pipeline, training labels, trained model, or AI prediction implementation is present. These are roadmap items, not current decisions or capabilities.
