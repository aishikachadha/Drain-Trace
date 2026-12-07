# Handoff

- **Version:** `v0.3-real-data-pilot` (repository baseline label).
- **Current Git commit:** `afca914921b863ea693af0e7958c5b55b091b586` (`v0.3-real-data-pilot`, 2026-12-07). This handoff documentation is currently uncommitted by instruction.
- **Working state:** real-data pilot defaults on; synthetic demo is opt-in. Source, provenance and limitations are in [DATA_CATALOG.md](DATA_CATALOG.md).
- **Launch:** from repository root, `python -m streamlit run app.py`.
- **Tests:** 23 pytest tests passed on 2026-12-07; compilation succeeded; Streamlit AppTest had zero exceptions in both modes.
- **Known issues:** NWIC source CRS, coordinate field semantics and time zone need source confirmation; six provisional station points lie outside pilot bounds and hourly coverage is sparse. Report locations are approximate, without incident dates. OSM is community mapping, not verified underground infrastructure. No DEM, WorldCover raster, training labels or ML model is present.
- **Completed:** repository inventory; data and code audit; baseline app/tests; documentation handover preparation.
- **In progress:** review of the uncommitted documentation-only handover changes.
- **Next approved task:** none recorded as approved. Proposed for user approval: investigate authoritative NWIC station metadata to confirm station IDs, coordinate/CRS semantics and timezone before expanding rainfall analysis.
- **Before continuing:** review the proposed task and its acceptance criteria with the project owner; do not begin roadmap Phase 2 or later without explicit approval. Keep real/synthetic data distinctions and scoring formula intact.
