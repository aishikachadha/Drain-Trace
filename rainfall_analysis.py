"""Small, testable helpers for describing observed rainfall records."""

from __future__ import annotations

from datetime import date
from typing import Any, Iterable

import pandas as pd

ALL_STATIONS_LABEL = "All available stations"
TIMESTAMP_COLUMN = "timestamp_local_naive"
STATION_COLUMN = "station_name"
RAIN_COLUMN = "rainfall_mm"
OBSERVATION_TABLE_COLUMNS = [
    STATION_COLUMN,
    "agency",
    "source_row_number",
    "source_timestamp",
    RAIN_COLUMN,
    "source_file",
    "source_latitude_column",
    "source_longitude_column",
]


def validate_observation_schema(observations: pd.DataFrame) -> None:
    """Fail clearly when the processed dataset lacks a column used by the view."""
    required = {
        STATION_COLUMN,
        TIMESTAMP_COLUMN,
        RAIN_COLUMN,
        *OBSERVATION_TABLE_COLUMNS,
    }
    missing = sorted(required - set(observations.columns))
    if missing:
        raise ValueError(
            "Processed rainfall observations are missing required columns: "
            + ", ".join(missing)
            + ". Reprocess the NWIC source CSVs with rainfall_data.py; values will not be fabricated."
        )


def observation_table(observations: pd.DataFrame) -> pd.DataFrame:
    """Build the readable table from a schema-validated filtered dataset."""
    validate_observation_schema(observations)
    table = observations.loc[:, OBSERVATION_TABLE_COLUMNS].copy()
    return table.rename(
        columns={
            STATION_COLUMN: "Station name (source)",
            "agency": "Agency (source)",
            "source_row_number": "Source row number (SlNo)",
            "source_timestamp": "Source timestamp (timezone unspecified)",
            RAIN_COLUMN: "Recorded rainfall (mm)",
            "source_file": "Source file",
            "source_latitude_column": "Raw source Latitude",
            "source_longitude_column": "Raw source Longitude",
        }
    )


def export_observations_csv(observations: pd.DataFrame) -> bytes:
    """Export the same filtered rows and source columns shown in the table."""
    validate_observation_schema(observations)
    return observations.to_csv(index=False).encode("utf-8")


def available_station_choices(observations: pd.DataFrame) -> list[str]:
    """Return an all-stations option plus the exact names present in the data."""
    names = observations[STATION_COLUMN].dropna().astype(str).unique().tolist()
    return [ALL_STATIONS_LABEL, *sorted(names)]


def select_stations(
    observations: pd.DataFrame, selection: Iterable[str] | None
) -> pd.DataFrame:
    """Filter by selected station names; an empty selection returns no rows."""
    selected = [selection] if isinstance(selection, str) else list(selection or [])
    if ALL_STATIONS_LABEL in selected:
        return observations.copy()
    if not selected:
        return observations.iloc[0:0].copy()
    return observations[observations[STATION_COLUMN].isin(selected)].copy()


def filter_observations_by_date(
    observations: pd.DataFrame,
    start_date: date | None,
    end_date: date | None,
) -> pd.DataFrame:
    """Filter inclusive calendar dates without changing source timestamps."""
    if start_date is None or end_date is None or start_date > end_date:
        return observations.iloc[0:0].copy()
    timestamps = pd.to_datetime(observations[TIMESTAMP_COLUMN], errors="coerce")
    dates = timestamps.dt.date
    mask = dates.ge(start_date) & dates.le(end_date)
    return observations.loc[mask].copy()


def filter_rainfall_observations(
    observations: pd.DataFrame,
    selected_stations: Iterable[str] | None,
    start_date: date | None,
    end_date: date | None,
) -> pd.DataFrame:
    """Apply station and inclusive date filters while preserving every source column."""
    selected = select_stations(observations, selected_stations)
    filtered = filter_observations_by_date(selected, start_date, end_date)
    return filtered.sort_values(
        [STATION_COLUMN, TIMESTAMP_COLUMN],
        kind="stable",
        key=lambda values: pd.to_datetime(values, errors="coerce")
        if values.name == TIMESTAMP_COLUMN
        else values,
    )


def observed_statistics(observations: pd.DataFrame) -> dict[str, Any]:
    """Summarize recorded values only; empty or missing values remain unknown."""
    if observations.empty:
        return {
            "observation_count": 0,
            "station_count": 0,
            "maximum_rainfall_mm": None,
            "median_rainfall_mm": None,
            "mean_rainfall_mm": None,
            "first_timestamp": None,
            "last_timestamp": None,
            "missing_rainfall_values": 0,
        }

    rainfall = pd.to_numeric(observations[RAIN_COLUMN], errors="coerce")
    valid_rainfall = rainfall.dropna()
    timestamps = pd.to_datetime(observations[TIMESTAMP_COLUMN], errors="coerce").dropna()
    return {
        "observation_count": int(len(observations)),
        "station_count": int(observations[STATION_COLUMN].nunique(dropna=True)),
        "maximum_rainfall_mm": float(valid_rainfall.max()) if not valid_rainfall.empty else None,
        "median_rainfall_mm": float(valid_rainfall.median()) if not valid_rainfall.empty else None,
        "mean_rainfall_mm": float(valid_rainfall.mean()) if not valid_rainfall.empty else None,
        "first_timestamp": timestamps.min() if not timestamps.empty else None,
        "last_timestamp": timestamps.max() if not timestamps.empty else None,
        "missing_rainfall_values": int(rainfall.isna().sum()),
    }


def station_observation_summary(observations: pd.DataFrame) -> pd.DataFrame:
    """Describe record counts, coverage, and long between-record gaps by station."""
    records: list[dict[str, Any]] = []
    for station, group in observations.groupby(STATION_COLUMN, sort=True, dropna=True):
        timestamps = pd.to_datetime(group[TIMESTAMP_COLUMN], errors="coerce").dropna().sort_values()
        intervals = timestamps.diff().dropna()
        interval_seconds = intervals.dt.total_seconds()
        long_intervals_seconds = interval_seconds[interval_seconds > 3600]
        longest_gap = (
            pd.to_timedelta(float(long_intervals_seconds.max()), unit="s")
            if not long_intervals_seconds.empty
            else None
        )
        records.append(
            {
                "station_name": station,
                "observation_count": int(len(group)),
                "first_timestamp": timestamps.iloc[0] if not timestamps.empty else None,
                "last_timestamp": timestamps.iloc[-1] if not timestamps.empty else None,
                "gaps_over_one_hour": int(len(long_intervals_seconds)),
                "longest_between_record_gap": longest_gap,
            }
        )
    return pd.DataFrame.from_records(
        records,
        columns=[
            "station_name",
            "observation_count",
            "first_timestamp",
            "last_timestamp",
            "gaps_over_one_hour",
            "longest_between_record_gap",
        ],
    )


def data_quality_summary(observations: pd.DataFrame) -> dict[str, Any]:
    """Count actual missing fields and duplicate rows/timestamps, without filling gaps."""
    required_fields = [STATION_COLUMN, TIMESTAMP_COLUMN, RAIN_COLUMN]
    missing_required_values = int(observations[required_fields].isna().sum().sum())
    duplicate_timestamps = int(
        observations.duplicated([STATION_COLUMN, TIMESTAMP_COLUMN], keep=False).sum()
    )
    return {
        "observation_count": int(len(observations)),
        "missing_required_values": missing_required_values,
        "duplicate_full_rows": int(observations.duplicated(keep=False).sum()),
        "duplicate_station_timestamp_rows": duplicate_timestamps,
        "station_gaps": station_observation_summary(observations),
    }
