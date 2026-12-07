import pytest

from draintrace_engine import calculate_priority_score, risk_band


def test_priority_score_uses_documented_weights():
    values = {
        "runoff_convergence": 100,
        "waterlogging_evidence": 100,
        "drainage_gap": 100,
        "population_exposure": 100,
    }
    assert calculate_priority_score(values) == 100.0


def test_priority_score_for_zero_inputs():
    values = {
        "runoff_convergence": 0,
        "waterlogging_evidence": 0,
        "drainage_gap": 0,
        "population_exposure": 0,
    }
    assert calculate_priority_score(values) == 0.0


def test_rejects_out_of_range_input():
    values = {
        "runoff_convergence": 101,
        "waterlogging_evidence": 50,
        "drainage_gap": 50,
        "population_exposure": 50,
    }
    with pytest.raises(ValueError):
        calculate_priority_score(values)


def test_risk_bands():
    assert risk_band(70) == "High"
    assert risk_band(69.9) == "Moderate"
    assert risk_band(45) == "Moderate"
    assert risk_band(44.9) == "Low"


def test_intervention_changes_only_selected_site():
    import pandas as pd
    from draintrace_engine import enrich_hotspots, simulate_intervention

    sample = pd.DataFrame(
        [
            {"site_id": "A", "runoff_convergence": 80, "waterlogging_evidence": 70, "drainage_gap": 90, "population_exposure": 60},
            {"site_id": "B", "runoff_convergence": 50, "waterlogging_evidence": 40, "drainage_gap": 30, "population_exposure": 20},
        ]
    )
    baseline = enrich_hotspots(sample)
    scenario = simulate_intervention(baseline, "A", 50)

    assert scenario.loc[scenario["site_id"] == "A", "priority_score"].iloc[0] < baseline.loc[baseline["site_id"] == "A", "priority_score"].iloc[0]
    assert scenario.loc[scenario["site_id"] == "B", "priority_score"].iloc[0] == baseline.loc[baseline["site_id"] == "B", "priority_score"].iloc[0]
