# Handoff

- **Version:** `v0.3-real-data-pilot` (repository baseline label).
- **Current Git commit:** `40fcd0d2989a3854d3c5ce9e2b9c667c62ffd535` (`docs: add project handover and development guides`, 2026-12-07). Current task changes are uncommitted; no commit was made.
- **Working state:** real-data pilot defaults on; synthetic demo is opt-in. Source, provenance and limitations are in [DATA_CATALOG.md](DATA_CATALOG.md).
- **Launch:** from repository root, `python -m streamlit run app.py`.
- **Tests:** 29 pytest tests passed on 2026-12-07; compilation passed; Streamlit AppTest had zero exceptions in real-data and synthetic modes. The real-data station table rendered six source station records.
- **Known issues:** NWIC station CRS, coordinate order, and station identity remain unverified; no rainfall stations are plotted until authoritative confirmation is available. Source timestamp timezone is unspecified; telemetry coverage is sparse. Report locations are approximate, without incident dates. OSM is community mapping, not verified underground infrastructure. No DEM, WorldCover raster, training labels or ML model is present.
- **Completed:** repository handover documentation; rainfall map now uses a fixed Delhi view, preserves raw coordinate values, omits unresolved markers, and shows a station information table.
- **In progress:** final tests, app smoke checks, and documentation verification for Phase 1 Task 1.
- **Next recommended task:** obtain authoritative station-specific coordinate-order, CRS, and identity metadata from NWIC/Delhi SW GW. This is a recommendation only; no subsequent task has been approved.
- **Before continuing:** review this task’s changes and approve the next task explicitly. Do not infer or map station coordinates until authoritative source confirmation is available. Keep all real/synthetic distinctions and the existing score formula intact.
