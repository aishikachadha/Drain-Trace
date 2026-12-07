import folium

from rainfall_station_map import (
    DELHI_MAP_CENTER,
    DELHI_MAP_ZOOM,
    make_rainfall_station_map,
    station_table_rows,
    validate_station_coordinates,
)


def _feature(status="unresolved", geometry=None):
    return {
        "type": "Feature",
        "geometry": geometry,
        "properties": {
            "station_name": "Example gauge",
            "station_id": None,
            "raw_source_latitude": 77.1,
            "raw_source_longitude": 28.6,
            "validated_latitude": None,
            "validated_longitude": None,
            "coordinate_validation_status": status,
            "observation_count": 3,
            "coverage_start": "2024-01-01 00:00:00",
            "coverage_end": "2024-01-01 02:00:00",
        },
    }


PILOT_BBOX = (28.60, 77.20, 28.65, 77.26)


def _descendants(element):
    for child in getattr(element, "_children", {}).values():
        yield child
        yield from _descendants(child)


def test_valid_delhi_ranges_are_verified_only_with_authoritative_metadata():
    result = validate_station_coordinates(
        28.63,
        77.23,
        source_crs_confirmed=True,
        coordinate_order_confirmed=True,
        authoritative_location_confirmed=True,
    )

    assert result["status"] == "verified"


def test_invalid_coordinate_values_are_rejected():
    result = validate_station_coordinates(91, 77.2)

    assert result["status"] == "invalid"


def test_delhi_plausible_values_remain_unresolved_without_source_confirmation():
    result = validate_station_coordinates(28.63, 77.23)

    assert result["status"] == "unresolved"
    assert "authoritative" in result["note"]


def test_map_is_delhi_centered_when_no_stations_are_verified():
    stations = {"features": []}

    station_map = make_rainfall_station_map(stations, PILOT_BBOX)

    assert station_map.location == list(DELHI_MAP_CENTER)
    assert station_map.options["zoom"] == DELHI_MAP_ZOOM
    assert station_map.options["minZoom"] == 6
    assert station_map.options["maxZoom"] == 18
    assert not any(isinstance(child, folium.CircleMarker) for child in _descendants(station_map))
    assert not any("fit_bounds" in str(child).lower() for child in station_map._children.values())


def test_invalid_or_unresolved_coordinates_cannot_create_world_scale_zoom():
    stations = {
        "features": [
            _feature("unresolved", {"type": "Point", "coordinates": [28.6, 77.1]}),
            _feature("invalid", {"type": "Point", "coordinates": [28.6, 77.1]}),
        ]
    }

    station_map = make_rainfall_station_map(stations, PILOT_BBOX)

    assert station_map.location == list(DELHI_MAP_CENTER)
    assert station_map.options["zoom"] == 10
    assert "fitBounds" not in station_map.get_root().render()
    assert not any(isinstance(child, folium.CircleMarker) for child in _descendants(station_map))


def test_station_table_keeps_unknown_position_and_extent_explicit():
    rows = station_table_rows({"features": [_feature()]}, PILOT_BBOX)

    assert rows[0]["Raw source Latitude"] == 77.1
    assert rows[0]["Raw source Longitude"] == 28.6
    assert rows[0]["Validated latitude"] == "Unknown"
    assert rows[0]["Validated longitude"] == "Unknown"
    assert rows[0]["Within current pilot extent"] == "Unknown — coordinates unresolved"


def test_verified_stations_are_separated_by_pilot_membership():
    inside = _feature("verified", {"type": "Point", "coordinates": [77.23, 28.63]})
    outside = _feature("verified", {"type": "Point", "coordinates": [77.30, 28.70]})
    inside["properties"]["station_name"] = "Inside pilot"
    outside["properties"]["station_name"] = "Outside pilot"

    station_map = make_rainfall_station_map({"features": [inside, outside]}, PILOT_BBOX)
    rows = station_table_rows({"features": [inside, outside]}, PILOT_BBOX)

    layer_counts = {
        group.layer_name: sum(isinstance(child, folium.CircleMarker) for child in group._children.values())
        for group in station_map._children.values()
        if isinstance(group, folium.FeatureGroup)
    }
    assert layer_counts["Verified station · inside Central Delhi pilot"] == 1
    assert layer_counts["Verified station · elsewhere in Delhi"] == 1
    assert [row["Within current pilot extent"] for row in rows] == ["Yes", "No — elsewhere in Delhi"]
