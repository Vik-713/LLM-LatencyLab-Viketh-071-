"""Centralized calculation engine for Gokul Dhara Dairy Co-operative LLM Latency Lab."""

from dataclasses import dataclass
from typing import Dict


CURRENCY = "INR"


@dataclass(frozen=True)
class ModelConfig:
    """Immutable configuration for a hosted LLM model profile."""

    name: str
    type: str
    prefill_speed: float
    decode_speed: float
    network_overhead: float
    input_price_per_million: float
    output_price_per_million: float
    accuracy: float


MODELS: Dict[str, ModelConfig] = {
    "Model L": ModelConfig(
        name="Model L",
        type="Large",
        prefill_speed=8000.0,
        decode_speed=40.0,
        network_overhead=0.4,
        input_price_per_million=40.0,
        output_price_per_million=120.0,
        accuracy=94.0,
    ),
    "Model S": ModelConfig(
        name="Model S",
        type="Small",
        prefill_speed=20000.0,
        decode_speed=110.0,
        network_overhead=0.3,
        input_price_per_million=8.0,
        output_price_per_million=30.0,
        accuracy=88.0,
    ),
}

BASELINE_REQUEST_PROFILE: Dict[str, int] = {
    "system_prompt_tokens": 1200,
    "conversation_history_tokens": 1800,
    "retrieved_account_tokens": 400,
    "user_message_tokens": 50,
    "output_tokens": 280,
    "target_output_tokens": 120,
}

OPTIMIZATION_PROFILE: Dict[str, int] = {
    "conversation_history_tokens": 600,
    "output_tokens": 120,
}

ROUTING_DEFAULTS: Dict[str, object] = {
    "simple_intent_percentage": 70.0,
    "complex_intent_percentage": 30.0,
    "simple_model": "Model S",
    "complex_model": "Model L",
}


@dataclass(frozen=True)
class TokenProfile:
    """Token counts representing an LLM prompt and generated reply."""

    system_prompt_tokens: int
    conversation_history_tokens: int
    retrieved_account_tokens: int
    user_message_tokens: int
    output_tokens: int


@dataclass(frozen=True)
class CostBreakdown:
    """Computed token cost breakdown in INR."""

    input_cost: float
    output_cost: float
    total_cost: float
    currency: str = CURRENCY


@dataclass(frozen=True)
class LatencyMetrics:
    """Full latency and cost metrics for a single model evaluation."""

    model_name: str
    model_type: str
    total_input_tokens: int
    output_tokens: int
    prefill_time: float
    decode_time: float
    network_overhead: float
    ttft: float
    total_response_time: float
    decode_percentage: float
    prefill_percentage: float
    network_percentage: float
    cost: CostBreakdown


@dataclass(frozen=True)
class OptimizationScenarioResult:
    """Computed metrics and savings for a single optimisation scenario."""

    id: str
    label: str
    description: str
    output_optimized: bool
    history_summarized: bool
    metrics: LatencyMetrics
    time_saved_seconds: float
    latency_reduction_percentage: float
    cost_saved_inr: float
    cost_reduction_percentage: float


@dataclass(frozen=True)
class OptimizationSimulationResult:
    """Complete optimisation simulation output including canonical scenarios and active toggle."""

    model_name: str
    output_optimization_enabled: bool
    history_summarization_enabled: bool
    active_scenario: OptimizationScenarioResult
    scenarios: list[OptimizationScenarioResult]


@dataclass(frozen=True)
class RoutingStrategySummary:
    """Summary metrics for a deployment routing strategy."""

    strategy_id: str
    label: str
    simple_percentage: float
    complex_percentage: float
    average_response_time: float
    average_cost: float
    currency: str
    latency_reduction_vs_always_l_pct: float
    cost_reduction_vs_always_l_pct: float


@dataclass(frozen=True)
class RoutingSimulationResult:
    """Complete output from intelligent model routing calculation."""

    simple_intent_percentage: float
    complex_intent_percentage: float
    simple_model_name: str
    complex_model_name: str
    simple_model_metrics: LatencyMetrics
    complex_model_metrics: LatencyMetrics
    average_response_time: float
    average_cost: float
    currency: str
    latency_saved_vs_always_l: float
    latency_reduction_vs_always_l_pct: float
    cost_saved_vs_always_l: float
    cost_reduction_vs_always_l_pct: float
    strategies: list[RoutingStrategySummary]


def get_model_config(model_name: str) -> ModelConfig:
    """Retrieve a model configuration by name or raise ValueError if unknown."""
    if not isinstance(model_name, str) or not model_name.strip():
        raise ValueError("Model identifier must be a non-empty string.")
    normalized = model_name.strip()
    if normalized not in MODELS:
        valid = ", ".join(MODELS.keys())
        raise ValueError(f"Unknown model '{model_name}'. Valid models are: {valid}.")
    return MODELS[normalized]


def default_baseline_profile() -> TokenProfile:
    """Return the canonical baseline TokenProfile (3,450 input / 280 output)."""
    return TokenProfile(
        system_prompt_tokens=BASELINE_REQUEST_PROFILE["system_prompt_tokens"],
        conversation_history_tokens=BASELINE_REQUEST_PROFILE["conversation_history_tokens"],
        retrieved_account_tokens=BASELINE_REQUEST_PROFILE["retrieved_account_tokens"],
        user_message_tokens=BASELINE_REQUEST_PROFILE["user_message_tokens"],
        output_tokens=BASELINE_REQUEST_PROFILE["output_tokens"],
    )


def default_optimized_profile() -> TokenProfile:
    """Return the canonical optimised TokenProfile (2,250 input / 120 output)."""
    return TokenProfile(
        system_prompt_tokens=BASELINE_REQUEST_PROFILE["system_prompt_tokens"],
        conversation_history_tokens=OPTIMIZATION_PROFILE["conversation_history_tokens"],
        retrieved_account_tokens=BASELINE_REQUEST_PROFILE["retrieved_account_tokens"],
        user_message_tokens=BASELINE_REQUEST_PROFILE["user_message_tokens"],
        output_tokens=OPTIMIZATION_PROFILE["output_tokens"],
    )


def validate_token_profile(profile: TokenProfile) -> None:
    """Validate that all token counts are non-negative integers."""
    fields = {
        "system_prompt_tokens": profile.system_prompt_tokens,
        "conversation_history_tokens": profile.conversation_history_tokens,
        "retrieved_account_tokens": profile.retrieved_account_tokens,
        "user_message_tokens": profile.user_message_tokens,
        "output_tokens": profile.output_tokens,
    }
    for name, value in fields.items():
        if value < 0:
            raise ValueError(f"{name} must be non-negative (got {value}).")


def validate_model_config(model: ModelConfig) -> None:
    """Validate model speeds, overhead, and pricing."""
    if model.prefill_speed <= 0:
        raise ValueError(f"prefill_speed must be greater than zero (got {model.prefill_speed}).")
    if model.decode_speed <= 0:
        raise ValueError(f"decode_speed must be greater than zero (got {model.decode_speed}).")
    if model.network_overhead < 0:
        raise ValueError(
            f"network_overhead must be non-negative (got {model.network_overhead})."
        )
    if model.input_price_per_million < 0 or model.output_price_per_million < 0:
        raise ValueError("Model token prices must be non-negative.")


def calculate_cost(
    input_tokens: int,
    output_tokens: int,
    model: ModelConfig,
) -> CostBreakdown:
    """Compute input, output, and total request cost in INR."""
    if input_tokens < 0 or output_tokens < 0:
        raise ValueError("Token counts must be non-negative.")
    if model.input_price_per_million < 0 or model.output_price_per_million < 0:
        raise ValueError("Model token prices must be non-negative.")

    input_cost = (input_tokens * model.input_price_per_million) / 1_000_000.0
    output_cost = (output_tokens * model.output_price_per_million) / 1_000_000.0
    total_cost = input_cost + output_cost

    return CostBreakdown(
        input_cost=input_cost,
        output_cost=output_cost,
        total_cost=total_cost,
        currency=CURRENCY,
    )


def calculate_latency(
    profile: TokenProfile,
    model_name: str | None = None,
    model_config: ModelConfig | None = None,
) -> LatencyMetrics:
    """Calculate prefill, decode, TTFT, total latency, and cost for a request profile."""
    validate_token_profile(profile)

    if model_config is None:
        if model_name is None:
            raise ValueError("Either model_name or model_config must be provided.")
        model = get_model_config(model_name)
    else:
        model = model_config

    validate_model_config(model)

    total_input_tokens = (
        profile.system_prompt_tokens
        + profile.conversation_history_tokens
        + profile.retrieved_account_tokens
        + profile.user_message_tokens
    )

    prefill_time = total_input_tokens / model.prefill_speed
    decode_time = profile.output_tokens / model.decode_speed
    ttft = model.network_overhead + prefill_time
    total_response_time = model.network_overhead + prefill_time + decode_time

    if total_response_time > 0:
        decode_percentage = (decode_time / total_response_time) * 100.0
        prefill_percentage = (prefill_time / total_response_time) * 100.0
        network_percentage = (model.network_overhead / total_response_time) * 100.0
    else:
        decode_percentage = 0.0
        prefill_percentage = 0.0
        network_percentage = 0.0

    cost = calculate_cost(
        input_tokens=total_input_tokens,
        output_tokens=profile.output_tokens,
        model=model,
    )

    return LatencyMetrics(
        model_name=model.name,
        model_type=model.type,
        total_input_tokens=total_input_tokens,
        output_tokens=profile.output_tokens,
        prefill_time=prefill_time,
        decode_time=decode_time,
        network_overhead=model.network_overhead,
        ttft=ttft,
        total_response_time=total_response_time,
        decode_percentage=decode_percentage,
        prefill_percentage=prefill_percentage,
        network_percentage=network_percentage,
        cost=cost,
    )


def compare_models(profile: TokenProfile) -> dict[str, LatencyMetrics]:
    """Evaluate the same request profile across Model L and Model S."""
    return {
        "model_l": calculate_latency(profile=profile, model_name="Model L"),
        "model_s": calculate_latency(profile=profile, model_name="Model S"),
    }


def _build_scenario(
    scenario_id: str,
    label: str,
    description: str,
    profile: TokenProfile,
    baseline_metrics: LatencyMetrics,
    model_name: str,
    output_optimized: bool,
    history_summarized: bool,
) -> OptimizationScenarioResult:
    metrics = calculate_latency(profile=profile, model_name=model_name)
    time_saved = baseline_metrics.total_response_time - metrics.total_response_time
    latency_reduction = (
        (time_saved / baseline_metrics.total_response_time) * 100.0
        if baseline_metrics.total_response_time > 0
        else 0.0
    )
    cost_saved = baseline_metrics.cost.total_cost - metrics.cost.total_cost
    cost_reduction = (
        (cost_saved / baseline_metrics.cost.total_cost) * 100.0
        if baseline_metrics.cost.total_cost > 0
        else 0.0
    )

    return OptimizationScenarioResult(
        id=scenario_id,
        label=label,
        description=description,
        output_optimized=output_optimized,
        history_summarized=history_summarized,
        metrics=metrics,
        time_saved_seconds=time_saved,
        latency_reduction_percentage=latency_reduction,
        cost_saved_inr=cost_saved,
        cost_reduction_percentage=cost_reduction,
    )


def simulate_optimizations(
    baseline_profile: TokenProfile | None = None,
    output_optimization_enabled: bool = True,
    history_summarization_enabled: bool = True,
    target_output_tokens: int = OPTIMIZATION_PROFILE["output_tokens"],
    target_history_tokens: int = OPTIMIZATION_PROFILE["conversation_history_tokens"],
    model_name: str = "Model L",
) -> OptimizationSimulationResult:
    """Simulate output token reduction (Scenario A) and history summarisation (Scenario B)."""
    if target_output_tokens < 0:
        raise ValueError(f"target_output_tokens must be non-negative (got {target_output_tokens}).")
    if target_history_tokens < 0:
        raise ValueError(
            f"target_history_tokens must be non-negative (got {target_history_tokens})."
        )

    base = baseline_profile or default_baseline_profile()
    baseline_metrics = calculate_latency(profile=base, model_name=model_name)

    original = _build_scenario(
        scenario_id="original",
        label="Original Baseline",
        description="Unoptimised baseline profile (3,450 input / 280 output tokens).",
        profile=base,
        baseline_metrics=baseline_metrics,
        model_name=model_name,
        output_optimized=False,
        history_summarized=False,
    )

    scenario_a_profile = TokenProfile(
        system_prompt_tokens=base.system_prompt_tokens,
        conversation_history_tokens=base.conversation_history_tokens,
        retrieved_account_tokens=base.retrieved_account_tokens,
        user_message_tokens=base.user_message_tokens,
        output_tokens=target_output_tokens,
    )
    scenario_a = _build_scenario(
        scenario_id="scenario_a",
        label="Scenario A — Output Cap (120 tok)",
        description=(
            f"Original input context; output replies limited to {target_output_tokens} tokens."
        ),
        profile=scenario_a_profile,
        baseline_metrics=baseline_metrics,
        model_name=model_name,
        output_optimized=True,
        history_summarized=False,
    )

    scenario_b_profile = TokenProfile(
        system_prompt_tokens=base.system_prompt_tokens,
        conversation_history_tokens=target_history_tokens,
        retrieved_account_tokens=base.retrieved_account_tokens,
        user_message_tokens=base.user_message_tokens,
        output_tokens=target_output_tokens,
    )
    scenario_b = _build_scenario(
        scenario_id="scenario_b",
        label="Scenario B — Output Cap + History Summary",
        description=(
            f"Output capped at {target_output_tokens} tokens and conversation history "
            f"summarised to {target_history_tokens} tokens."
        ),
        profile=scenario_b_profile,
        baseline_metrics=baseline_metrics,
        model_name=model_name,
        output_optimized=True,
        history_summarized=True,
    )

    if output_optimization_enabled and history_summarization_enabled:
        active_scenario = scenario_b
    elif output_optimization_enabled and not history_summarization_enabled:
        active_scenario = scenario_a
    elif not output_optimization_enabled and not history_summarization_enabled:
        active_scenario = original
    else:
        history_only_profile = TokenProfile(
            system_prompt_tokens=base.system_prompt_tokens,
            conversation_history_tokens=target_history_tokens,
            retrieved_account_tokens=base.retrieved_account_tokens,
            user_message_tokens=base.user_message_tokens,
            output_tokens=base.output_tokens,
        )
        active_scenario = _build_scenario(
            scenario_id="history_only",
            label="History Summary Only",
            description=(
                f"Conversation history summarised to {target_history_tokens} tokens; "
                f"output remains {base.output_tokens} tokens."
            ),
            profile=history_only_profile,
            baseline_metrics=baseline_metrics,
            model_name=model_name,
            output_optimized=False,
            history_summarized=True,
        )

    return OptimizationSimulationResult(
        model_name=model_name,
        output_optimization_enabled=output_optimization_enabled,
        history_summarization_enabled=history_summarization_enabled,
        active_scenario=active_scenario,
        scenarios=[original, scenario_a, scenario_b],
    )


def validate_routing_percentages(
    simple_intent_percentage: float,
    complex_intent_percentage: float,
) -> None:
    """Validate that routing percentages are in [0, 100] and sum to 100."""
    if simple_intent_percentage < 0 or simple_intent_percentage > 100:
        raise ValueError(
            f"simple_intent_percentage must be between 0 and 100 (got {simple_intent_percentage})."
        )
    if complex_intent_percentage < 0 or complex_intent_percentage > 100:
        raise ValueError(
            f"complex_intent_percentage must be between 0 and 100 (got {complex_intent_percentage})."
        )
    total = simple_intent_percentage + complex_intent_percentage
    if abs(total - 100.0) > 1e-6:
        raise ValueError(
            f"Routing percentages must sum to 100% (got {simple_intent_percentage} + "
            f"{complex_intent_percentage} = {total})."
        )


def simulate_routing(
    simple_intent_percentage: float = float(ROUTING_DEFAULTS["simple_intent_percentage"]),
    complex_intent_percentage: float = float(ROUTING_DEFAULTS["complex_intent_percentage"]),
    profile: TokenProfile | None = None,
    simple_model_name: str = str(ROUTING_DEFAULTS["simple_model"]),
    complex_model_name: str = str(ROUTING_DEFAULTS["complex_model"]),
) -> RoutingSimulationResult:
    """Calculate weighted average response time and cost across two routed models."""
    validate_routing_percentages(simple_intent_percentage, complex_intent_percentage)

    req_profile = profile or default_optimized_profile()
    simple_metrics = calculate_latency(profile=req_profile, model_name=simple_model_name)
    complex_metrics = calculate_latency(profile=req_profile, model_name=complex_model_name)

    average_response_time = (
        (simple_intent_percentage * simple_metrics.total_response_time)
        + (complex_intent_percentage * complex_metrics.total_response_time)
    ) / 100.0

    average_cost = (
        (simple_intent_percentage * simple_metrics.cost.total_cost)
        + (complex_intent_percentage * complex_metrics.cost.total_cost)
    ) / 100.0

    always_l_latency = complex_metrics.total_response_time
    always_l_cost = complex_metrics.cost.total_cost

    latency_saved = always_l_latency - average_response_time
    latency_reduction_pct = (
        (latency_saved / always_l_latency) * 100.0 if always_l_latency > 0 else 0.0
    )

    cost_saved = always_l_cost - average_cost
    cost_reduction_pct = (cost_saved / always_l_cost) * 100.0 if always_l_cost > 0 else 0.0

    always_s_latency_reduction = (
        ((always_l_latency - simple_metrics.total_response_time) / always_l_latency) * 100.0
        if always_l_latency > 0
        else 0.0
    )
    always_s_cost_reduction = (
        ((always_l_cost - simple_metrics.cost.total_cost) / always_l_cost) * 100.0
        if always_l_cost > 0
        else 0.0
    )

    strategies = [
        RoutingStrategySummary(
            strategy_id="always_model_l",
            label="Always Model L",
            simple_percentage=0.0,
            complex_percentage=100.0,
            average_response_time=always_l_latency,
            average_cost=always_l_cost,
            currency=complex_metrics.cost.currency,
            latency_reduction_vs_always_l_pct=0.0,
            cost_reduction_vs_always_l_pct=0.0,
        ),
        RoutingStrategySummary(
            strategy_id="always_model_s",
            label="Always Model S",
            simple_percentage=100.0,
            complex_percentage=0.0,
            average_response_time=simple_metrics.total_response_time,
            average_cost=simple_metrics.cost.total_cost,
            currency=simple_metrics.cost.currency,
            latency_reduction_vs_always_l_pct=always_s_latency_reduction,
            cost_reduction_vs_always_l_pct=always_s_cost_reduction,
        ),
        RoutingStrategySummary(
            strategy_id="intelligent_routing",
            label="Intelligent Routing",
            simple_percentage=simple_intent_percentage,
            complex_percentage=complex_intent_percentage,
            average_response_time=average_response_time,
            average_cost=average_cost,
            currency=simple_metrics.cost.currency,
            latency_reduction_vs_always_l_pct=latency_reduction_pct,
            cost_reduction_vs_always_l_pct=cost_reduction_pct,
        ),
    ]

    return RoutingSimulationResult(
        simple_intent_percentage=simple_intent_percentage,
        complex_intent_percentage=complex_intent_percentage,
        simple_model_name=simple_model_name,
        complex_model_name=complex_model_name,
        simple_model_metrics=simple_metrics,
        complex_model_metrics=complex_metrics,
        average_response_time=average_response_time,
        average_cost=average_cost,
        currency=simple_metrics.cost.currency,
        latency_saved_vs_always_l=latency_saved,
        latency_reduction_vs_always_l_pct=latency_reduction_pct,
        cost_saved_vs_always_l=cost_saved,
        cost_reduction_vs_always_l_pct=cost_reduction_pct,
        strategies=strategies,
    )
