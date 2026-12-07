"""Schema-checked processing for NWIC Delhi telemetry rainfall CSVs."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

NWIC_DATASET_URL = (
    "https://nwdp.nwic.gov.in/dataset/"
    "rainfall-telemetry-hourly-delhi-surface-water-groundwater-department"
)
NWIC_2021_2025_RESOURCE_URL = (
    "https://nwdp.nwic.gov.in/dataset/c4fd33e4-73a9-47f7-ac61-e2053b9006e4/"
    "resource/2297dc90-dce1-420e-98ab-4f8855dfade7/download/"
    "rainfall_tel_hr_delhi_sw_gw_dl_2021_2025.csv"
)
NWIC_2026_2030_RESOURCE_URL = (
    "https://nwdp.nwic.gov.in/dataset/c4fd33e4-73a9-47f7-ac61-e2053b9006e4/"
    "resource/f044fbd1-bac2-4897-8a54-6437ef4b0c6e/download/"
    "rainfall_tel_hr_delhi_sw_gw_dl_2026_2030.csv"
)
PORTAL_UPDATED_UTC = "2026-12-04T00:31:00Z"
EVENT_GAP_HOURS = 6

REQUIRED_COLUMNS = {
    "SlNo",
    "Station",
    "Agency",
    "Latitude",
    "Longitude",
    "Data Acquisition Time",
    "Telemetry Hourly Rainfall (mm)",
}


def normalize_rainfall_frame(
    raw: pd.DataFrame, resource_period: str, source_file: str
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Validate the observed schema and make explicitly documented analysis columns."""
    missing_columns = sorted(REQUIRED_COLUMNS - set(raw.columns))
    if missing_columns:
        raise ValueError(f"Rainfall CSV is missing required source columns: {', '.join(missing_columns)}")

    source_latitude = pd.to_numeric(raw["Latitude"], errors="coerce")
    source_longitude = pd.to_numeric(raw["Longitude"], errors="coerce")
    if source_latitude.isna().any() or source_longitude.isna().any():
        raise ValueError("Source coordinate fields contain missing or non-numeric values")

    # The supplied NWIC file labels ~77° values Latitude and ~28° values Longitude.
    # Confirm the city-shaped ranges before correcting axis order; never guess by row.
    if source_latitude.between(60, 100).all() and source_longitude.between(0, 50).all():
        latitude = source_longitude
        longitude = source_latitude
        coordinate_note = (
            "The source's Latitude column contains 76.87–77.31 and Longitude contains "
            "28.54–28.80. These fall in longitude and latitude ranges respectively for Delhi; "
            "analysis latitude/longitude were reordered. Raw source columns are retained below. "
            "The source does not state a CRS, so EPSG:4326 remains an interpretation requiring confirmation."
        )
        coordinate_order = "source Latitude/Longitude labels appear swapped; normalized as latitude=source Longitude, longitude=source Latitude"
    elif source_latitude.between(0, 50).all() and source_longitude.between(60, 100).all():
        latitude = source_latitude
        longitude = source_longitude
        coordinate_note = "Source coordinate columns fall in ordinary latitude/longitude ranges; no axis swap applied. CRS is not specified by the source."
        coordinate_order = "as labelled"
    else:
        raise ValueError(
            "Coordinate values do not fit supported geographic ranges; refusing to map them without review"
        )

    if not latitude.between(28.0, 29.2).all() or not longitude.between(76.0, 78.0).all():
        raise ValueError("Normalized station coordinates fall outside the Delhi validation envelope")

    timestamp = pd.to_datetime(raw["Data Acquisition Time"], format="%d-%m-%Y %H:%M", errors="coerce")
    rainfall = pd.to_numeric(raw["Telemetry Hourly Rainfall (mm)"], errors="coerce")
    if timestamp.isna().any():
        raise ValueError("One or more source timestamps could not be parsed using day-month-year format")
    if rainfall.isna().any():
        raise ValueError("One or more source rainfall values are missing or non-numeric")
    if (rainfall < 0).any():
        raise ValueError("Rainfall values include a negative measurement")

    normalized = pd.DataFrame(
        {
            "source_file": source_file,
            "resource_period": resource_period,
            "source_row_number": pd.to_numeric(raw["SlNo"], errors="coerce"),
            "station_name": raw["Station"].astype(str).str.strip(),
            "agency": raw["Agency"].astype(str).str.strip(),
            "source_latitude_column": source_latitude,
            "source_longitude_column": source_longitude,
            "latitude": latitude,
            "longitude": longitude,
            "timestamp_local_naive": timestamp,
            "rainfall_mm": rainfall,
        }
    )
    if normalized["station_name"].eq("").any():
        raise ValueError("Rainfall CSV contains a blank station name")

    source_station_id_field = next(
        (column for column in raw.columns if column.strip().lower() in {"station id", "station_id", "station code", "station_code"}),
        None,
    )
    info = {
        "source_file": source_file,
        "resource_period_label": resource_period,
        "record_count": int(len(raw)),
        "station_count": int(normalized["station_name"].nunique()),
        "station_id_field": source_station_id_field,
        "station_names": sorted(normalized["station_name"].unique().tolist()),
        "temporal_coverage_start": timestamp.min().isoformat(sep=" "),
        "temporal_coverage_end": timestamp.max().isoformat(sep=" "),
        "missing_source_cell_count": int(raw.isna().sum().sum()),
        "duplicate_station_timestamp_count": int(normalized.duplicated(["station_name", "timestamp_local_naive"]).sum()),
        "rainfall_min_mm": float(rainfall.min()),
        "rainfall_max_mm": float(rainfall.max()),
        "coordinate_order_interpretation": coordinate_order,
        "coordinate_note": coordinate_note,
        "source_timezone": "Not stated in downloaded CSV; timestamps preserved as local naive values.",
        "source_crs": "Not stated in downloaded CSV; geographic interpretation is plausible but not independently confirmed.",
    }
    return normalized, info


def _daily_summary(observations: pd.DataFrame) -> pd.DataFrame:
    data = observations.copy()
    data["date"] = data["timestamp_local_naive"].dt.date.astype(str)
    data["hour_slot"] = data["timestamp_local_naive"].dt.floor("h")
    observed = data.groupby(["station_name", "date"], as_index=False).agg(
        observed_rainfall_sum_mm=("rainfall_mm", "sum"),
        received_records=("rainfall_mm", "size"),
        unique_hour_slots=("hour_slot", "nunique"),
    )
    rows: list[dict[str, Any]] = []
    for station, group in data.groupby("station_name", sort=True):
        first_day = group["timestamp_local_naive"].min().normalize()
        last_day = group["timestamp_local_naive"].max().normalize()
        daily_dates = pd.date_range(first_day, last_day, freq="D")
        station_observed = observed[observed["station_name"] == station].set_index("date")
        for day in daily_dates:
            day_text = day.date().isoformat()
            if day_text in station_observed.index:
                row = station_observed.loc[day_text].to_dict()
                rows.append({"station_name": station, "date": day_text, **row})
            else:
                rows.append(
                    {
                        "station_name": station,
                        "date": day_text,
                        "observed_rainfall_sum_mm": float("nan"),
                        "received_records": 0,
                        "unique_hour_slots": 0,
                    }
                )
    daily = pd.DataFrame.from_records(rows)
    daily["expected_hour_slots"] = 24
    daily["hour_slot_coverage_percent"] = (
        daily["unique_hour_slots"].clip(upper=24) / 24 * 100
    ).round(2)
    daily["daily_total_is_complete"] = daily["unique_hour_slots"] >= 24
    return daily


def _hourly_coverage(observations: pd.DataFrame) -> list[dict[str, Any]]:
    coverage = []
    for station, group in observations.groupby("station_name", sort=True):
        hours = group["timestamp_local_naive"].dt.floor("h")
        first_hour, last_hour = hours.min(), hours.max()
        expected = int((last_hour - first_hour).total_seconds() // 3600) + 1
        observed = int(hours.nunique())
        missing = max(expected - observed, 0)
        coverage.append(
            {
                "station_name": station,
                "first_observed_hour": first_hour.isoformat(sep=" "),
                "last_observed_hour": last_hour.isoformat(sep=" "),
                "received_records": int(len(group)),
                "unique_hour_slots_observed": observed,
                "expected_hour_slots_between_first_and_last": expected,
                "unobserved_hour_slots_in_that_span": missing,
                "hour_slot_coverage_percent_in_observed_span": round(observed / expected * 100, 4),
            }
        )
    return coverage


def _event_summary(observations: pd.DataFrame) -> pd.DataFrame:
    records: list[dict[str, Any]] = []
    for station, group in observations.groupby("station_name", sort=True):
        ordered = group.sort_values("timestamp_local_naive").copy()
        # A recorded zero ends a wet cluster. Missing hours do not become zeros.
        gap = ordered["timestamp_local_naive"].diff().dt.total_seconds().div(3600)
        ordered["cluster_number"] = (gap.isna() | gap.gt(EVENT_GAP_HOURS) | ordered["rainfall_mm"].le(0)).cumsum()
        positive = ordered[ordered["rainfall_mm"] > 0].copy()
        if positive.empty:
            continue
        for event_number, event in positive.groupby("cluster_number"):
            records.append(
                {
                    "station_name": station,
                    "event_number_within_station": int(event_number),
                    "event_start_local_naive": event["timestamp_local_naive"].min(),
                    "event_end_local_naive": event["timestamp_local_naive"].max(),
                    "observed_rainfall_sum_mm": float(event["rainfall_mm"].sum()),
                    "maximum_reported_reading_mm": float(event["rainfall_mm"].max()),
                    "positive_readings": int(len(event)),
                    "event_rule": f"Recorded positive observations; split when consecutive wet readings are more than {EVENT_GAP_HOURS} hours apart. Missing slots are unknown, not dry hours.",
                }
            )
    return pd.DataFrame.from_records(records)


def _station_collection(observations: pd.DataFrame) -> dict[str, Any]:
    features = []
    for station, group in observations.groupby("station_name", sort=True):
        coordinates = group[["longitude", "latitude"]].drop_duplicates()
        if len(coordinates) != 1:
            raise ValueError(f"Station {station!r} has inconsistent coordinates across records")
        row = group.iloc[0]
        longitude, latitude = coordinates.iloc[0].tolist()
        features.append(
            {
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": [float(longitude), float(latitude)]},
                "properties": {
                    "station_name": station,
                    "agency": row["agency"],
                    "station_id": None,
                    "station_id_status": "No station-ID field exists in the source CSV; grouped by station name only.",
                    "observation_count": int(len(group)),
                    "coverage_start": group["timestamp_local_naive"].min().isoformat(sep=" "),
                    "coverage_end": group["timestamp_local_naive"].max().isoformat(sep=" "),
                    "coordinates_from": "NWIC CSV Latitude/Longitude fields, reordered after geographic-range validation",
                    "coordinate_validation": "Plausible Delhi geographic position; source CRS not stated and requires confirmation.",
                },
            }
        )
    return {"type": "FeatureCollection", "features": features}


def process_rainfall_resources(
    data_dir: str | Path,
    retrieved_date_utc: str,
) -> dict[str, Any]:
    """Process both downloaded NWIC resources into observations and audit outputs."""
    data_dir = Path(data_dir)
    resources = [
        (
            "2021–2025 resource",
            "rainfall_telemetry_2021_2025.csv",
            NWIC_2021_2025_RESOURCE_URL,
        ),
        (
            "2026–2030 resource (observed records only)",
            "rainfall_telemetry_2026_2030.csv",
            NWIC_2026_2030_RESOURCE_URL,
        ),
    ]
    normalized_frames = []
    resource_metadata = []
    for label, filename, source_url in resources:
        raw = pd.read_csv(data_dir / filename)
        normalized, info = normalize_rainfall_frame(raw, label, filename)
        info.update(
            {
                "source_url": source_url,
                "dataset_page": NWIC_DATASET_URL,
                "downloaded_on_utc_date": retrieved_date_utc,
                "portal_last_updated_utc": PORTAL_UPDATED_UTC,
                "source_declared_period": label,
            }
        )
        normalized_frames.append(normalized)
        resource_metadata.append(info)

    observations = pd.concat(normalized_frames, ignore_index=True).sort_values(
        ["station_name", "timestamp_local_naive"]
    )
    daily = _daily_summary(observations)
    events = _event_summary(observations)
    stations = _station_collection(observations)

    observations.to_csv(data_dir / "rainfall_observations.csv", index=False, date_format="%Y-%m-%d %H:%M:%S")
    daily.to_csv(data_dir / "rainfall_daily_summary.csv", index=False)
    events.to_csv(data_dir / "rainfall_event_clusters.csv", index=False, date_format="%Y-%m-%d %H:%M:%S")
    (data_dir / "rainfall_stations.geojson").write_text(
        json.dumps(stations, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    rows_per_station = observations.groupby("station_name").size().to_dict()
    station_temporal_coverage = (
        observations.groupby("station_name")["timestamp_local_naive"]
        .agg(["min", "max"])
        .reset_index()
        .assign(
            min=lambda frame: frame["min"].map(lambda value: value.isoformat(sep=" ")),
            max=lambda frame: frame["max"].map(lambda value: value.isoformat(sep=" ")),
        )
        .to_dict(orient="records")
    )
    metadata = {
        "source": "Delhi Surface Water Ground Water Department via National Water Data Portal (NWIC)",
        "dataset_page": NWIC_DATASET_URL,
        "portal_last_updated_utc": PORTAL_UPDATED_UTC,
        "downloaded_on_utc_date": retrieved_date_utc,
        "resource_metadata": resource_metadata,
        "combined_observation_count": int(len(observations)),
        "station_count": int(observations["station_name"].nunique()),
        "station_names": sorted(observations["station_name"].unique().tolist()),
        "records_per_station": rows_per_station,
        "hourly_slot_coverage_by_station": _hourly_coverage(observations),
        "daily_summary_calendar_rows": int(len(daily)),
        "observed_temporal_coverage_start": observations["timestamp_local_naive"].min().isoformat(sep=" "),
        "observed_temporal_coverage_end": observations["timestamp_local_naive"].max().isoformat(sep=" "),
        "station_temporal_coverage": station_temporal_coverage,
        "missing_raw_cell_count": int(sum(item["missing_source_cell_count"] for item in resource_metadata)),
        "duplicate_station_timestamp_count": int(observations.duplicated(["station_name", "timestamp_local_naive"]).sum()),
        "station_id_field_present": any(item["station_id_field"] for item in resource_metadata),
        "station_id_limitation": "Neither downloaded CSV has a station-ID field. Station names are retained as labels and grouping keys; no ID was invented.",
        "timestamp_format_in_source": "DD-MM-YYYY HH:MM",
        "timestamp_timezone": "Not specified by the source; parsed timestamps remain naive and are not converted.",
        "rainfall_measurement_field": "Telemetry Hourly Rainfall (mm)",
        "rainfall_units": "mm as stated by NWIC column name",
        "coordinate_source_fields": ["Latitude", "Longitude"],
        "coordinate_axis_order_normalized": True,
        "coordinate_reference_system": "Not specified by source; values map plausibly to Delhi after axis reordering; confirmation from data producer is still needed.",
        "spatial_coverage_wgs84_interpreted": {
            "south": float(observations["latitude"].min()),
            "west": float(observations["longitude"].min()),
            "north": float(observations["latitude"].max()),
            "east": float(observations["longitude"].max()),
        },
        "estimated_temporal_completeness": "Daily/hour-slot completeness is reported from observed timestamps; missing hours are not filled with zero.",
        "event_cluster_rule": f"Positive readings grouped by station and split by a gap greater than {EVENT_GAP_HOURS} hours; these are computed clusters, not official storm/event labels.",
        "outputs": [
            "rainfall_observations.csv",
            "rainfall_daily_summary.csv",
            "rainfall_event_clusters.csv",
            "rainfall_stations.geojson",
            "rainfall_metadata.json",
        ],
    }
    (data_dir / "rainfall_metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return metadata
