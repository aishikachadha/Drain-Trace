# Changelog

This file records only milestones supported by the available repository history and reports. The repository currently has one Git commit, so earlier implementation dates and version-by-version history cannot be reconstructed reliably.

## Unreleased

- Corrected rainfall station mapping to preserve NWIC raw coordinate fields, mark unverified locations unresolved, and keep the map centered on Delhi.
- Added station coordinate, empty-map, map extent, and table tests.
- Updated the data audit and project handoff to reflect zero currently verified rainfall station locations.

## v0.3-real-data-pilot — 2026-12-07

- Added repository handover documentation and permanent agent instructions (commit `40fcd0d`).

- Initial tracked repository baseline in the available Git history.
- At this snapshot the repository contains a Streamlit real-data pilot and separately selectable synthetic demonstration; NWIC rainfall files and derivatives; cached OSM GeoJSON and metadata; approximate reported waterlogging references; a weighted synthetic demonstration score; and pytest coverage.
- This entry describes contents of the baseline snapshot; the single commit does not establish when each feature was originally implemented.
