"""Fetch and cache community-mapped OSM features for DrainTrace study areas.

OSM data describes what contributors have mapped. It is not proof that a
feature exists on the ground or that a mapped drain is underground.
"""

from __future__ import annotations

import html
import json
import math
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd
import requests

OVERPASS_ENDPOINT = "https://overpass-api.de/api/interpreter"
DATA_SOURCE = "OpenStreetMap contributors via Overpass API"
FEATURES_FILENAME = "osm_features.geojson"
METADATA_FILENAME = "osm_metadata.json"
EMPTY_FEATURE_COLLECTION = {"type": "FeatureCollection", "features": []}


def bbox_from_dataframes(
    hotspots: pd.DataFrame, segments: pd.DataFrame, reports: pd.DataFrame
) -> tuple[float, float, float, float]:
    """Return (south, west, north, east) covering all existing map inputs."""
    latitudes = [hotspots["lat"], reports["lat"], segments["start_lat"], segments["end_lat"]]
    longitudes = [hotspots["lon"], reports["lon"], segments["start_lon"], segments["end_lon"]]
    return (
        float(min(values.min() for values in latitudes)),
        float(min(values.min() for values in longitudes)),
        float(max(values.max() for values in latitudes)),
        float(max(values.max() for values in longitudes)),
    )


def bbox_from_point_geojson(
    feature_collection: dict[str, Any], padding_meters: float = 0
) -> tuple[float, float, float, float]:
    """Build a WGS84 bbox around point features, with an optional meter buffer."""
    coordinates = [
        feature.get("geometry", {}).get("coordinates", [])
        for feature in feature_collection.get("features", [])
        if feature.get("geometry", {}).get("type") == "Point"
    ]
    coordinates = [pair for pair in coordinates if len(pair) == 2]
    if not coordinates:
        raise ValueError("No geocoded point features are available to define the study area")

    longitudes = [float(pair[0]) for pair in coordinates]
    latitudes = [float(pair[1]) for pair in coordinates]
    south, north = min(latitudes), max(latitudes)
    west, east = min(longitudes), max(longitudes)
    center_latitude = (south + north) / 2
    latitude_padding = padding_meters / 111_320
    longitude_padding = padding_meters / (111_320 * math.cos(math.radians(center_latitude)))
    return (
        south - latitude_padding,
        west - longitude_padding,
        north + latitude_padding,
        east + longitude_padding,
    )


def build_overpass_query(bbox: tuple[float, float, float, float]) -> str:
    """Build one Overpass query for mapped waterways, access points and roads."""
    south, west, north, east = bbox
    bounds = f"{south},{west},{north},{east}"
    return f"""[out:json][timeout:45];
(
  way[waterway~\"^(drain|ditch|pressurised|stream|river|canal)$\"]({bounds});
  relation[waterway~\"^(drain|ditch|pressurised|stream|river|canal)$\"]({bounds});
  node[waterway~\"^(drain|ditch|pressurised|stream|river|canal)$\"]({bounds});
  way[man_made=manhole][manhole=drain]({bounds});
  relation[man_made=manhole][manhole=drain]({bounds});
  node[man_made=manhole][manhole=drain]({bounds});
  way[inlet=grate]({bounds});
  relation[inlet=grate]({bounds});
  node[inlet=grate]({bounds});
  way[highway~\"^(motorway|trunk|primary|secondary|tertiary|unclassified|residential|living_street|service|pedestrian)$\"]({bounds});
);
out geom;"""


def _coordinates(points: list[dict[str, Any]]) -> list[list[float]]:
    return [[float(point["lon"]), float(point["lat"])] for point in points]


def _element_geometry(element: dict[str, Any]) -> dict[str, Any] | None:
    element_type = element.get("type")
    if element_type == "node" and "lat" in element and "lon" in element:
        return {"type": "Point", "coordinates": [float(element["lon"]), float(element["lat"])]}

    if element_type == "way":
        points = element.get("geometry", [])
        if len(points) >= 2:
            return {"type": "LineString", "coordinates": _coordinates(points)}

    if element_type == "relation":
        lines = [
            _coordinates(member.get("geometry", []))
            for member in element.get("members", [])
            if member.get("type") == "way" and len(member.get("geometry", [])) >= 2
        ]
        if len(lines) == 1:
            return {"type": "LineString", "coordinates": lines[0]}
        if lines:
            return {"type": "MultiLineString", "coordinates": lines}

    return None


def overpass_to_geojson(payload: dict[str, Any]) -> dict[str, Any]:
    """Convert Overpass JSON elements to a plain GeoJSON FeatureCollection."""
    features = []
    for element in payload.get("elements", []):
        geometry = _element_geometry(element)
        if geometry is None:
            continue

        tags = element.get("tags", {})
        waterway = tags.get("waterway", "")
        feature_class = (
            "Drain manhole" if tags.get("man_made") == "manhole" and tags.get("manhole") == "drain"
            else "Grated drainage inlet" if tags.get("inlet") == "grate"
            else f"Mapped {waterway}" if waterway
            else f"Mapped {tags['highway']} road" if tags.get("highway")
            else "Mapped drainage feature"
        )
        name = tags.get("name", "Unnamed community-mapped feature")
        properties = {
            "osm_id": f"{element.get('type', 'unknown')}/{element.get('id', 'unknown')}",
            "osm_type": element.get("type", "unknown"),
            "feature_class": feature_class,
            "name": name,
            # Escape user-contributed text before Folium places it in popup HTML.
            "display_name": html.escape(str(name)),
            "waterway": waterway,
            "man_made": tags.get("man_made", ""),
            "manhole": tags.get("manhole", ""),
            "inlet": tags.get("inlet", ""),
            "highway": tags.get("highway", ""),
            "community_mapped": True,
            "tags": tags,
        }
        features.append({"type": "Feature", "geometry": geometry, "properties": properties})

    return {"type": "FeatureCollection", "features": features}


def _cache_paths(data_dir: Path, cache_id: str = "") -> tuple[Path, Path]:
    if cache_id and not re.fullmatch(r"[a-z0-9_-]+", cache_id):
        raise ValueError("cache_id must use lowercase letters, numbers, underscores or hyphens")
    # The original study area predates named cache IDs. Keep reusing its
    # existing files rather than fetching the same extent into a new cache.
    if cache_id in {"", "original_demo"}:
        return data_dir / FEATURES_FILENAME, data_dir / METADATA_FILENAME
    suffix = f"_{cache_id}" if cache_id else ""
    return data_dir / f"osm_features{suffix}.geojson", data_dir / f"osm_metadata{suffix}.json"


def _read_cache(data_dir: Path, cache_id: str = "") -> tuple[dict[str, Any], dict[str, Any]] | None:
    feature_path, metadata_path = _cache_paths(data_dir, cache_id)
    if not feature_path.is_file() or not metadata_path.is_file():
        return None
    try:
        with feature_path.open(encoding="utf-8") as file:
            feature_collection = json.load(file)
        with metadata_path.open(encoding="utf-8") as file:
            metadata = json.load(file)
        if feature_collection.get("type") != "FeatureCollection":
            return None
        return feature_collection, metadata
    except (OSError, json.JSONDecodeError, AttributeError):
        return None


def _save_cache(
    data_dir: Path, feature_collection: dict[str, Any], metadata: dict[str, Any], cache_id: str = ""
) -> None:
    data_dir.mkdir(parents=True, exist_ok=True)
    feature_path, metadata_path = _cache_paths(data_dir, cache_id)
    feature_path.write_text(json.dumps(feature_collection, ensure_ascii=False, indent=2), encoding="utf-8")
    metadata_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")


def _download_overpass(
    bbox: tuple[float, float, float, float], timeout: int
) -> dict[str, Any]:
    query = build_overpass_query(bbox)
    for attempt in range(3):
        try:
            response = requests.post(
                OVERPASS_ENDPOINT,
                data={"data": query},
                headers={
                    "User-Agent": "DrainTrace/0.1 (HackRush 2026 geospatial prototype)",
                    "Accept": "application/json",
                },
                timeout=timeout,
            )
            if response.status_code in {429, 502, 503, 504}:
                if attempt == 2:
                    response.raise_for_status()
                retry_after = response.headers.get("Retry-After", "")
                try:
                    wait_seconds = max(0.0, min(float(retry_after), 5.0))
                except ValueError:
                    wait_seconds = min(5.0 * (2 ** attempt), 20.0)
                time.sleep(wait_seconds)
                continue
            response.raise_for_status()
            return response.json()
        except (requests.Timeout, requests.ConnectionError):
            if attempt == 2:
                raise
            time.sleep(min(5.0 * (2 ** attempt), 20.0))
    raise RuntimeError("Overpass API request did not complete")


def load_osm_data(
    bbox: tuple[float, float, float, float],
    data_dir: str | Path,
    *,
    refresh: bool = False,
    timeout: int = 60,
    cache_id: str = "",
) -> tuple[dict[str, Any], dict[str, Any] | None, str | None]:
    """Load cached OSM features or fetch and save them; return a user-readable error if needed."""
    data_dir = Path(data_dir)
    cached = _read_cache(data_dir, cache_id)
    expected_bbox = {"south": bbox[0], "west": bbox[1], "north": bbox[2], "east": bbox[3]}
    cache_matches_bbox = cached is not None and cached[1].get("query_bbox") == expected_bbox
    if cached is not None and cache_matches_bbox and not refresh:
        return cached[0], cached[1], None

    try:
        payload = _download_overpass(bbox, timeout)
        feature_collection = overpass_to_geojson(payload)
        retrieved_at = datetime.now(timezone.utc)
        metadata = {
            "source": DATA_SOURCE,
            "endpoint": OVERPASS_ENDPOINT,
            "attribution": "\u00a9 OpenStreetMap contributors",
            "license": "Open Database License (ODbL)",
            "download_date_utc": retrieved_at.date().isoformat(),
            "retrieved_at_utc": retrieved_at.isoformat(),
            "osm_data_timestamp": payload.get("osm3s", {}).get("timestamp_osm_base"),
            "query_bbox": {
                "south": bbox[0], "west": bbox[1], "north": bbox[2], "east": bbox[3]
            },
            "cache_id": cache_id or "default",
            "retrieved_feature_count": len(payload.get("elements", [])),
            "feature_count": len(feature_collection["features"]),
        }
        _save_cache(data_dir, feature_collection, metadata, cache_id)
        return feature_collection, metadata, None
    except (requests.RequestException, ValueError, OSError, RuntimeError) as error:
        if cached is not None and cache_matches_bbox:
            return cached[0], cached[1], f"OSM refresh failed; showing the last saved data. Details: {error}"
        return EMPTY_FEATURE_COLLECTION.copy(), None, f"OSM data could not be retrieved. Details: {error}"
