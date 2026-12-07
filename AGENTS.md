# DrainTrace agent instructions

DrainTrace is a Streamlit geospatial prototype for exploring drainage evidence in Central Delhi. It combines community-mapped OpenStreetMap features, Delhi rainfall telemetry, approximate public waterlogging references, and a separately labelled synthetic demonstration mode. It is a decision-support prototype, not a validated flood forecast or inventory of underground assets.

## Read before coding

Read [PROJECT_STATUS.md](PROJECT_STATUS.md), [docs/HANDOFF.md](docs/HANDOFF.md), [README.md](README.md), and [CODEX_PROMPT.md](CODEX_PROMPT.md). Then read the relevant [architecture](docs/ARCHITECTURE.md), [data catalog](docs/DATA_CATALOG.md), [development guide](docs/DEVELOPMENT.md), and [decisions](docs/DECISIONS.md) before changing related parts.

## Operating rules

- Preserve existing behavior, navigation, data distinctions, and dashboard functionality. Do not rebuild modules or remove features to make a check pass.
- Never invent observations, coordinates, rainfall values, labels, sources, dates, or metadata. Do not silently substitute synthetic data when real data fails.
- Keep verified source data, provisional station locations, approximate reported references, community-mapped OSM, and synthetic examples clearly distinguished. Preserve provenance and required attribution; OSM data requires © OpenStreetMap contributors attribution and ODbL terms.
- Do not change the scoring formula or weights without explicit user approval. Do not present the heuristic as a trained model or verified risk prediction.
- Inspect existing modules, call sites, `requirements.txt`, and installed/library APIs before changing imports or dependencies.
- For code changes, run the relevant checks and, unless the user narrows scope, the complete pytest suite and Python compilation. Dashboard changes also require checking both real and synthetic modes. Record what was run and what failed.
- Inspect `git status` and history before editing. Make reviewable checkpoints when authorized, preserve history, and never stage or commit unless explicitly requested.
- Update the relevant documentation after completed work. Keep claims consistent with the files and metadata.

See [development procedures](docs/DEVELOPMENT.md), [data limitations](docs/DATA_CATALOG.md), and [roadmap](docs/ROADMAP.md) for details.
