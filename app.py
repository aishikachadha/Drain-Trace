from pathlib import Path
import html
import json

import folium
import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

from draintrace_engine import enrich_hotspots, simulate_intervention, risk_band
from osm_data import bbox_from_point_geojson, load_osm_data

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
OSM_TILE_URL = "https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
OSM_TILE_ATTRIBUTION = '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>'


def make_osm_base_map(location: list[float], zoom_start: int, **map_options):
    """Create a Folium map with only the public OpenStreetMap tile layer."""
    map_view = folium.Map(
        location=location,
        zoom_start=zoom_start,
        control_scale=True,
        tiles=None,
        **map_options,
    )
    folium.TileLayer(
        tiles=OSM_TILE_URL,
        name="OpenStreetMap",
        attr=OSM_TILE_ATTRIBUTION,
        overlay=False,
        control=True,
        show=True,
        max_zoom=19,
    ).add_to(map_view)
    return map_view

st.set_page_config(
    page_title="DrainTrace | Urban Drainage Intelligence",
    page_icon="🌧️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
      .block-container {padding-top: 1.7rem; padding-bottom: 2.5rem;}
      [data-testid="stMetric"] {background: rgba(120, 120, 120, 0.06); padding: 12px 14px; border-radius: 10px;}
      .small-note {color: #777; font-size: 0.84rem;}
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def load_data():
    hotspots = pd.read_csv(DATA_DIR / "demo_hotspots.csv")
    segments = pd.read_csv(DATA_DIR / "demo_drainage_segments.csv")
    reports = pd.read_csv(DATA_DIR / "demo_reports.csv")
    return hotspots, segments, reports


@st.cache_data
def load_pilot_locations():
    with (DATA_DIR / "pilot_study_locations.geojson").open(encoding="utf-8") as file:
        return json.load(file)


@st.cache_data
def load_original_study_area_metadata():
    with (DATA_DIR / "osm_metadata.json").open(encoding="utf-8") as file:
        return json.load(file)


@st.cache_data(show_spinner="Loading community-mapped OpenStreetMap features…")
def load_cached_osm_data(
    bbox: tuple[float, float, float, float], cache_id: str, refresh_version: int, should_refresh: bool
):
    return load_osm_data(bbox, DATA_DIR, refresh=should_refresh, cache_id=cache_id)


def make_map(
    hotspots: pd.DataFrame,
    segments: pd.DataFrame,
    reports: pd.DataFrame,
    osm_features: dict,
    map_center: list[float] | None = None,
    pilot_locations: dict | None = None,
    waterlogging_evidence: pd.DataFrame | None = None,
    include_synthetic_layers: bool = True,
    map_bounds: tuple[float, float, float, float] | None = None,
):
    center = map_center or [hotspots["lat"].mean(), hotspots["lon"].mean()]
    map_view = make_osm_base_map(center, zoom_start=12 if map_bounds else 14)

    drainage_values = {"drain", "ditch", "pressurised"}
    waterway_values = {"stream", "river", "canal"}
    all_osm_features = osm_features.get("features", [])
    osm_layers = [
        (
            "Mapped drainage infrastructure · OSM community mapping",
            [feature for feature in all_osm_features if feature["properties"].get("waterway") in drainage_values],
            "#0f766e",
            5,
        ),
        (
            "Other mapped waterways · OSM community mapping",
            [feature for feature in all_osm_features if feature["properties"].get("waterway") in waterway_values],
            "#0284c7",
            4,
        ),
        (
            "Drainage access points · OSM community mapping",
            [
                feature for feature in all_osm_features
                if feature["properties"].get("manhole") == "drain"
                or feature["properties"].get("inlet") == "grate"
            ],
            "#c2410c",
            3,
        ),
        (
            "Mapped roads · OSM community mapping",
            [feature for feature in all_osm_features if feature["properties"].get("highway")],
            "#64748b",
            3,
        ),
    ]
    for layer_name, features, color, weight in osm_layers:
        # Keep the dense road context available in the layer control without
        # letting thousands of road lines obscure drainage layers by default.
        layer = folium.FeatureGroup(name=layer_name, show=not layer_name.startswith("Mapped roads"))
        if features:
            folium.GeoJson(
                {"type": "FeatureCollection", "features": features},
                style_function=lambda _feature, line_color=color, line_weight=weight: {
                    "color": line_color, "weight": line_weight, "opacity": 0.85
                },
                marker=folium.CircleMarker(
                    radius=5, color=color, fill=True, fill_color=color, fill_opacity=0.9
                ),
                tooltip=folium.GeoJsonTooltip(
                    fields=["feature_class", "display_name"],
                    aliases=["Community-mapped feature", "Name"],
                    sticky=True,
                ),
                popup=folium.GeoJsonPopup(
                    fields=["feature_class", "display_name", "osm_id"],
                    aliases=["Feature", "Name", "OSM ID"],
                    labels=True,
                ),
            ).add_to(layer)
        layer.add_to(map_view)

    if pilot_locations:
        location_layer = folium.FeatureGroup(
            name="Geocoded pilot references · not incident points", show=True
        )
        for feature in pilot_locations.get("features", []):
            properties = feature["properties"]
            if properties.get("role") != "pilot anchor":
                continue
            lat, lon = feature["geometry"]["coordinates"][1], feature["geometry"]["coordinates"][0]
            popup = (
                "<b>" + html.escape(properties["original_name"]) + "</b><br>"
                + "Map match: " + html.escape(properties["resolved_name"]) + "<br>"
                + "Geocoding note: " + html.escape(properties["geocoding_accuracy_note"]) + "<br>"
                + "Coordinate source: " + html.escape(properties["coordinate_source"])
            )
            folium.CircleMarker(
                location=[lat, lon], radius=7, color="#7c3aed", weight=2,
                fill=True, fill_color="#7c3aed", fill_opacity=0.9,
                popup=folium.Popup(popup, max_width=360),
                tooltip=properties["original_name"] + " · geocoded reference, not incident point",
            ).add_to(location_layer)
        location_layer.add_to(map_view)

    if waterlogging_evidence is not None and not waterlogging_evidence.empty:
        evidence_layer = folium.FeatureGroup(
            name="Publicly reported waterlogging references · approximate", show=True
        )
        for _, record in waterlogging_evidence.iterrows():
            source_url = html.escape(str(record["source_url"]).split("; ")[0], quote=True)
            popup_html = (
                "<b>" + html.escape(str(record["location_name"])) + "</b><br>"
                + "Reported period: " + html.escape(str(record["reported_period"])) + "<br>"
                + "Repeat status: " + html.escape(str(record["repeat_hotspot_status"])) + "<br>"
                + "Location uncertainty: " + html.escape(str(record["geocoding_accuracy_uncertainty"])) + "<br>"
                + "<a href=\"" + source_url + "\" target=\"_blank\">Reporting source</a><br>"
                + "Approximate reference point, not an incident coordinate."
            )
            folium.CircleMarker(
                location=[record["latitude"], record["longitude"]],
                radius=10,
                color="#be123c",
                fill=True,
                fill_color="#fb7185",
                fill_opacity=0.55,
                weight=2,
                popup=folium.Popup(popup_html, max_width=420),
                tooltip=str(record["location_name"]) + " · published area reference (approximate)",
            ).add_to(evidence_layer)
        evidence_layer.add_to(map_view)

    if include_synthetic_layers:
        segment_layer = folium.FeatureGroup(name="Illustrative drainage corridors", show=True)
        for _, segment in segments.iterrows():
            segment_color = "#2563eb" if segment["status"] == "mapped" else "#d97706"
            folium.PolyLine(
                locations=[
                    [segment["start_lat"], segment["start_lon"]],
                    [segment["end_lat"], segment["end_lon"]],
                ],
                color=segment_color,
                weight=5,
                opacity=0.75,
                tooltip=f"{segment['segment_name']} · {segment['status'].title()} (illustrative)",
            ).add_to(segment_layer)
        segment_layer.add_to(map_view)

        report_layer = folium.FeatureGroup(name="Synthetic waterlogging reports", show=False)
        for _, report in reports.iterrows():
            folium.CircleMarker(
                location=[report["lat"], report["lon"]],
                radius=4,
                color="#64748b",
                fill=True,
                fill_color="#64748b",
                fill_opacity=0.8,
                tooltip=f"{report['report_type']} · synthetic report",
            ).add_to(report_layer)
        report_layer.add_to(map_view)

        site_layer = folium.FeatureGroup(name="Synthetic DrainTrace inspection candidates", show=True)
        for _, site in hotspots.iterrows():
            band = risk_band(site["priority_score"])
            color = {"High": "#dc2626", "Moderate": "#d97706", "Low": "#16a34a"}[band]
            popup_html = f"""
            <div style='font-family: sans-serif; min-width: 190px'>
              <b>{site['site_name']}</b><br>
              Priority score: <b>{site['priority_score']:.1f}/100</b><br>
              Risk band: <b>{band}</b><br>
              Evidence confidence: {site['evidence_confidence']:.0f}%<br>
              <span style='color:#777'>Synthetic sample data only</span>
            </div>
            """
            folium.CircleMarker(
                location=[site["lat"], site["lon"]],
                radius=10 + (site["priority_score"] / 25),
                color=color,
                fill=True,
                fill_color=color,
                fill_opacity=0.78,
                weight=2,
                popup=folium.Popup(popup_html, max_width=260),
                tooltip=f"{site['site_name']} · {band} priority",
            ).add_to(site_layer)
        site_layer.add_to(map_view)

    if map_bounds:
        south, west, north, east = map_bounds
        map_view.fit_bounds([[south, west], [north, east]])

    folium.LayerControl(collapsed=False).add_to(map_view)
    return map_view


@st.cache_data
def load_waterlogging_evidence():
    return pd.read_csv(DATA_DIR / "waterlogging_evidence.csv")


@st.cache_data
def load_rainfall_observations():
    data = pd.read_csv(DATA_DIR / "rainfall_observations.csv", parse_dates=["timestamp_local_naive"])
    data["timestamp_local_naive"] = pd.to_datetime(data["timestamp_local_naive"])
    return data


@st.cache_data
def load_rainfall_daily_summary():
    return pd.read_csv(DATA_DIR / "rainfall_daily_summary.csv")


@st.cache_data
def load_rainfall_events():
    data = pd.read_csv(DATA_DIR / "rainfall_event_clusters.csv")
    for column in ("event_start_local_naive", "event_end_local_naive"):
        data[column] = pd.to_datetime(data[column])
    return data


@st.cache_data
def load_rainfall_stations():
    with (DATA_DIR / "rainfall_stations.geojson").open(encoding="utf-8") as file:
        return json.load(file)


@st.cache_data
def load_json_data(filename: str):
    with (DATA_DIR / filename).open(encoding="utf-8") as file:
        return json.load(file)


def make_rainfall_station_map(stations: dict):
    features = stations.get("features", [])
    if not features:
        return None
    coordinates = [feature["geometry"]["coordinates"] for feature in features]
    center = [
        sum(point[1] for point in coordinates) / len(coordinates),
        sum(point[0] for point in coordinates) / len(coordinates),
    ]
    station_map = make_osm_base_map(center, zoom_start=10)
    station_layer = folium.FeatureGroup(name="NWIC CSV station coordinates · validation status shown", show=True)
    for feature in features:
        properties = feature["properties"]
        longitude, latitude = feature["geometry"]["coordinates"]
        popup = (
            "<b>" + html.escape(properties["station_name"]) + "</b><br>"
            + "Agency: " + html.escape(properties["agency"]) + "<br>"
            + "Coordinate status: " + html.escape(properties["coordinate_validation"]) + "<br>"
            + html.escape(properties["station_id_status"])
        )
        folium.CircleMarker(
            location=[latitude, longitude], radius=7, color="#6d28d9", weight=2,
            fill=True, fill_color="#a78bfa", fill_opacity=0.85,
            popup=folium.Popup(popup, max_width=360), tooltip=properties["station_name"],
        ).add_to(station_layer)
    station_layer.add_to(station_map)
    folium.LayerControl(collapsed=False).add_to(station_map)
    station_map.fit_bounds([[min(point[1] for point in coordinates), min(point[0] for point in coordinates)], [max(point[1] for point in coordinates), max(point[0] for point in coordinates)]])
    return station_map


def render_real_data_pilot():
    pilot_locations = load_pilot_locations()
    pilot_bbox = bbox_from_point_geojson(pilot_locations, padding_meters=1000)
    original_metadata = load_original_study_area_metadata()
    original_bbox_values = original_metadata["query_bbox"]
    original_bbox = tuple(original_bbox_values[key] for key in ("south", "west", "north", "east"))
    rainfall_metadata = load_json_data("rainfall_metadata.json")
    waterlogging_metadata = load_json_data("waterlogging_metadata.json")
    rainfall_observations = load_rainfall_observations()
    rainfall_daily = load_rainfall_daily_summary()
    rainfall_events = load_rainfall_events()
    rainfall_stations = load_rainfall_stations()
    waterlogging_records = load_waterlogging_evidence()

    with st.sidebar:
        st.header("Real-data pilot controls")
        area_label = st.selectbox(
            "Map study area",
            ["Minto Bridge–ITO pilot · Central Delhi", "Original study extent · synthetic reference bounds"],
            key="real_pilot_area",
        )
        if area_label.startswith("Minto"):
            active_bbox = pilot_bbox
            active_cache_id = "central_delhi_pilot"
            pilot_map_points = pilot_locations
        else:
            active_bbox = original_bbox
            active_cache_id = "original_demo"
            pilot_map_points = None
        if "osm_refresh_versions" not in st.session_state:
            st.session_state.osm_refresh_versions = {"central_delhi_pilot": 0, "original_demo": 0}
        refresh_clicked = st.button("Refresh OSM data", help="Query the Overpass API for the selected map extent.")
        if refresh_clicked:
            st.session_state.osm_refresh_versions[active_cache_id] += 1

    osm_features, osm_metadata, osm_error = load_cached_osm_data(
        active_bbox, active_cache_id, st.session_state.osm_refresh_versions[active_cache_id], refresh_clicked
    )
    if osm_error:
        st.warning(osm_error)

    if area_label.startswith("Minto"):
        visible_waterlogging = waterlogging_records.copy()
    else:
        south, west, north, east = active_bbox
        visible_waterlogging = waterlogging_records[
            waterlogging_records["latitude"].between(south, north)
            & waterlogging_records["longitude"].between(west, east)
        ].copy()

    station_in_extent = [
        feature for feature in rainfall_stations.get("features", [])
        if active_bbox[0] <= feature["geometry"]["coordinates"][1] <= active_bbox[2]
        and active_bbox[1] <= feature["geometry"]["coordinates"][0] <= active_bbox[3]
    ]

    st.info(
        "REAL-DATA PILOT: this view uses community-mapped OSM features, NWIC telemetry rainfall records, "
        "and publicly reported waterlogging location references. Report markers are approximate geocoded "
        "locators, not exact incident coordinates. Mapped assets are not field-verified. No synthetic scores "
        "or synthetic reports are loaded in this mode.",
        icon="ℹ️",
    )
    summary = st.columns(4)
    summary[0].metric("OSM features in selected extent", osm_metadata["feature_count"] if osm_metadata else len(osm_features.get("features", [])))
    summary[1].metric("NWIC rainfall records", rainfall_metadata["combined_observation_count"])
    summary[2].metric("NWIC station coordinate points", len(rainfall_stations.get("features", [])))
    summary[3].metric("Published location references", len(visible_waterlogging))

    map_tab, rainfall_tab, station_tab, audit_tab = st.tabs(
        ["Central Delhi map", "Rainfall analysis", "Rainfall station map", "Data audit"]
    )
    with map_tab:
        st.subheader(area_label)
        st.caption(
            f"Map extent (south, west, north, east): {active_bbox[0]:.6f}, {active_bbox[1]:.6f}, "
            f"{active_bbox[2]:.6f}, {active_bbox[3]:.6f} · WGS 84 coordinate interpretation."
        )
        if osm_metadata:
            st.caption(
                f"OSM: {osm_metadata['source']} · downloaded {osm_metadata['download_date_utc']} UTC · "
                f"{osm_metadata['retrieved_feature_count']} returned / {osm_metadata['feature_count']} map-ready · "
                "© OpenStreetMap contributors · ODbL. These are community mappings, not verified underground assets."
            )
        else:
            st.caption("OSM data is unavailable; this view does not substitute synthetic OSM features.")
        if not station_in_extent:
            st.warning(
                "No NWIC station coordinate falls inside this selected map extent. The separate station map "
                "shows the Delhi-wide source coordinates and their validation status."
            )
        empty_hotspots = pd.DataFrame(columns=["lat", "lon"])
        empty_segments = pd.DataFrame(columns=["start_lat", "start_lon", "end_lat", "end_lon", "status"])
        empty_reports = pd.DataFrame(columns=["lat", "lon", "report_type"])
        map_view = make_map(
            empty_hotspots,
            empty_segments,
            empty_reports,
            osm_features,
            map_center=[(active_bbox[0] + active_bbox[2]) / 2, (active_bbox[1] + active_bbox[3]) / 2],
            pilot_locations=pilot_map_points,
            waterlogging_evidence=visible_waterlogging,
            include_synthetic_layers=False,
            map_bounds=active_bbox,
        )
        st_folium(map_view, height=600, width=None, returned_objects=[])

    with rainfall_tab:
        st.subheader("Observed NWIC telemetry rainfall")
        st.caption(
            f"Source: {rainfall_metadata['source']} · downloaded {rainfall_metadata['downloaded_on_utc_date']} UTC · "
            f"portal updated {rainfall_metadata['portal_last_updated_utc']} · "
            f"observed records {rainfall_metadata['observed_temporal_coverage_start']} to "
            f"{rainfall_metadata['observed_temporal_coverage_end']} (source timezone unspecified)."
        )
        station_names = sorted(rainfall_observations["station_name"].unique().tolist())
        station_name = st.selectbox("Rain gauge", station_names, key="real_rainfall_station")
        station_observations = rainfall_observations[
            rainfall_observations["station_name"] == station_name
        ].sort_values("timestamp_local_naive")
        station_daily = rainfall_daily[rainfall_daily["station_name"] == station_name].copy()
        coverage_row = next(
            item for item in rainfall_metadata["hourly_slot_coverage_by_station"]
            if item["station_name"] == station_name
        )
        st.caption(
            f"{len(station_observations)} received records · estimated hourly-slot coverage "
            f"{coverage_row['hour_slot_coverage_percent_in_observed_span']:.3f}% between the first and last "
            "observed hours. Unreceived hours are unknown, not dry readings."
        )
        hourly_chart = station_observations[["timestamp_local_naive", "rainfall_mm"]]
        st.markdown("**Reported telemetry readings (gaps are left as gaps)**")
        # A scatter plot avoids drawing a continuous line across long periods
        # where the telemetry file contains no observations.
        st.scatter_chart(hourly_chart, x="timestamp_local_naive", y="rainfall_mm", height=250)
        st.markdown("**Daily sum of received measurements (partial days are not treated as complete)**")
        daily_chart = station_daily.set_index(pd.to_datetime(station_daily["date"]))[["observed_rainfall_sum_mm"]]
        st.line_chart(daily_chart, height=250)
        st.dataframe(
            station_daily[["date", "observed_rainfall_sum_mm", "received_records", "hour_slot_coverage_percent", "daily_total_is_complete"]],
            width="stretch",
            hide_index=True,
        )
        st.markdown("**Computed wet-reading clusters**")
        st.caption("Clusters split at a gap over 6 hours; they are a transparent grouping rule, not official storm labels.")
        st.dataframe(
            rainfall_events[rainfall_events["station_name"] == station_name],
            width="stretch",
            hide_index=True,
        )

    with station_tab:
        st.subheader("Delhi-wide NWIC station coordinates")
        st.warning(
            "The CSV's coordinate labels appear reversed by their values. The map reorders them only after "
            "range checks place them in Delhi; the source does not declare a CRS, and Nominatim did not resolve "
            "five station names to exact features. Treat these as source-supplied candidate station positions pending NWIC confirmation."
        )
        station_map = make_rainfall_station_map(rainfall_stations)
        if station_map:
            st_folium(station_map, height=600, width=None, returned_objects=[])

    with audit_tab:
        st.subheader("Dataset provenance and limitations")
        st.markdown("**OSM features**")
        if osm_metadata:
            st.json(osm_metadata)
        else:
            st.write("No OSM cache is available for this map extent.")
        st.markdown("**Rainfall resources**")
        st.json(rainfall_metadata)
        st.markdown("**Public waterlogging references**")
        st.json(waterlogging_metadata)
        st.dataframe(
            waterlogging_records[["location_name", "reported_period", "repeat_hotspot_status", "geocoding_accuracy_uncertainty", "source_url"]],
            width="stretch",
            hide_index=True,
        )


st.title("🌧️ DrainTrace")
st.caption("Urban drainage intelligence · identify where field inspections may matter most")

with st.sidebar:
    st.markdown("**Data mode**")
    data_mode = st.radio(
        "Choose data mode",
        ["Real-data pilot", "Synthetic demonstration mode"],
        index=0,
        label_visibility="collapsed",
    )

if data_mode == "Real-data pilot":
    render_real_data_pilot()
    st.stop()

st.warning(
    "SYNTHETIC DEMONSTRATION MODE: candidate locations, drainage corridors, reports and score indicators "
    "come from the synthetic demo CSVs. They are not real evidence. OSM overlays remain community-mapped "
    "and unverified. This mode is an explicit opt-in; the default view is the real-data pilot.",
    icon="ℹ️",
)

hotspots_raw, segments, reports = load_data()
baseline = enrich_hotspots(hotspots_raw)
pilot_locations = load_pilot_locations()
pilot_bbox = bbox_from_point_geojson(pilot_locations, padding_meters=1000)
original_metadata = load_original_study_area_metadata()
original_bbox_values = original_metadata["query_bbox"]
original_bbox = tuple(
    original_bbox_values[key] for key in ("south", "west", "north", "east")
)

with st.sidebar:
    st.header("Analysis controls")
    st.markdown("**Study area**")
    study_area_label = st.selectbox(
        "Choose map study area",
        ["Minto Bridge–ITO pilot · Central Delhi", "Original synthetic demo area"],
        label_visibility="collapsed",
        index=1,
    )
    if study_area_label.startswith("Minto"):
        active_bbox = pilot_bbox
        active_cache_id = "central_delhi_pilot"
        map_center = [(pilot_bbox[0] + pilot_bbox[2]) / 2, (pilot_bbox[1] + pilot_bbox[3]) / 2]
        active_pilot_locations = pilot_locations
    else:
        active_bbox = original_bbox
        active_cache_id = "original_demo"
        map_center = [hotspots_raw["lat"].mean(), hotspots_raw["lon"].mean()]
        active_pilot_locations = None
    st.divider()
    st.markdown("**What-if intervention**")
    site_options = dict(zip(baseline["site_id"], baseline["site_name"]))
    selected_id = st.selectbox(
        "Candidate location",
        options=baseline["site_id"].tolist(),
        format_func=lambda item: site_options[item],
        index=int(baseline["priority_score"].idxmax()),
    )
    effectiveness = st.slider(
        "Assumed reduction in drainage-gap indicator",
        min_value=10,
        max_value=90,
        value=60,
        step=5,
        help="A scenario assumption for demonstration, not a measured engineering outcome.",
    )
    run_scenario = st.toggle("Apply hypothetical repair scenario", value=False)
    st.divider()
    st.markdown("**OpenStreetMap data**")
    if "osm_refresh_versions" not in st.session_state:
        st.session_state.osm_refresh_versions = {"central_delhi_pilot": 0, "original_demo": 0}
    refresh_clicked = st.button("Refresh OSM data", help="Download the latest community-mapped OSM features for this study area.")
    if refresh_clicked:
        st.session_state.osm_refresh_versions[active_cache_id] += 1
    st.divider()
    st.caption("Prototype status: transparent weighted scoring using synthetic input indicators.")

osm_features, osm_metadata, osm_error = load_cached_osm_data(
    active_bbox, active_cache_id, st.session_state.osm_refresh_versions[active_cache_id], refresh_clicked
)
if osm_error:
    st.warning(osm_error)
if osm_metadata:
    st.caption(
        f"OSM source: {osm_metadata['source']} · downloaded {osm_metadata['download_date_utc']} UTC · "
        f"{osm_metadata['retrieved_feature_count']} retrieved features "
        f"({osm_metadata['feature_count']} with map-ready geometry) · "
        f"[{osm_metadata['attribution']}](https://www.openstreetmap.org/copyright) · ODbL. "
        "Mapped features reflect community contributions and are not verified underground assets."
    )
elif not osm_error:
    st.caption("OSM source: OpenStreetMap contributors via Overpass API · data has not yet been downloaded.")
if osm_metadata and osm_metadata["feature_count"] == 0 and not osm_error:
    st.warning("The Overpass query returned no map-ready OSM features in this area. This does not mean infrastructure is absent on the ground.")

if run_scenario:
    displayed = simulate_intervention(baseline, selected_id, effectiveness)
    selected_before = baseline.loc[baseline["site_id"] == selected_id].iloc[0]
    selected_after = displayed.loc[displayed["site_id"] == selected_id].iloc[0]
    score_change = selected_before["priority_score"] - selected_after["priority_score"]
else:
    displayed = baseline.copy()
    selected_before = baseline.loc[baseline["site_id"] == selected_id].iloc[0]
    selected_after = selected_before
    score_change = 0.0

ranked = displayed.sort_values("priority_score", ascending=False).reset_index(drop=True)
high_count = int((ranked["priority_score"] >= 70).sum())

metric_1, metric_2, metric_3, metric_4 = st.columns(4)
metric_1.metric("Inspection candidates", f"{len(ranked)}")
metric_2.metric("High-priority candidates", f"{high_count}")
metric_3.metric("Highest priority score", f"{ranked.iloc[0]['priority_score']:.1f}/100")
metric_4.metric(
    "Selected site score change",
    f"−{score_change:.1f}" if run_scenario else "Not simulated",
    help="Modelled change in the weighted indicator score for the selected candidate only.",
)

left, right = st.columns([1.55, 1], gap="large")
with left:
    st.subheader("Spatial inspection view")
    map_view = make_map(
        displayed, segments, reports, osm_features,
        map_center=map_center, pilot_locations=active_pilot_locations,
    )
    st_folium(map_view, height=560, width=None, returned_objects=[])
    st.caption("OSM layers: teal drainage · cyan waterways · orange access points. Synthetic layers: blue/amber illustrative corridors · gray reports · colored inspection candidates.")

with right:
    st.subheader("Inspection priority queue")
    priority_table = ranked[["site_name", "priority_score", "risk_band", "evidence_confidence"]].copy()
    priority_table.columns = ["Candidate", "Score", "Priority", "Evidence confidence"]
    priority_table["Score"] = priority_table["Score"].round(1)
    priority_table["Evidence confidence"] = priority_table["Evidence confidence"].map(lambda value: f"{value:.0f}%")
    st.dataframe(priority_table, width="stretch", hide_index=True, height=330)

    st.subheader("Selected candidate")
    st.markdown(f"### {selected_after['site_name']}")
    st.metric("Current modelled priority", f"{selected_after['priority_score']:.1f}/100", delta=f"{score_change:.1f} lower" if run_scenario else None, delta_color="inverse")
    st.progress(int(selected_after["evidence_confidence"]))
    st.caption(f"Evidence completeness indicator: {selected_after['evidence_confidence']:.0f}%")
    st.write(selected_after["inspection_note"])

    contributions = pd.DataFrame(
        {
            "Indicator": ["Runoff convergence", "Waterlogging evidence", "Drainage gap", "Population exposure"],
            "Weighted contribution": [
                selected_after["runoff_convergence"] * 0.30,
                selected_after["waterlogging_evidence"] * 0.30,
                selected_after["scenario_drainage_gap"] * 0.25,
                selected_after["population_exposure"] * 0.15,
            ],
        }
    ).set_index("Indicator")
    st.markdown("**What is driving the score?**")
    st.bar_chart(contributions, horizontal=True)

st.divider()
st.subheader("How the prototype scores inspection priority")
st.latex(r"P = 0.30R + 0.30W + 0.25D + 0.15E")
st.markdown(
    "Where **R** = runoff-convergence indicator, **W** = historical waterlogging-evidence indicator, "
    "**D** = drainage-gap indicator, and **E** = population-exposure indicator. Each input is scaled from 0–100. "
    "This is a transparent baseline heuristic, not a trained machine-learning model or a hydraulic flood simulation."
)

if run_scenario:
    st.success(
        f"Scenario applied to {selected_after['site_name']}: the drainage-gap indicator was reduced by the "
        f"assumed {effectiveness}%. The displayed score changed by {score_change:.1f} points. "
        "This is a sensitivity demonstration, not a prediction of actual flood reduction."
    )
else:
    st.caption("Switch on the hypothetical repair scenario in the sidebar to explore how one intervention changes the selected candidate's modelled priority score.")

with st.expander("Prototype scope, assumptions and limitations"):
    st.markdown(
        """
        **Implemented in this prototype**
        - Interactive map with candidate points, illustrative drainage corridors and synthetic reports.
        - Transparent weighted priority scoring and risk bands.
        - Evidence-completeness indicator.
        - Candidate ranking and indicator-contribution chart.
        - A what-if slider that changes the selected candidate's drainage-gap indicator.

        **Not implemented yet**
        - Real elevation raster ingestion and flow-accumulation processing.
        - Verified municipal drain-network ingestion or underground asset reconstruction.
        - Rainfall-event integration, field-report verification and hydraulic simulation.
        - Model calibration against observed flood outcomes.

        **Important:** The sample locations, indicators, corridor lines and reports are synthetic. The scores must not be used for real municipal decisions.
        """
    )

st.caption("DrainTrace · HackRush 2026 concept prototype · Built for demonstration and further validation")
