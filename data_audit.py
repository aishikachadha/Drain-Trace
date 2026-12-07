"""Build transparent, file-backed summaries for the Data Audit dashboard."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import pandas as pd


def _json_file(data_dir: Path, filename: str) -> dict[str, Any]:
    return json.loads((data_dir / filename).read_text(encoding="utf-8"))


def _bbox_label(bbox: dict[str, Any] | None) -> str:
    if not bbox:
        return "Not recorded"
    try:
        return "S {south:.5f}, W {west:.5f}, N {north:.5f}, E {east:.5f}".format(**bbox)
    except (KeyError, TypeError, ValueError):
        return "Not recorded"


def build_dataset_registry(
    data_dir: Path,
    osm_features: dict[str, Any],
    osm_metadata: dict[str, Any] | None,
    rainfall_metadata: dict[str, Any],
    waterlogging_metadata: dict[str, Any],
) -> pd.DataFrame:
    """Create a concise registry whose counts are read from local datasets."""
    data_dir = Path(data_dir)
    study_metadata = _json_file(data_dir, "study_area_metadata.json")
    pilot_metadata = _json_file(data_dir, "pilot_locations_metadata.json")
    original_osm_metadata = _json_file(data_dir, "osm_metadata.json")
    original_osm_features = _json_file(data_dir, "osm_features.geojson")
    station_geojson = _json_file(data_dir, "rainfall_stations.geojson")
    pilot_geojson = _json_file(data_dir, "pilot_study_locations.geojson")

    raw_resources = rainfall_metadata["resource_metadata"]
    raw_rows: dict[str, int] = {}
    for resource in raw_resources:
        raw_rows[resource["source_file"]] = len(pd.read_csv(data_dir / resource["source_file"]))
    observations = pd.read_csv(data_dir / "rainfall_observations.csv")
    daily_summary = pd.read_csv(data_dir / "rainfall_daily_summary.csv")
    event_clusters = pd.read_csv(data_dir / "rainfall_event_clusters.csv")
    waterlogging = pd.read_csv(data_dir / "waterlogging_evidence.csv")
    synthetic_rows = sum(
        len(pd.read_csv(data_dir / filename))
        for filename in ("demo_hotspots.csv", "demo_drainage_segments.csv", "demo_reports.csv")
    )
    pilot_area = study_metadata["areas"]["central_delhi_pilot"]
    pilot_bbox = _bbox_label(
        dict(zip(("south", "west", "north", "east"), pilot_area["bbox_south_west_north_east"]))
    )
    rainfall_coverage = (
        f"{rainfall_metadata['observed_temporal_coverage_start']} to "
        f"{rainfall_metadata['observed_temporal_coverage_end']} (source timezone unspecified)"
    )
    osm_bbox = _bbox_label((osm_metadata or {}).get("query_bbox"))
    rows: list[dict[str, Any]] = [
        {
            "Dataset": "Community-mapped OSM features · selected map area",
            "Original source": (osm_metadata or {}).get("source", "OpenStreetMap contributors via Overpass API"),
            "Retrieved / source date": (osm_metadata or {}).get("download_date_utc", "Local cache metadata unavailable"),
            "Records / features": len(osm_features.get("features", [])),
            "Spatial coverage": osm_bbox,
            "Temporal coverage": (osm_metadata or {}).get("osm_data_timestamp", "Snapshot time not recorded"),
            "Validation status": "Community-mapped; geometry available in local cache",
            "Known limitations": "Does not establish underground status, operation, completeness, or physical absence. © OpenStreetMap contributors; ODbL.",
        },
        {
            "Dataset": "NWIC raw rainfall · 2021–2025 resource",
            "Original source": raw_resources[0].get("source_url", rainfall_metadata["source"]),
            "Retrieved / source date": raw_resources[0].get("downloaded_on_utc_date", "Not recorded"),
            "Records / features": raw_rows.get(raw_resources[0]["source_file"], "Unknown"),
            "Spatial coverage": "Delhi resource; station coordinates unresolved",
            "Temporal coverage": f"{raw_resources[0]['temporal_coverage_start']} to {raw_resources[0]['temporal_coverage_end']}",
            "Validation status": "Source schema processed; station positions unresolved",
            "Known limitations": "CRS, coordinate order, station IDs, and timezone are not specified. Rainfall unit is stated as mm in source field name.",
        },
        {
            "Dataset": "NWIC raw rainfall · 2026–2030 resource (observed records only)",
            "Original source": raw_resources[1].get("source_url", rainfall_metadata["source"]),
            "Retrieved / source date": raw_resources[1].get("downloaded_on_utc_date", "Not recorded"),
            "Records / features": raw_rows.get(raw_resources[1]["source_file"], "Unknown"),
            "Spatial coverage": "Delhi resource; station coordinates unresolved",
            "Temporal coverage": f"{raw_resources[1]['temporal_coverage_start']} to {raw_resources[1]['temporal_coverage_end']}",
            "Validation status": "Observed rows only; station positions unresolved",
            "Known limitations": "The resource label does not mean a complete 2026–2030 series. CRS, coordinate order, station IDs, and timezone are not specified.",
        },
        {
            "Dataset": "Processed NWIC rainfall observations",
            "Original source": rainfall_metadata["source"],
            "Retrieved / source date": rainfall_metadata.get("downloaded_on_utc_date", "Not recorded"),
            "Records / features": len(observations),
            "Spatial coverage": "Six named stations; no verified station coordinates",
            "Temporal coverage": rainfall_coverage,
            "Validation status": "Raw timestamp text and coordinate fields retained; coordinates unresolved",
            "Known limitations": "Sparse observations; no timezone interpretation, interpolation, or verified station positions.",
        },
        {
            "Dataset": "Legacy NWIC daily summary (derived)",
            "Original source": rainfall_metadata["source"],
            "Retrieved / source date": rainfall_metadata.get("downloaded_on_utc_date", "Not recorded"),
            "Records / features": len(daily_summary),
            "Spatial coverage": "Six named stations; station coordinates unresolved",
            "Temporal coverage": rainfall_coverage,
            "Validation status": "Derived file present; not used for the current Rainfall Analysis view",
            "Known limitations": "Rows with no observations are not zero rainfall; daily totals may be incomplete and are not treated as complete measurements.",
        },
        {
            "Dataset": "Legacy NWIC event clusters (derived)",
            "Original source": rainfall_metadata["source"],
            "Retrieved / source date": rainfall_metadata.get("downloaded_on_utc_date", "Not recorded"),
            "Records / features": len(event_clusters),
            "Spatial coverage": "Six named stations; station coordinates unresolved",
            "Temporal coverage": rainfall_coverage,
            "Validation status": "Derived grouping file present; not used for the current Rainfall Analysis view",
            "Known limitations": "Six-hour gap rule is a computed grouping, not an official rainfall event or storm declaration.",
        },
        {
            "Dataset": "NWIC rainfall station location records",
            "Original source": rainfall_metadata["source"],
            "Retrieved": rainfall_metadata.get("downloaded_on_utc_date", "Not recorded"),
            "Records / features": len(station_geojson.get("features", [])),
            "Spatial coverage": "No verified station points",
            "Temporal coverage": rainfall_coverage,
            "Validation status": f"{rainfall_metadata.get('verified_station_location_count', 'Unknown')} verified; remaining source coordinates unresolved",
            "Known limitations": rainfall_metadata.get("station_coordinate_limitation", "Source coordinate semantics are unresolved."),
        },
        {
            "Dataset": "Publicly reported waterlogging location references",
            "Original source": "; ".join(waterlogging_metadata.get("source_urls", [])),
            "Retrieved / source date": waterlogging_metadata.get("retrieved_on_utc_date", "Not recorded"),
            "Records / features": len(waterlogging),
            "Spatial coverage": _bbox_label(dict(zip(("south", "west", "north", "east"), waterlogging_metadata.get("displayed_reference_point_bbox_south_west_north_east", [])))),
            "Temporal coverage": waterlogging_metadata.get("temporal_coverage", "Not recorded"),
            "Validation status": "Approximate geocoded or sourced place references; not incident coordinates",
            "Known limitations": "Curated public reports, not an exhaustive official incident inventory; reported periods and location precision vary.",
        },
        {
            "Dataset": "Central Delhi pilot study anchors",
            "Original source": pilot_metadata.get("source", "Source not recorded"),
            "Retrieved / source date": pilot_metadata.get("geocoded_on_utc_date", "Not recorded"),
            "Records / features": len(pilot_geojson.get("features", [])),
            "Spatial coverage": pilot_bbox,
            "Temporal coverage": "Not applicable (geographic reference points)",
            "Validation status": "Geocoded study references with per-feature provenance and uncertainty",
            "Known limitations": "Study anchors define context; some are representative geocoder matches, not incident points. OSM-derived references require attribution.",
        },
        {
            "Dataset": "Original study-extent OSM snapshot",
            "Original source": original_osm_metadata.get("source", "OpenStreetMap contributors via Overpass API"),
            "Retrieved / source date": original_osm_metadata.get("download_date_utc", "Not recorded"),
            "Records / features": len(original_osm_features.get("features", [])),
            "Spatial coverage": _bbox_label(original_osm_metadata.get("query_bbox")),
            "Temporal coverage": original_osm_metadata.get("osm_data_timestamp", "Snapshot time not recorded"),
            "Validation status": "Community-mapped cached features; legacy extent",
            "Known limitations": "Not the current pilot extent; OSM is incomplete and not a verified underground inventory. © OpenStreetMap contributors; ODbL.",
        },
        {
            "Dataset": "Synthetic CSVs: demo_hotspots.csv, demo_drainage_segments.csv, demo_reports.csv",
            "Original source": "Local synthetic examples; no external source",
            "Retrieved / source date": "Not applicable; synthetic data",
            "Records / features": synthetic_rows,
            "Spatial coverage": "Synthetic demonstration extent; not real evidence",
            "Temporal coverage": "No real temporal coverage",
            "Validation status": "Explicitly synthetic; isolated in opt-in demonstration mode",
            "Known limitations": "Example values and candidate locations are not measured or observed conditions.",
        },
        {
            "Dataset": "Copernicus DEM GLO-30 elevation",
            "Original source": "Copernicus DEM (planned source)",
            "Retrieved / source date": "Not acquired",
            "Records / features": "Not loaded",
            "Spatial coverage": "Unknown; no raster file present",
            "Temporal coverage": "Not applicable / no local file",
            "Validation status": "Unavailable",
            "Known limitations": "No source raster has been acquired or checked for resolution, CRS, nodata, or coverage.",
        },
        {
            "Dataset": "ESA WorldCover 10 m 2021 land cover",
            "Original source": "ESA WorldCover (planned source)",
            "Retrieved / source date": "Not acquired",
            "Records / features": "Not loaded",
            "Spatial coverage": "Unknown; no raster file present",
            "Temporal coverage": "2021 product; no local file",
            "Validation status": "Unavailable",
            "Known limitations": "No source raster has been acquired or checked for resolution, CRS, nodata, or coverage.",
        },
    ]
    registry = pd.DataFrame(rows)
    # The column includes factual counts and explicit non-numeric states such
    # as “Not loaded”; stringify consistently for clean Streamlit rendering.
    registry["Records / features"] = registry["Records / features"].astype(str)
    return registry


def _coordinate_pairs(value: Any):
    if isinstance(value, (list, tuple)) and len(value) >= 2 and all(
        isinstance(number, (int, float)) for number in value[:2]
    ):
        yield value[:2]
    elif isinstance(value, (list, tuple)):
        for part in value:
            yield from _coordinate_pairs(part)


def count_invalid_osm_features(feature_collection: dict[str, Any]) -> int:
    """Count OSM features with absent or globally invalid coordinate pairs."""
    invalid_count = 0
    for feature in feature_collection.get("features", []):
        geometry = feature.get("geometry") or {}
        pairs = list(_coordinate_pairs(geometry.get("coordinates")))
        if not pairs or any(
            not math.isfinite(float(lon))
            or not math.isfinite(float(lat))
            or not -180 <= float(lon) <= 180
            or not -90 <= float(lat) <= 90
            for lon, lat in pairs
        ):
            invalid_count += 1
    return invalid_count


def build_quality_indicators(
    data_dir: Path,
    rainfall_metadata: dict[str, Any],
    waterlogging_records: pd.DataFrame,
    rainfall_stations: dict[str, Any],
    rainfall_observations: pd.DataFrame,
    osm_features: dict[str, Any],
) -> pd.DataFrame:
    """Return observed quality checks and preserve unknowns as explicit text."""
    from rainfall_analysis import station_observation_summary

    station_rows = rainfall_stations.get("features", [])
    verified_stations = sum(
        (feature.get("properties") or {}).get("coordinate_validation_status") == "verified"
        for feature in station_rows
    )
    unresolved_stations = sum(
        (feature.get("properties") or {}).get("coordinate_validation_status") == "unresolved"
        for feature in station_rows
    )
    raw_missing = 0
    raw_duplicates = 0
    for resource in rainfall_metadata["resource_metadata"]:
        raw = pd.read_csv(Path(data_dir) / resource["source_file"])
        raw_missing += int(raw.isna().sum().sum())
        raw_duplicates += int(raw.duplicated(["Station", "Data Acquisition Time"], keep=False).sum())
    processed_required_missing = int(
        rainfall_observations[["station_name", "source_timestamp", "timestamp_local_naive", "rainfall_mm"]]
        .isna()
        .sum()
        .sum()
    )
    gaps = station_observation_summary(rainfall_observations)
    gap_count = int(gaps["gaps_over_one_hour"].sum()) if not gaps.empty else 0
    longest_gap = gaps["longest_between_record_gap"].max() if not gaps.empty else None
    invalid_references = 0
    if {"latitude", "longitude"}.issubset(waterlogging_records.columns):
        lat = pd.to_numeric(waterlogging_records["latitude"], errors="coerce")
        lon = pd.to_numeric(waterlogging_records["longitude"], errors="coerce")
        invalid_references = int((lat.isna() | lon.isna() | ~lat.between(-90, 90) | ~lon.between(-180, 180)).sum())
    raw_station_invalid_range = 0
    for feature in station_rows:
        properties = feature.get("properties") or {}
        try:
            raw_lat = float(properties["raw_source_latitude"])
            raw_lon = float(properties["raw_source_longitude"])
            if not math.isfinite(raw_lat) or not math.isfinite(raw_lon) or not -90 <= raw_lat <= 90 or not -180 <= raw_lon <= 180:
                raw_station_invalid_range += 1
        except (KeyError, TypeError, ValueError):
            raw_station_invalid_range += 1

    checks = [
        ("NWIC source cells missing", f"{raw_missing:,}", "Across the two downloaded source CSVs; this does not mean unobserved hours are zero."),
        ("Processed observation required values missing", f"{processed_required_missing:,}", "Checks station name, preserved source timestamp, parsed timestamp, and rainfall reading; withheld station coordinates are reported separately."),
        ("Duplicate station/timestamp records", f"{raw_duplicates:,}", "Counts rows in repeated Station + Data Acquisition Time pairs in the raw source files."),
        ("Rainfall coordinate validation", f"{verified_stations} verified / {unresolved_stations} unresolved of {len(station_rows)} stations", "CRS, field order, and station identity remain unconfirmed; no station markers are plotted."),
        ("NWIC raw coordinate range", f"{raw_station_invalid_range} out of range / {len(station_rows)} station records", "Global numeric ranges only; passing this check does not resolve coordinate order, CRS, or station identity."),
        ("Rainfall CRS and coordinate order", "Unresolved", rainfall_metadata.get("coordinate_reference_system", "Not established by source metadata.")),
        ("Rainfall timezone", "Unknown", rainfall_metadata.get("timestamp_timezone", "Not stated by the source.")),
        ("Observation gaps over one hour", f"{gap_count:,}", f"Longest between-record gap: {longest_gap if longest_gap is not None else 'Unknown'}. A gap is not a zero reading."),
        ("Waterlogging reference completeness", f"{int(waterlogging_records.isna().sum().sum())} missing cells; {int(waterlogging_records.duplicated().sum())} duplicate rows", "Checks the five curated reference rows only; not a complete incident inventory."),
        ("Waterlogging reference coordinate range", f"{invalid_references} invalid / {len(waterlogging_records)} references", "Coordinates are approximate place references and do not mark exact incidents."),
        ("OSM geometry coordinate range", f"{count_invalid_osm_features(osm_features)} invalid / {len(osm_features.get('features', []))} features", "Global numeric coordinate range check only; does not validate physical position or asset status."),
        ("Elevation raster", "Not loaded", "Copernicus DEM is planned; no raster coverage or resolution can be reported."),
        ("Land-cover raster", "Not loaded", "ESA WorldCover is planned; no raster coverage or resolution can be reported."),
    ]
    return pd.DataFrame(checks, columns=["Indicator", "Observed result", "How to interpret it"])
