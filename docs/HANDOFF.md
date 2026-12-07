# Handoff

- **Version:** `v0.3-real-data-pilot` (repository baseline label).
- **Current Git commit:** `f72bb706c5d354a3935a9cac50a986f4a8425e97` (`fix: preserve rainfall source timestamps and metadata`, 2026-12-07). Phase 1 Task 3 Data Audit changes are uncommitted; no commit was made.
- **Working state:** real-data pilot defaults on; synthetic demo is opt-in. Source, provenance and limitations are in [DATA_CATALOG.md](DATA_CATALOG.md).
- **Launch:** from repository root, `python -m streamlit run app.py`.
- **Tests:** 49 pytest tests passed on 2026-12-07; Python compilation passed. AppTest verified the Data Audit registry and indicators in real-data mode, and the synthetic demonstration mode, with no exceptions. File-backed checks matched OSM 3,192, rainfall 1,180, waterlogging 5, daily summary 6,799, event clusters 509, station records 6, and synthetic examples 18.
- **Known issues:** NWIC station CRS, coordinate order, and station identity remain unverified; no rainfall stations are plotted until authoritative confirmation is available. Source timestamp timezone is unspecified; telemetry coverage is sparse. Report locations are approximate, without incident dates. OSM is community mapping, not verified underground infrastructure. No DEM, WorldCover raster, training labels or ML model is present.
- **Completed:** repository handover; conservative station-coordinate validation and Delhi-centered station map; historical rainfall analysis and source timestamp cache fix; Phase 1 Task 3 Data Audit dashboard implementation.
- **Working state:** Data Audit changes are uncommitted and awaiting review. No new datasets were acquired; DEM and land cover remain unavailable.
- **Next approved task:** none beyond review of Phase 1 Task 3. Wait for the user to approve further work.
- **Before continuing:** review the audit dashboard, especially its dataset registry and known limitations. Do not begin another feature until the user approves it.
