# Development roadmap

This roadmap separates current implementation from proposed work. Phases 2–8 are plans, not implemented features. The repository handover (Phase 1) is complete and was committed in `40fcd0d`; subsequent product tasks remain separately scoped and require approval.

## Phase 1 — Repository handover

- **Objective:** make the repository understandable without prior chat context.
- **Tasks:** document architecture, actual data/provenance, development steps, recorded decisions, phased roadmap and handoff; add permanent agent instructions; link docs from README/status.
- **Dependencies:** inspect repository, data, tests and Git history.
- **Acceptance:** docs links resolve; claims/counts match files; code/data/dependencies/history unchanged; tests pass.
- **Risks:** stale metadata or overstating uncertain source details.
- **Must not claim:** that documentation changes are committed, or that planned work exists.
- **Complete when:** review confirms docs-only scope and verification succeeds. Current status: completed and committed in the repository handover baseline.

## Phase 2 — Existing dashboard and data-quality improvements

- **Objective:** improve reliability and explainability of current app without expanding its evidence claims.
- **Tasks:** reproduce reported issues; validate both modes and map layers; improve validation/error states and dataset coverage presentation where approved; inspect imports/dependencies before changes.
- **Dependencies:** Phase 1 reviewed; an explicit task and acceptance criteria approved.
- **Acceptance:** existing features preserved; modes remain distinct; tests and compilation pass; data gaps visible.
- **Risks:** Streamlit/Folium API drift, external service failure, making incomplete data appear complete.
- **Must not claim:** real-time completeness, verified underground inventory, or validated predictions.
- **Complete when:** approved issue list is resolved and reproducible checks pass.

## Phase 3 — Real-data acquisition and validation

- **Objective:** establish trustworthy, repeatable source datasets and audits.
- **Tasks:** confirm NWIC schema, coordinates/axis order, CRS, station identity and time zone with source metadata; document license/terms; validate temporal/spatial coverage; geocode cited report references with uncertainty; preserve source and retrieval metadata; add repeatable audit tests. Refresh Overpass only with cache/provenance and attribution.
- **Dependencies:** Phase 2 data-quality baseline and source access.
- **Acceptance:** schema/CRS/time semantics supported by sources; records and bbox validated; every record traceable; missingness preserved; OSM/news/PWD provenance clear.
- **Risks:** unavailable station metadata, sparse telemetry, changing portal resources, inaccurate geocoding.
- **Must not claim:** that missing telemetry/map features prove absence, or that a landmark point is an incident coordinate.
- **Complete when:** written audit passes defined checks and source limitations are published.

## Phase 4 — Terrain-analysis engine

- **Objective:** prepare and validate terrain derivatives for drainage context.
- **Tasks:** acquire authentic Copernicus DEM GLO-30 and ESA WorldCover 10 m 2021 tiles; inspect licensing, resolution, CRS, nodata and coverage; clip/reproject with recorded parameters; derive only defensible terrain and land-cover features; validate against known locations.
- **Dependencies:** Phase 3 area/CRS validation, acquisition methods and licenses confirmed.
- **Acceptance:** real source files and checksums/provenance retained; raster metadata inspected; derived layers pass spatial/visual checks; no fabricated rasters.
- **Risks:** resolution limits, vertical datum, tile gaps, reprojection artifacts, license constraints.
- **Must not claim:** parcel/drain-scale engineering accuracy or hydraulic flow modelling without validation.
- **Complete when:** source and derived raster audit is reproducible and limitations reviewed.

## Phase 5 — Geospatial machine-learning feature dataset

- **Objective:** build a documented feature table only if adequate verified observations/labels become available.
- **Tasks:** define prediction unit and time window; associate rainfall, terrain, mapped context and verified outcomes without leakage; track missingness and uncertainty; version features and provenance.
- **Dependencies:** validated Phase 3–4 data and credible, permissioned outcome labels.
- **Acceptance:** feature definitions, CRS/time joins, missing-data treatment and label provenance are tested and auditable.
- **Risks:** scarce/biased labels, spatial/temporal leakage, mismatched scale and false precision.
- **Must not claim:** predictive capability from unlabeled or synthetic examples.
- **Complete when:** dataset audit passes and independent review accepts label quality and leakage controls.

## Phase 6 — Model design, training and evaluation

- **Objective:** assess whether a model can predict a clearly defined drainage/waterlogging outcome.
- **Tasks:** establish baseline; choose appropriate spatial/temporal validation split; train only on authentic labels; compare metrics and calibration; test generalization and uncertainty; record reproducible model artifacts.
- **Dependencies:** Phase 5 accepted dataset and agreed target/use case.
- **Acceptance:** no train/test leakage; baseline comparisons, error analysis, uncertainty and limitations documented; independent evaluation reviewed.
- **Risks:** class imbalance, biased reporting, overfit, poor external validity.
- **Must not claim:** causal findings, citywide validity or operational safety from pilot-only performance.
- **Complete when:** documented criteria set before training are met and stakeholders approve interpretation.

## Phase 7 — AI integration and explainability

- **Objective:** integrate an evaluated model into the product with understandable evidence and safe fallback states.
- **Tasks:** expose outputs with model/data version, uncertainty and feature explanation; distinguish observed inputs from inferred output; handle missing/out-of-scope locations; preserve synthetic demo labeling.
- **Dependencies:** Phase 6 accepted model, product requirements and deployment approval.
- **Acceptance:** model outputs trace to versioned data; out-of-scope and missing data are explicit; explanations are evaluated; interface tests pass.
- **Risks:** false confidence, stale data, opaque or unstable explanations.
- **Must not claim:** certainty, engineering diagnosis or guaranteed flood prevention.
- **Complete when:** safety, explainability and usability review is approved.

## Phase 8 — Product testing, documentation and deployment

- **Objective:** prepare a maintainable, accessible and responsibly deployed product.
- **Tasks:** end-to-end and regression tests; accessibility and performance review; deployment/security configuration; data refresh/monitoring and rollback; user documentation, source attribution and operational limitations.
- **Dependencies:** approved product scope and, if applicable, Phase 7 integration.
- **Acceptance:** clean environment setup works; tests and deployment checks pass; secrets are protected; sources, refresh status and limitations are visible; rollback is tested.
- **Risks:** external API availability, licensing, cost, secrets exposure, stale data, accessibility gaps.
- **Must not claim:** production readiness or decision-grade outputs before the agreed operational validation.
- **Complete when:** release checklist and owner approval are complete.
