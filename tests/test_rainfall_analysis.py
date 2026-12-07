import pandas as pd
import pytest
from pathlib import Path

from rainfall_analysis import (
    ALL_STATIONS_LABEL,
    available_station_choices,
    data_quality_summary,
    filter_rainfall_observations,
    observed_statistics,
    observation_table,
    export_observations_csv,
    select_stations,
    station_observation_summary,
    validate_observation_schema,
)


def _observations():
    return pd.DataFrame(
        {
            "station_name": ["Alipur Store", "Alipur Store", "Dhansa_1"],
            "agency": ["Delhi SW GW"] * 3,
            "source_row_number": [11, 12, 21],
            "source_file": ["2021_2025.csv", "2021_2025.csv", "2026_2030.csv"],
            "source_timestamp": [
                "01-01-2024 00:00",
                "01-01-2024 02:00",
                "02-01-2024 01:00",
            ],
            "timestamp_local_naive": pd.to_datetime(
                ["2024-01-01 00:00", "2024-01-01 02:00", "2024-01-02 01:00"]
            ),
            "rainfall_mm": [1.0, 3.0, 2.0],
            "source_latitude_column": [77.1, 77.1, 76.9],
            "source_longitude_column": [28.7, 28.7, 28.5],
        }
    )


def test_station_choices_include_all_and_preserve_source_station_names():
    observations = _observations()

    assert available_station_choices(observations) == [
        ALL_STATIONS_LABEL,
        "Alipur Store",
        "Dhansa_1",
    ]
    assert select_stations(observations, ["Dhansa_1"]).station_name.tolist() == ["Dhansa_1"]
    assert select_stations(observations, "Dhansa_1").station_name.tolist() == ["Dhansa_1"]
    assert len(select_stations(observations, [ALL_STATIONS_LABEL])) == 3


def test_date_filter_is_inclusive_and_preserves_source_values():
    observations = _observations()

    filtered = filter_rainfall_observations(
        observations, ["Alipur Store"], pd.Timestamp("2024-01-01").date(), pd.Timestamp("2024-01-01").date()
    )

    assert filtered.source_timestamp.tolist() == ["01-01-2024 00:00", "01-01-2024 02:00"]
    assert filtered.station_name.tolist() == ["Alipur Store", "Alipur Store"]
    assert filtered.source_row_number.tolist() == [11, 12]
    assert filtered.source_latitude_column.tolist() == [77.1, 77.1]


def test_observed_statistics_use_records_only():
    stats = observed_statistics(_observations())

    assert stats["observation_count"] == 3
    assert stats["station_count"] == 2
    assert stats["maximum_rainfall_mm"] == 3.0
    assert stats["median_rainfall_mm"] == 2.0
    assert stats["mean_rainfall_mm"] == 2.0
    assert str(stats["first_timestamp"]) == "2024-01-01 00:00:00"
    assert str(stats["last_timestamp"]) == "2024-01-02 01:00:00"


def test_missing_values_and_duplicate_station_timestamps_are_reported():
    observations = _observations()
    duplicate = observations.iloc[[0]].copy()
    observations.loc[2, "rainfall_mm"] = float("nan")
    observations = pd.concat([observations, duplicate], ignore_index=True)

    quality = data_quality_summary(observations)
    stats = observed_statistics(observations)

    assert quality["missing_required_values"] == 1
    assert quality["duplicate_full_rows"] == 2
    assert quality["duplicate_station_timestamp_rows"] == 2
    assert stats["missing_rainfall_values"] == 1
    assert stats["maximum_rainfall_mm"] == 3.0


def test_between_record_gaps_are_described_without_creating_values():
    summary = station_observation_summary(_observations()).set_index("station_name")

    assert summary.loc["Alipur Store", "gaps_over_one_hour"] == 1
    assert summary.loc["Alipur Store", "longest_between_record_gap"].total_seconds() == 7200
    assert pd.isna(summary.loc["Dhansa_1", "longest_between_record_gap"])


def test_empty_station_selection_returns_empty_unknown_statistics():
    observations = _observations()

    filtered = filter_rainfall_observations(
        observations, [], pd.Timestamp("2024-01-01").date(), pd.Timestamp("2024-01-02").date()
    )
    stats = observed_statistics(filtered)

    assert filtered.empty
    assert stats["observation_count"] == 0
    assert stats["station_count"] == 0
    assert stats["maximum_rainfall_mm"] is None
    assert stats["mean_rainfall_mm"] is None


def test_empty_date_range_does_not_return_rows():
    filtered = filter_rainfall_observations(
        _observations(),
        [ALL_STATIONS_LABEL],
        pd.Timestamp("2024-01-03").date(),
        pd.Timestamp("2024-01-02").date(),
    )

    assert filtered.empty


@pytest.mark.parametrize(
    "selection,start,end,expected_count",
    [
        ([ALL_STATIONS_LABEL], "2024-01-01", "2024-01-02", 3),
        (["Alipur Store"], "2024-01-01", "2024-01-02", 2),
        (["Alipur Store", "Dhansa_1"], "2024-01-01", "2024-01-02", 3),
        ([ALL_STATIONS_LABEL], "2024-01-01", "2024-01-01", 2),
        ([ALL_STATIONS_LABEL], "2024-01-03", "2024-01-03", 0),
    ],
)
def test_filtered_table_keeps_required_source_columns(selection, start, end, expected_count):
    filtered = filter_rainfall_observations(
        _observations(), selection, pd.Timestamp(start).date(), pd.Timestamp(end).date()
    )

    table = observation_table(filtered)

    assert len(table) == expected_count
    assert "Source timestamp (timezone unspecified)" in table.columns
    assert "Station name (source)" in table.columns
    assert list(filtered.columns) == list(_observations().columns)
    if not filtered.empty:
        assert table["Source timestamp (timezone unspecified)"].tolist() == filtered[
            "source_timestamp"
        ].tolist()


def test_csv_export_matches_filtered_rows_and_preserves_source_timestamp():
    filtered = filter_rainfall_observations(
        _observations(), ["Alipur Store"], pd.Timestamp("2024-01-01").date(), pd.Timestamp("2024-01-01").date()
    )

    exported = pd.read_csv(pd.io.common.BytesIO(export_observations_csv(filtered)))

    assert exported["source_timestamp"].tolist() == ["01-01-2024 00:00", "01-01-2024 02:00"]
    assert exported["station_name"].tolist() == ["Alipur Store", "Alipur Store"]
    assert exported["source_row_number"].tolist() == [11, 12]


def test_missing_source_timestamp_is_reported_instead_of_fabricated():
    observations = _observations().drop(columns="source_timestamp")

    with pytest.raises(ValueError, match="source_timestamp"):
        validate_observation_schema(observations)


def test_app_renders_rainfall_analysis_table_and_download():
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file(Path(__file__).parents[1] / "app.py", default_timeout=30).run()
    assert not app.exception

    dataframes = app.dataframe
    observation_view = next(
        frame.value for frame in dataframes
        if "Source timestamp (timezone unspecified)" in frame.value.columns
    )
    assert len(observation_view) == 1180
    assert app.get("download_button")
