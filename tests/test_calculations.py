"""Automated tests for Gokul Dhara Dairy Co-operative LLM Latency Lab calculations."""

from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from calculations import (
    ModelConfig,
    TokenProfile,
    calculate_latency,
    compare_models,
    default_baseline_profile,
    simulate_optimizations,
    simulate_routing,
)


def test_baseline_model_l_calculations() -> None:
    """Verify Model L baseline latency, decode percentage, and cost."""
    metrics = calculate_latency(profile=default_baseline_profile(), model_name="Model L")
    assert metrics.total_input_tokens == 3450
    assert metrics.output_tokens == 280
    assert metrics.prefill_time == pytest.approx(0.43125, rel=1e-5)
    assert metrics.decode_time == pytest.approx(7.0, rel=1e-5)
    assert metrics.network_overhead == pytest.approx(0.4, rel=1e-5)
    assert metrics.ttft == pytest.approx(0.83125, rel=1e-5)
    assert metrics.total_response_time == pytest.approx(7.83125, rel=1e-5)
    assert metrics.decode_percentage == pytest.approx(89.38547, abs=0.01)
    assert metrics.cost.input_cost == pytest.approx(0.138, abs=1e-6)
    assert metrics.cost.output_cost == pytest.approx(0.0336, abs=1e-6)
    assert metrics.cost.total_cost == pytest.approx(0.1716, abs=1e-6)


def test_baseline_model_s_calculations() -> None:
    """Verify Model S baseline latency and cost breakdown."""
    metrics = calculate_latency(profile=default_baseline_profile(), model_name="Model S")
    assert metrics.total_input_tokens == 3450
    assert metrics.prefill_time == pytest.approx(0.1725, rel=1e-5)
    assert metrics.decode_time == pytest.approx(2.54545, abs=1e-4)
    assert metrics.network_overhead == pytest.approx(0.3, rel=1e-5)
    assert metrics.ttft == pytest.approx(0.4725, rel=1e-5)
    assert metrics.total_response_time == pytest.approx(3.01795, abs=1e-4)
    assert metrics.cost.input_cost == pytest.approx(0.0276, abs=1e-6)
    assert metrics.cost.output_cost == pytest.approx(0.0084, abs=1e-6)
    assert metrics.cost.total_cost == pytest.approx(0.036, abs=1e-6)


def test_compare_models_helper() -> None:
    """Verify compare_models returns both Model L and Model S metrics."""
    comparison = compare_models(default_baseline_profile())
    assert comparison["model_l"].total_response_time == pytest.approx(7.83125, rel=1e-5)
    assert comparison["model_s"].total_response_time == pytest.approx(3.01795, abs=1e-4)


def test_optimization_scenarios() -> None:
    """Verify Scenario A (3.83125 s) and Scenario B (3.68125 s) on Model L."""
    result = simulate_optimizations(
        output_optimization_enabled=True,
        history_summarization_enabled=True,
    )
    scenarios = {s.id: s for s in result.scenarios}

    assert scenarios["original"].metrics.total_input_tokens == 3450
    assert scenarios["original"].metrics.output_tokens == 280
    assert scenarios["original"].metrics.total_response_time == pytest.approx(7.83125, rel=1e-5)

    assert scenarios["scenario_a"].metrics.total_input_tokens == 3450
    assert scenarios["scenario_a"].metrics.output_tokens == 120
    assert scenarios["scenario_a"].metrics.ttft == pytest.approx(0.83125, rel=1e-5)
    assert scenarios["scenario_a"].metrics.total_response_time == pytest.approx(3.83125, rel=1e-5)

    assert scenarios["scenario_b"].metrics.total_input_tokens == 2250
    assert scenarios["scenario_b"].metrics.output_tokens == 120
    assert scenarios["scenario_b"].metrics.ttft == pytest.approx(0.68125, rel=1e-5)
    assert scenarios["scenario_b"].metrics.total_response_time == pytest.approx(3.68125, rel=1e-5)

    history_only = simulate_optimizations(
        output_optimization_enabled=False,
        history_summarization_enabled=True,
    )
    assert history_only.active_scenario.metrics.total_input_tokens == 2250
    assert history_only.active_scenario.metrics.output_tokens == 280
    assert history_only.active_scenario.metrics.total_response_time == pytest.approx(
        7.68125, rel=1e-5
    )


def test_routing_calculations_and_costs() -> None:
    """Verify 70/30 routing latencies and separate input/output INR costs."""
    result = simulate_routing(simple_intent_percentage=70.0, complex_intent_percentage=30.0)

    assert result.simple_model_metrics.total_input_tokens == 2250
    assert result.simple_model_metrics.output_tokens == 120
    assert result.simple_model_metrics.total_response_time == pytest.approx(1.50341, abs=1e-4)
    assert result.simple_model_metrics.cost.input_cost == pytest.approx(0.018, abs=1e-6)
    assert result.simple_model_metrics.cost.output_cost == pytest.approx(0.0036, abs=1e-6)
    assert result.simple_model_metrics.cost.total_cost == pytest.approx(0.0216, abs=1e-6)

    assert result.complex_model_metrics.total_response_time == pytest.approx(3.68125, rel=1e-5)
    assert result.complex_model_metrics.cost.input_cost == pytest.approx(0.09, abs=1e-6)
    assert result.complex_model_metrics.cost.output_cost == pytest.approx(0.0144, abs=1e-6)
    assert result.complex_model_metrics.cost.total_cost == pytest.approx(0.1044, abs=1e-6)

    assert result.average_response_time == pytest.approx(2.15676, abs=1e-4)
    assert result.average_cost == pytest.approx(0.04644, abs=1e-6)
    assert len(result.strategies) == 3


def test_zero_large_and_invalid_inputs() -> None:
    """Verify boundary profiles and error handling for invalid inputs."""
    zero_profile = TokenProfile(0, 0, 0, 0, 0)
    zero_metrics = calculate_latency(profile=zero_profile, model_name="Model L")
    assert zero_metrics.total_response_time == pytest.approx(0.4)
    assert zero_metrics.cost.total_cost == pytest.approx(0.0)

    large_profile = TokenProfile(500_000, 2_000_000, 400_000, 100_000, 50_000)
    large_metrics = calculate_latency(profile=large_profile, model_name="Model L")
    assert large_metrics.total_input_tokens == 3_000_000
    assert large_metrics.total_response_time == pytest.approx(1625.4)

    with pytest.raises(ValueError):
        calculate_latency(profile=TokenProfile(-1, 100, 50, 10, 20), model_name="Model L")

    with pytest.raises(ValueError):
        calculate_latency(profile=default_baseline_profile(), model_name="Unknown")

    with pytest.raises(ValueError):
        calculate_latency(profile=default_baseline_profile(), model_name="")

    zero_prefill = ModelConfig("Bad1", "Test", 0, 40, 0.4, 40, 120, 90)
    with pytest.raises(ValueError):
        calculate_latency(profile=default_baseline_profile(), model_config=zero_prefill)

    zero_decode = ModelConfig("Bad2", "Test", 8000, 0, 0.4, 40, 120, 90)
    with pytest.raises(ValueError):
        calculate_latency(profile=default_baseline_profile(), model_config=zero_decode)

    with pytest.raises(ValueError):
        simulate_routing(simple_intent_percentage=60.0, complex_intent_percentage=30.0)

    with pytest.raises(ValueError):
        simulate_routing(simple_intent_percentage=110.0, complex_intent_percentage=-10.0)
