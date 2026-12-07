"""Transparent scoring functions for the DrainTrace demo prototype.

This module intentionally uses an interpretable weighted heuristic rather than
claiming to contain a trained ML model or a hydraulic flood simulation.
"""

from __future__ import annotations

from typing import Mapping

import pandas as pd

WEIGHTS = {
    "runoff_convergence": 0.30,
    "waterlogging_evidence": 0.30,
    "drainage_gap": 0.25,
    "population_exposure": 0.15,
}


def calculate_priority_score(values: Mapping[str, float]) -> float:
    """Return a 0-100 weighted inspection-priority score."""
    required = tuple(WEIGHTS)
    missing = [key for key in required if key not in values]
    if missing:
        raise ValueError(f"Missing score inputs: {', '.join(missing)}")

    score = 0.0
    for key, weight in WEIGHTS.items():
        value = float(values[key])
        if not 0 <= value <= 100:
            raise ValueError(f"{key} must be between 0 and 100; received {value}")
        score += value * weight
    return round(score, 1)


def risk_band(score: float) -> str:
    """Map a priority score to a simple demonstration priority band."""
    if score >= 70:
        return "High"
    if score >= 45:
        return "Moderate"
    return "Low"


def enrich_hotspots(hotspots: pd.DataFrame) -> pd.DataFrame:
    """Add baseline scores and risk bands to hotspot rows."""
    required_columns = ["runoff_convergence", "waterlogging_evidence", "drainage_gap", "population_exposure"]
    missing = [column for column in required_columns if column not in hotspots.columns]
    if missing:
        raise ValueError(f"Hotspot data is missing columns: {', '.join(missing)}")

    result = hotspots.copy()
    result["scenario_drainage_gap"] = result["drainage_gap"].astype(float)
    result["priority_score"] = result.apply(calculate_priority_score, axis=1)
    result["risk_band"] = result["priority_score"].apply(risk_band)
    return result


def simulate_intervention(hotspots: pd.DataFrame, site_id: str, effectiveness_percent: float) -> pd.DataFrame:
    """Apply a hypothetical reduction to one site's drainage-gap indicator.

    The slider represents an assumed change in an indicator, not measured
    intervention performance or a model of actual flood-depth reduction.
    """
    if not 0 <= effectiveness_percent <= 100:
        raise ValueError("effectiveness_percent must be between 0 and 100")

    if site_id not in hotspots["site_id"].astype(str).values:
        raise ValueError(f"Unknown site_id: {site_id}")

    result = hotspots.copy()
    result["site_id"] = result["site_id"].astype(str)
    result["scenario_drainage_gap"] = result["drainage_gap"].astype(float)
    mask = result["site_id"] == str(site_id)
    original_gap = result.loc[mask, "drainage_gap"].astype(float)
    result.loc[mask, "scenario_drainage_gap"] = original_gap * (1 - effectiveness_percent / 100)

    result["priority_score"] = result.apply(
        lambda row: calculate_priority_score(
            {
                "runoff_convergence": row["runoff_convergence"],
                "waterlogging_evidence": row["waterlogging_evidence"],
                "drainage_gap": row["scenario_drainage_gap"],
                "population_exposure": row["population_exposure"],
            }
        ),
        axis=1,
    )
    result["risk_band"] = result["priority_score"].apply(risk_band)
    return result
