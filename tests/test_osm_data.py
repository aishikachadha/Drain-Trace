import requests

from osm_data import (
    _download_overpass,
    _cache_paths,
    bbox_from_dataframes,
    bbox_from_point_geojson,
    load_osm_data,
    overpass_to_geojson,
)


def test_original_demo_id_reuses_the_existing_legacy_cache(tmp_path):
    assert _cache_paths(tmp_path, "original_demo") == (
        tmp_path / "osm_features.geojson",
        tmp_path / "osm_metadata.json",
    )


def test_overpass_geometries_convert_to_geojson():
    payload = {
        "elements": [
            {
                "type": "node", "id": 12, "lat": 28.6, "lon": 77.2,
                "tags": {"man_made": "manhole", "manhole": "drain"},
            },
            {
                "type": "way", "id": 34, "tags": {"waterway": "ditch"},
                "geometry": [{"lat": 28.6, "lon": 77.2}, {"lat": 28.61, "lon": 77.21}],
            },
            {
                "type": "relation", "id": 56, "tags": {"waterway": "river"},
                "members": [
                    {"type": "way", "geometry": [{"lat": 28.6, "lon": 77.2}, {"lat": 28.61, "lon": 77.21}]},
                    {"type": "way", "geometry": [{"lat": 28.61, "lon": 77.21}, {"lat": 28.62, "lon": 77.22}]},
                ],
            },
        ]
    }

    result = overpass_to_geojson(payload)

    assert result["type"] == "FeatureCollection"
    assert len(result["features"]) == 3
    assert result["features"][0]["geometry"] == {"type": "Point", "coordinates": [77.2, 28.6]}
    assert result["features"][1]["geometry"]["type"] == "LineString"
    assert result["features"][2]["geometry"]["type"] == "MultiLineString"
    assert result["features"][0]["properties"]["community_mapped"] is True


def test_empty_overpass_response_returns_empty_feature_collection():
    assert overpass_to_geojson({"elements": []}) == {"type": "FeatureCollection", "features": []}


def test_empty_api_result_is_cached_with_metadata(tmp_path, monkeypatch):
    class EmptyResponse:
        status_code = 200
        headers = {}

        @staticmethod
        def raise_for_status():
            return None

        @staticmethod
        def json():
            return {"elements": []}

    monkeypatch.setattr("osm_data.requests.post", lambda *args, **kwargs: EmptyResponse())
    bbox = (28.59, 77.19, 28.65, 77.25)

    result, metadata, error = load_osm_data(bbox, tmp_path)

    assert result == {"type": "FeatureCollection", "features": []}
    assert metadata["feature_count"] == 0
    assert metadata["query_bbox"]["south"] == bbox[0]
    assert error is None
    assert (tmp_path / "osm_features.geojson").is_file()
    assert (tmp_path / "osm_metadata.json").is_file()

    def unexpected_request(*args, **kwargs):
        raise AssertionError("Cached OSM data should avoid another API request")

    monkeypatch.setattr("osm_data.requests.post", unexpected_request)
    cached_result, cached_metadata, cached_error = load_osm_data(bbox, tmp_path)
    assert cached_result == result
    assert cached_metadata == metadata
    assert cached_error is None


def test_timeout_without_cache_returns_empty_data_and_error(tmp_path, monkeypatch):
    def timeout(*args, **kwargs):
        raise requests.Timeout("test timeout")

    monkeypatch.setattr("osm_data.requests.post", timeout)
    monkeypatch.setattr("osm_data.time.sleep", lambda _: None)

    result, metadata, error = load_osm_data((28.59, 77.19, 28.65, 77.25), tmp_path)

    assert result == {"type": "FeatureCollection", "features": []}
    assert metadata is None
    assert "could not be retrieved" in error


def test_study_area_bounds_are_derived_from_existing_map_data():
    import pandas as pd

    hotspots = pd.DataFrame({"lat": [28.60, 28.64], "lon": [77.20, 77.24]})
    reports = pd.DataFrame({"lat": [28.59], "lon": [77.25]})
    segments = pd.DataFrame(
        {"start_lat": [28.61], "end_lat": [28.65], "start_lon": [77.19], "end_lon": [77.22]}
    )
    assert bbox_from_dataframes(hotspots, segments, reports) == (28.59, 77.19, 28.65, 77.25)


def test_central_pilot_bbox_covers_every_geocoded_reference():
    import json
    from pathlib import Path

    path = Path(__file__).parents[1] / "data" / "pilot_study_locations.geojson"
    locations = json.loads(path.read_text(encoding="utf-8"))
    south, west, north, east = bbox_from_point_geojson(locations, padding_meters=1000)

    assert len(locations["features"]) == 6
    for feature in locations["features"]:
        lon, lat = feature["geometry"]["coordinates"]
        assert south <= lat <= north
        assert west <= lon <= east


def test_overpass_retries_transient_gateway_error(monkeypatch):
    class Response:
        def __init__(self, status_code):
            self.status_code = status_code
            self.headers = {}

        def raise_for_status(self):
            if self.status_code >= 400:
                raise requests.HTTPError(f"HTTP {self.status_code}")

        @staticmethod
        def json():
            return {"elements": []}

    responses = iter([Response(502), Response(200)])
    monkeypatch.setattr("osm_data.requests.post", lambda *args, **kwargs: next(responses))
    monkeypatch.setattr("osm_data.time.sleep", lambda _: None)

    assert _download_overpass((28.6, 77.2, 28.7, 77.3), timeout=5) == {"elements": []}
