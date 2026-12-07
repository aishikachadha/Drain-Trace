import json
import ast
from pathlib import Path

import pandas as pd

from osm_data import bbox_from_point_geojson, load_osm_data


DATA = Path(__file__).parents[1] / "data"
PROJECT = DATA.parent


def _bbox():
    pilot = json.loads((DATA / "pilot_study_locations.geojson").read_text(encoding="utf-8"))
    return bbox_from_point_geojson(pilot, padding_meters=1000)


def _coordinate_pairs(value):
    if isinstance(value, (list, tuple)) and len(value) >= 2 and all(
        isinstance(number, (int, float)) for number in value[:2]
    ):
        yield value[:2]
    elif isinstance(value, (list, tuple)):
        for part in value:
            yield from _coordinate_pairs(part)


def test_sourced_pilot_and_waterlogging_references_overlap_pilot_extent():
    south, west, north, east = _bbox()
    pilot = json.loads((DATA / "pilot_study_locations.geojson").read_text(encoding="utf-8"))
    for feature in pilot["features"]:
        longitude, latitude = feature["geometry"]["coordinates"]
        assert south <= latitude <= north
        assert west <= longitude <= east

    reports = pd.read_csv(DATA / "waterlogging_evidence.csv")
    inside = reports.latitude.between(south, north) & reports.longitude.between(west, east)
    assert len(reports) == 5
    assert inside.all()
    assert not reports["incident_date_available"].astype(bool).any()


def test_osm_pilot_cache_matches_requested_extent_and_intersects_it():
    south, west, north, east = _bbox()
    metadata = json.loads(
        (DATA / "osm_metadata_central_delhi_pilot.json").read_text(encoding="utf-8")
    )
    features = json.loads(
        (DATA / "osm_features_central_delhi_pilot.geojson").read_text(encoding="utf-8")
    )
    assert metadata["source"] == "OpenStreetMap contributors via Overpass API"
    assert metadata["feature_count"] == len(features["features"])
    query = metadata["query_bbox"]
    assert [query["south"], query["west"], query["north"], query["east"]] == [
        south, west, north, east
    ]

    for feature in features["features"]:
        coordinates = list(_coordinate_pairs(feature["geometry"]["coordinates"]))
        assert coordinates
        longitudes = [point[0] for point in coordinates]
        latitudes = [point[1] for point in coordinates]
        # Overpass may return a full line that crosses the query area. Its
        # complete geometry need not be clipped to the bounding rectangle.
        assert min(latitudes) <= north and max(latitudes) >= south
        assert min(longitudes) <= east and max(longitudes) >= west


def test_existing_pilot_cache_is_used_without_an_api_request(monkeypatch):
    south, west, north, east = _bbox()

    def unexpected_request(*args, **kwargs):
        raise AssertionError("A valid local OSM cache should avoid another API request")

    monkeypatch.setattr("osm_data.requests.post", unexpected_request)
    collection, metadata, error = load_osm_data(
        (south, west, north, east), DATA, cache_id="central_delhi_pilot"
    )
    assert len(collection["features"]) == metadata["feature_count"]
    assert metadata["feature_count"] > 0
    assert metadata["cache_id"] == "central_delhi_pilot"
    assert error is None


def test_rainfall_station_locations_remain_unresolved_and_unmapped():
    metadata = json.loads((DATA / "rainfall_metadata.json").read_text(encoding="utf-8"))
    stations = json.loads((DATA / "rainfall_stations.geojson").read_text(encoding="utf-8"))

    assert metadata["station_count"] == 6
    assert "not specified" in metadata["coordinate_reference_system"].lower()
    for station in stations["features"]:
        props = station["properties"]
        assert station["geometry"] is None
        assert props["coordinate_validation_status"] == "unresolved"
        assert props["raw_source_latitude"] is not None
        assert props["raw_source_longitude"] is not None
        assert props["validated_latitude"] is None
        assert props["validated_longitude"] is None
    assert metadata["verified_station_location_count"] == 0


def test_audit_snapshot_documents_unacquired_rasters():
    report = (DATA / "data_audit_report.md").read_text(encoding="utf-8")
    assert "No raster file" in report
    assert "No rainfall station point is currently verified" in report
    assert "not ground-verified" in report


def test_dashboard_basemap_is_explicit_openstreetmap_without_cartodb():
    import folium

    app_path = PROJECT / "app.py"
    syntax_tree = ast.parse(app_path.read_text(encoding="utf-8"))
    helper_nodes = [
        node for node in syntax_tree.body
        if (isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name)
            and target.id in {"OSM_TILE_URL", "OSM_TILE_ATTRIBUTION"}
            for target in node.targets
        )) or (isinstance(node, ast.FunctionDef) and node.name == "make_osm_base_map")
    ]
    helper_namespace = {"folium": folium}
    exec(compile(ast.Module(body=helper_nodes, type_ignores=[]), str(app_path), "exec"), helper_namespace)

    map_view = helper_namespace["make_osm_base_map"]([28.63, 77.23], zoom_start=12)
    rendered_html = map_view.get_root().render().lower()

    assert "tile.openstreetmap.org" in rendered_html
    assert "openstreetmap contributors" in rendered_html
    assert "cartodb" not in rendered_html
    tile_layers = [child for child in map_view._children.values() if isinstance(child, folium.raster_layers.TileLayer)]
    assert len(tile_layers) == 1
    assert tile_layers[0].show
