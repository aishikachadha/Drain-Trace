import json
from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest

from data_audit import build_dataset_registry, build_quality_indicators, count_invalid_osm_features


DATA = Path(__file__).parents[1] / "data"
APP = Path(__file__).parents[1] / "app.py"


def _inputs():
    rainfall_metadata = json.loads((DATA / "rainfall_metadata.json").read_text(encoding="utf-8"))
    waterlogging_metadata = json.loads((DATA / "waterlogging_metadata.json").read_text(encoding="utf-8"))
    stations = json.loads((DATA / "rainfall_stations.geojson").read_text(encoding="utf-8"))
    osm_features = json.loads((DATA / "osm_features_central_delhi_pilot.geojson").read_text(encoding="utf-8"))
    osm_metadata = json.loads((DATA / "osm_metadata_central_delhi_pilot.json").read_text(encoding="utf-8"))
    observations = pd.read_csv(DATA / "rainfall_observations.csv", parse_dates=["timestamp_local_naive"])
    waterlogging = pd.read_csv(DATA / "waterlogging_evidence.csv")
    return rainfall_metadata, waterlogging_metadata, stations, osm_features, osm_metadata, observations, waterlogging


def test_registry_counts_match_current_files_and_metadata():
    rainfall, waterlogging_metadata, stations, _osm, osm_metadata, observations, _records = _inputs()

    osm_features = json.loads((DATA / "osm_features_central_delhi_pilot.geojson").read_text(encoding="utf-8"))
    registry = build_dataset_registry(DATA, osm_features, osm_metadata, rainfall, waterlogging_metadata).set_index("Dataset")

    assert registry.loc["Community-mapped OSM features · selected map area", "Records / features"] == "3192"
    assert registry.loc["Processed NWIC rainfall observations", "Records / features"] == str(len(observations)) == "1180"
    assert registry.loc["Publicly reported waterlogging location references", "Records / features"] == "5"
    assert registry.loc["NWIC rainfall station location records", "Records / features"] == str(len(stations["features"])) == "6"
    assert registry.loc["Synthetic CSVs: demo_hotspots.csv, demo_drainage_segments.csv, demo_reports.csv", "Records / features"] == "18"
    assert registry.loc["Legacy NWIC daily summary (derived)", "Records / features"] == "6799"
    assert registry.loc["Legacy NWIC event clusters (derived)", "Records / features"] == "509"
    assert registry.loc["Copernicus DEM GLO-30 elevation", "Validation status"] == "Unavailable"
    assert registry.loc["ESA WorldCover 10 m 2021 land cover", "Records / features"] == "Not loaded"


def test_quality_indicators_keep_unresolved_and_unavailable_values_explicit():
    rainfall, _water_meta, stations, osm, _osm_meta, observations, waterlogging = _inputs()

    checks = build_quality_indicators(DATA, rainfall, waterlogging, stations, observations, osm).set_index("Indicator")

    assert checks.loc["NWIC source cells missing", "Observed result"] == "0"
    assert checks.loc["Duplicate station/timestamp records", "Observed result"] == "0"
    assert checks.loc["Rainfall coordinate validation", "Observed result"] == "0 verified / 6 unresolved of 6 stations"
    assert checks.loc["NWIC raw coordinate range", "Observed result"] == "0 out of range / 6 station records"
    assert checks.loc["Rainfall timezone", "Observed result"] == "Unknown"
    assert checks.loc["Observation gaps over one hour", "Observed result"] == "747"
    assert checks.loc["Waterlogging reference coordinate range", "Observed result"] == "0 invalid / 5 references"
    assert checks.loc["Elevation raster", "Observed result"] == "Not loaded"
    assert count_invalid_osm_features(osm) == 0


def test_audit_tab_renders_file_backed_registry_and_quality_results():
    app = AppTest.from_file(APP, default_timeout=45).run()
    assert not app.exception

    tables = [item.value for item in app.dataframe]
    registry = next(table for table in tables if "Dataset" in table.columns and "Records / features" in table.columns)
    quality = next(table for table in tables if "Indicator" in table.columns and "Observed result" in table.columns)
    rainfall_count = registry.loc[registry["Dataset"] == "Processed NWIC rainfall observations", "Records / features"].iloc[0]
    assert rainfall_count == "1180"
    assert quality.loc[quality["Indicator"] == "Rainfall timezone", "Observed result"].iloc[0] == "Unknown"


def test_real_and_synthetic_modes_both_render_without_exceptions():
    app = AppTest.from_file(APP, default_timeout=45).run()
    assert not app.exception

    mode_radio = next(radio for radio in app.radio if radio.label == "Choose data mode")
    mode_radio.set_value("Synthetic demonstration mode").run()

    assert not app.exception
    assert any("SYNTHETIC DEMONSTRATION MODE" in str(item.value) for item in app.warning)
