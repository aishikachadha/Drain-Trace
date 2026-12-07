"""Conservative station-coordinate validation and Delhi-focused map helpers."""

from __future__ import annotations

import html
import math
from typing import Any

import folium

DELHI_MAP_CENTER = (28.6139, 77.2090)
DELHI_MAP_ZOOM = 10
DELHI_GEOGRAPHIC_ENVELOPE = (28.0, 29.2, 76.0, 78.0)  # south, north, west, east


def validate_station_coordinates(
    latitude: Any,
    longitude: Any,
    *,
    source_crs_confirmed: bool = False,
    coordinate_order_confirmed: bool = False,
    authoritative_location_confirmed: bool = False,
) -> dict[str, str]:
    """Only verify a Delhi point when its values and provenance are established.

    Plausible coordinate ranges alone are insufficient: the caller must have
    authoritative confirmation of the CRS, field order, and station location.
    """
    try:
        lat = float(latitude)
        lon = float(longitude)
    except (TypeError, ValueError):
        return {
            "status": "invalid",
            "note": "Coordinate values are missing or not numeric.",
        }

    if not math.isfinite(lat) or not math.isfinite(lon) or not (-90 <= lat <= 90) or not (-180 <= lon <= 180):
        return {
            "status": "invalid",
            "note": "Values are outside valid WGS 84 latitude/longitude ranges.",
        }

    south, north, west, east = DELHI_GEOGRAPHIC_ENVELOPE
    if not (south <= lat <= north and west <= lon <= east):
        return {
            "status": "unresolved",
            "note": "Values interpreted in the source field order do not locate the station in Delhi; CRS/order are unconfirmed.",
        }

    if not (source_crs_confirmed and coordinate_order_confirmed and authoritative_location_confirmed):
        return {
            "status": "unresolved",
            "note": "Delhi-plausible values are not verified without authoritative CRS, field-order, and station-location confirmation.",
        }

    return {"status": "verified", "note": "Authoritative station coordinates and coordinate reference are confirmed."}


def make_rainfall_station_map(
    stations: dict[str, Any],
    pilot_bbox: tuple[float, float, float, float],
    base_map_factory=None,
) -> folium.Map:
    """Build a fixed Delhi view and add only stations explicitly marked verified."""
    if base_map_factory is None:
        station_map = folium.Map(
            location=DELHI_MAP_CENTER,
            zoom_start=DELHI_MAP_ZOOM,
            min_zoom=6,
            max_zoom=18,
            control_scale=True,
        )
    else:
        station_map = base_map_factory(
            list(DELHI_MAP_CENTER),
            zoom_start=DELHI_MAP_ZOOM,
            min_zoom=6,
            max_zoom=18,
        )
    # Folium's Map constructor accepts min/max zoom but does not put those
    # arguments into its Leaflet options on all supported versions.
    station_map.options["minZoom"] = 6
    station_map.options["maxZoom"] = 18

    inside_group = folium.FeatureGroup(name="Verified station · inside Central Delhi pilot", show=True)
    outside_group = folium.FeatureGroup(name="Verified station · elsewhere in Delhi", show=True)
    south, west, north, east = pilot_bbox

    for feature in stations.get("features", []):
        properties = feature.get("properties") or {}
        geometry = feature.get("geometry")
        if properties.get("coordinate_validation_status") != "verified" or not geometry:
            continue
        if geometry.get("type") != "Point" or not geometry.get("coordinates"):
            continue
        try:
            longitude, latitude = map(float, geometry["coordinates"][:2])
        except (TypeError, ValueError):
            continue
        if not (math.isfinite(latitude) and math.isfinite(longitude)):
            continue
        if not (28.0 <= latitude <= 29.2 and 76.0 <= longitude <= 78.0):
            continue

        inside_pilot = south <= latitude <= north and west <= longitude <= east
        group = inside_group if inside_pilot else outside_group
        color = "#15803d" if inside_pilot else "#0369a1"
        name = html.escape(str(properties.get("station_name") or "Unnamed station"))
        station_id = properties.get("station_id")
        station_id_text = html.escape(str(station_id)) if station_id not in (None, "") else "Not provided"
        popup = f"<b>{name}</b><br>Station ID: {station_id_text}<br>Coordinate status: verified"
        folium.CircleMarker(
            location=[latitude, longitude],
            radius=7,
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=0.9,
            popup=folium.Popup(popup, max_width=320),
            tooltip=f"{name} · ID {station_id_text}",
        ).add_to(group)

    inside_group.add_to(station_map)
    outside_group.add_to(station_map)
    folium.LayerControl(collapsed=False).add_to(station_map)
    return station_map


def station_table_rows(
    stations: dict[str, Any], pilot_bbox: tuple[float, float, float, float]
) -> list[dict[str, Any]]:
    """Convert station features to display rows without treating unknowns as zero."""
    south, west, north, east = pilot_bbox
    rows = []

    def display_unknown(value: Any) -> Any:
        if value is None or (isinstance(value, float) and math.isnan(value)):
            return "Unknown"
        return value

    for feature in stations.get("features", []):
        props = feature.get("properties") or {}
        geometry = feature.get("geometry")
        status = props.get("coordinate_validation_status", "unresolved")
        latitude = props.get("validated_latitude")
        longitude = props.get("validated_longitude")
        in_pilot = "Unknown — coordinates unresolved"
        if status == "verified" and geometry and geometry.get("type") == "Point":
            coordinates = geometry.get("coordinates", [])
            if len(coordinates) >= 2:
                lon, lat = float(coordinates[0]), float(coordinates[1])
                in_pilot = "Yes" if south <= lat <= north and west <= lon <= east else "No — elsewhere in Delhi"
                latitude, longitude = lat, lon
        rows.append(
            {
                "Station name": props.get("station_name"),
                "Station ID": props.get("station_id") or "Not provided by source",
                "Raw source Latitude": display_unknown(props.get("raw_source_latitude")),
                "Raw source Longitude": display_unknown(props.get("raw_source_longitude")),
                "Validated latitude": display_unknown(latitude),
                "Validated longitude": display_unknown(longitude),
                "Coordinate validation status": status,
                "Observations": display_unknown(props.get("observation_count")),
                "First observed": display_unknown(props.get("coverage_start")),
                "Last observed": display_unknown(props.get("coverage_end")),
                "Within current pilot extent": in_pilot,
            }
        )
    return rows
