# Changelog

This file records only milestones supported by the available repository history and reports. The available Git history contains three commits through 2026-12-07. Earlier implementation dates beyond those recorded commits cannot be reconstructed reliably.

## Unreleased

- Corrected rainfall station mapping to preserve NWIC raw coordinate fields, mark unverified locations unresolved, and keep the map centered on Delhi.
- Added station coordinate, empty-map, map extent, and table tests.
- Updated the data audit and project handoff to reflect zero currently verified rainfall station locations.
- Upgraded Rainfall Analysis with station/date filters, point-only observed-reading charts, record-level statistics, coverage/gap summaries, and filtered CSV export.
- Preserved original NWIC timestamp text in processed observations; original downloaded CSVs remain unchanged.
- Replaced the raw-JSON Data Audit presentation with plain-language data status cards, a file-backed dataset registry, and observed quality indicators; retained schemas, metadata, validation notes, attribution, licensing and audit report in expandable technical sections.
- Added Data Audit tests for file-matched counts, unresolved/unknown status handling, coordinate checks, and real/synthetic Streamlit mode rendering.

## v0.3-real-data-pilot — 2026-12-07

- Initial tracked repository baseline in the available Git history (`afca914`).
- At this snapshot the repository contains a Streamlit real-data pilot and separately selectable synthetic demonstration; NWIC rainfall files and derivatives; cached OSM GeoJSON and metadata; approximate reported waterlogging references; a weighted synthetic demonstration score; and pytest coverage.
- This entry describes contents of the baseline snapshot; it does not establish when each feature was originally implemented.

## Repository history milestones — 2026-12-07

- `40fcd0d`: added the repository handover documentation and permanent agent instructions.
- `fa9cc8c`: corrected rainfall station-coordinate handling; current rainfall analysis builds on that change.
