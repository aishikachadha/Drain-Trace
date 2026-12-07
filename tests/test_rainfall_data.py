import pandas as pd

from rainfall_data import _daily_summary, _event_summary, normalize_rainfall_frame


def _raw_rows():
    return pd.DataFrame(
        {
            "SlNo": [1, 2, 3],
            "Station": ["Test station"] * 3,
            "Agency": ["Delhi SW GW"] * 3,
            "Latitude": [77.119038] * 3,
            "Longitude": [28.796799] * 3,
            "Data Acquisition Time": [
                "25-06-2023 14:30",
                "25-06-2023 15:30",
                "25-06-2023 23:30",
            ],
            "Telemetry Hourly Rainfall (mm)": [0.1, 1.5, 7.0],
        }
    )


def test_nwic_schema_is_normalized_without_inventing_station_ids():
    observations, metadata = normalize_rainfall_frame(
        _raw_rows(), "test source", "test.csv"
    )

    assert observations["latitude"].isna().all()
    assert observations["longitude"].isna().all()
    assert observations["source_latitude_column"].tolist() == [77.119038] * 3
    assert observations["source_longitude_column"].tolist() == [28.796799] * 3
    assert observations["source_timestamp"].tolist() == [
        "25-06-2023 14:30",
        "25-06-2023 15:30",
        "25-06-2023 23:30",
    ]
    assert metadata["station_id_field"] is None
    assert "unresolved" in metadata["coordinate_order_interpretation"]
    assert "no axis reordering" in metadata["coordinate_note"]


def test_raw_coordinate_fields_are_preserved_even_when_not_delhi_plausible():
    raw = _raw_rows()
    raw["Latitude"] = 5.0
    raw["Longitude"] = 5.0

    observations, metadata = normalize_rainfall_frame(raw, "test source", "test.csv")

    assert observations["source_latitude_column"].tolist() == [5.0] * 3
    assert observations["source_longitude_column"].tolist() == [5.0] * 3
    assert observations["latitude"].isna().all()
    assert observations["longitude"].isna().all()
    assert "unresolved" in metadata["coordinate_order_interpretation"]


def test_daily_coverage_keeps_unobserved_hours_missing():
    observations, _ = normalize_rainfall_frame(_raw_rows(), "test source", "test.csv")

    daily = _daily_summary(observations)
    first_day = daily.iloc[0]

    assert first_day["received_records"] == 3
    assert first_day["unique_hour_slots"] == 3
    assert first_day["hour_slot_coverage_percent"] == 12.5
    assert not first_day["daily_total_is_complete"]
    assert first_day["observed_rainfall_sum_mm"] == 8.6


def test_event_clusters_split_at_long_gaps_without_filling_them():
    raw = _raw_rows()
    raw.loc[2, "Data Acquisition Time"] = "26-06-2023 08:30"
    observations, _ = normalize_rainfall_frame(raw, "test source", "test.csv")

    events = _event_summary(observations)

    assert len(events) == 2
    assert events["positive_readings"].tolist() == [2, 1]
    assert events["observed_rainfall_sum_mm"].tolist() == [1.6, 7.0]
    assert "Missing slots are unknown" in events.iloc[0]["event_rule"]
