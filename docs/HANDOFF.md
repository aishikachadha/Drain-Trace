# Handoff

- **Version:** `v0.3-real-data-pilot` (repository baseline label).
- **Current Git commit:** `fa9cc8c7c00f441bfa6d0c76f5cbea12d03415af` (`fix: validate rainfall station locations`, 2026-12-07). Current Rainfall Analysis changes are uncommitted; no commit was made.
- **Working state:** real-data pilot defaults on; synthetic demo is opt-in. Source, provenance and limitations are in [DATA_CATALOG.md](DATA_CATALOG.md).
- **Launch:** from repository root, `python -m streamlit run app.py`.
- **Tests:** 45 pytest tests passed on 2026-12-07; Python compilation passed. Streamlit AppTest confirmed the real-data Rainfall Analysis tab renders all 1,180 observations, including the preserved source timestamp column and CSV download control. App server startup succeeded; the in-app browser could not connect to localhost in this environment.
- **Known issues:** NWIC station CRS, coordinate order, and station identity remain unverified; no rainfall stations are plotted until authoritative confirmation is available. Source timestamp timezone is unspecified; telemetry coverage is sparse. Report locations are approximate, without incident dates. OSM is community mapping, not verified underground infrastructure. No DEM, WorldCover raster, training labels or ML model is present.
- **Completed:** repository handover; conservative station-coordinate validation and Delhi-centered station map; interactive historical rainfall analysis using the original observed records; fixed stale cached rainfall schema causing `source_timestamp` to be absent from the observation table.
- **In progress:** review of uncommitted Phase 1 Task 2 implementation and bug-fix changes. No data-audit redesign or other feature has started.
- **Next recommended task:** Data Audit redesign (Phase 1 Task 3, if approved); it has not started.
- **Before continuing:** review Task 2 changes and approve the next task explicitly. Do not begin Data Audit redesign until review.
