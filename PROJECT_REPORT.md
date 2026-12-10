Project Report: LLM Latency Lab — Gokul Dhara Dairy Co-operative
Case Study: Case Study 91 (CO1) — Where Does Response Time Go? Prefill, Decode, Time-to-First-Token and Streaming
Organization Context: Gokul Dhara Dairy Co-operative
Project Folder: LLM_CsaeStudy-91
Case Study Reference: LLM-CaseStudy-91.pdf
Date: December 10, 2026

1. Executive Summary
LLM Latency Lab is an interactive, Python-only inference performance and cost analysis application built using Streamlit and Plotly for the Gokul Dhara Dairy Co-operative mobile chatbot case study. Designed with a strict monochrome dark-charcoal editorial interface, the application provides users with interactive tools to decompose total response time, compare large and small hosted models, simulate token optimisation strategies, and evaluate weighted multi-model routing through analytical charts.

The application operates entirely locally using deterministic mathematical models without external LLM API keys or database dependencies, ensuring reproducible calculations, immediate UI responsiveness, and centralized validation across all five analytical views.

2. Objectives & Scope
2.1 Key Objectives
Latency Decomposition & Diagnosis: Break total inference latency into fixed network/queue overhead, parallel prefill processing, and sequential output decode so bottlenecks (such as decode accounting for 89.39% of baseline Model L time) are immediately clear.
Model-to-Model Comparison: Evaluate Model L (Large) and Model S (Small) side by side across prefill time, Time to First Token (TTFT), decode time, total response time, decode share, and request cost in INR (₹), while supporting live token-length adjustments.
Prompt & Output Optimisation Simulation: Model two independent engineering interventions—capping replies from 280 to 120 tokens (Scenario A) and summarising conversation history from 1,800 to 600 tokens (Scenario B)—with dynamic recalculation of latency savings.
Intelligent Intent Routing: Simulate weighted traffic splitting between Model S for simple requests (70% default) and Model L for complex requests (30% default) on the optimised token profile, computing separate input/output INR costs without inventing unsupported combined accuracy figures.
Streaming & Methodology Education: Clarify why token streaming reduces perceived waiting time down to TTFT without altering total generation duration, and document when buffered non-streaming responses are mandatory (such as structured JSON outputs).
Monochrome Editorial User Experience: Deliver a clean, dark-charcoal dashboard (`#0E0F11` canvas, `#16171A` 16px-rounded cards, grayscale Plotly charts, and pill-style sidebar navigation) prioritising numerical readability and tabular alignment.

3. Technology Stack
| Layer | Technology | Description |
| :--- | :--- | :--- |
| Framework | Streamlit (>=1.40.0) | Python-based web UI framework driving layout, state, and navigation |
| Language | Python 3.13 | Strongly typed application logic, dataclasses, and deterministic math engine |
| Calculation Engine | `calculations.py` | Immutable dataclasses, input validation, latency, cost, optimisation, and routing modules |
| Data Visualization | Plotly (>=5.24.0) | Interactive grayscale stacked bar, grouped bar, and donut charts with dark hover tooltips |
| Tabular Support | Pandas (>=2.2.0) | Supporting analytical data structures in the Python environment |
| Testing | Pytest (>=8.3.0) | Automated unit verification covering baseline metrics, optimisations, routing, and error handling |
| Architecture | Single-Source Engine + Keyed Views | Clean separation between pure mathematical functions (`calculations.py`) and presentation (`app.py`) |

4. System Architecture & Directory Structure
The project code is organized inside LLM_CsaeStudy-91 using a clean, Python-only structure:
```text
LLM_CsaeStudy-91/
├── app.py
│   # Monochrome Streamlit UI, custom CSS tokens, Plotly grayscale charts, and 5-page keyed router
│
├── calculations.py
│   # Centralized configuration constants, dataclasses, validation guards, and deterministic math engine
│
├── tests/
│   └── test_calculations.py
│   # Pytest verification suite covering Model L/S, Scenarios A/B, 70/30 routing, and edge-case errors
│
├── .streamlit/
│   └── config.toml
│   # Dark theme tokens (primaryColor=#D4D6DC, backgroundColor=#0E0F11, secondaryBackgroundColor=#16171A)
│
├── requirements.txt
│   # Minimal runtime and test dependencies (streamlit, plotly, pandas, pytest)
│
├── README.md
│   # Project overview, mathematical formulas, architecture summary, and run commands
│
└── LLM-CaseStudy-91.pdf
    # Source academic case study specification for Gokul Dhara Dairy Co-operative
```

5. Key Features & Implementation Details
5.1 Monochrome Dark Editorial Theme
Color Scheme: Deep charcoal-black canvas (`#0E0F11`), sidebar surface (`#111214`), rounded card containers (`#16171A`), subtle borders (`#26282D`), crisp primary typography (`#F4F5F6`), secondary labels (`#A1A6AF`), and strictly grayscale chart accents (`#D4D6DC`, `#989CA4`, `#52555C`) with dark `#1D1E22` hover tooltips.
Indian Rupee Currency (₹): All cost metrics are displayed in INR with five-decimal precision (`₹0.04644`) and tabular numerals (`font-variant-numeric: tabular-nums`).
Sidebar Pill Navigation: Custom rounded navigation buttons (`Overview`, `Latency Analysis`, `Optimisation Lab`, `Model Routing`, `Streaming & Methodology`) paired with a keyed container router (`section_0`–`section_4`) so page switches clear stale DOM elements cleanly.

5.2 Overview Dashboard & Task 111.1 Mechanics
Top KPI Cards: Showcases Original Latency (`7.83125 s` on baseline Model L with `3,450` input / `280` output tokens) alongside Optimised Latency (`3.68125 s`, `↓ 52.99%`) and the combined 70/30 routed target (`2.15676 s`, `↓ 72.46%`, `₹0.04644` average cost).
Latency Breakdown (Model L): Horizontal stacked Plotly bar chart decomposing baseline Model L into fixed Overhead (`0.40 s`), Prefill (`0.43125 s`), and Decode (`7.00 s`).
Decode Contribution Donut: Compact grayscale donut highlighting `89.4%` (`89.39%` exact) of total latency spent decoding output tokens.
Key Insight & Task 111.1 Expander: Refutes the initial network-delay hypothesis and contrasts parallel input Prefill (`8,000–20,000 tok/s`) with sequential memory-bound Decode (`40–110 tok/s`).

5.3 Latency Analysis & Interactive Token Calculator (Task 111.2)
Side-by-Side Model Cards: Evaluates `Model L (Large)` (`7.83125 s`, TTFT `0.83125 s`, cost `₹0.17160`) and `Model S (Small)` (`3.01795 s`, TTFT `0.47250 s`, cost `₹0.03600`) at baseline.
Parameter Specification Table: Displays `Prefill Speed`, `Decode Speed`, `Fixed Overhead`, `Input / Output Price (₹/M)`, and live `Total Input / Output Tokens`.
Latency Comparison Grouped Bar Chart: Grayscale grouped bar graph comparing `Prefill`, `TTFT`, `Decode`, and `Total` across both models with `<extra></extra>` dark hover templates.
Interactive Request Token Profile: Five live sliders (`System prompt tokens`, `Conversation history tokens`, `Retrieved account tokens`, `User message tokens`, `Output reply tokens`) with a `Reset Baseline` button restoring `1,200 / 1,800 / 400 / 50 / 280`.

5.4 Optimisation Lab (Task 111.3)
Independent Toggle Controls:
- Reduce Output Tokens (`280 → 120 tokens`): Simulates concise response constraints.
- Summarise History (`1,800 → 600 tokens`): Simulates replacing raw chat logs with a summary.
Live Status Pills & Reset Button: Reports the active scenario name, recalculated `TTFT`, `Total` time, and `% Saved`, plus a `Reset Baseline` button (`_reset_optimisation_toggles`).
Scenario Comparison Table: Evaluates `Baseline` (`7.83125 s`), `A. 120 Output Tokens` (`3.83125 s`, `↓ 51.08%`), and `B. 120 Tokens + Summary` (`3.68125 s`, `↓ 52.99%`) on Model L, explaining why output truncation (`4.00000 s` saved) dominates input trimming (`0.15000 s` saved).

5.5 Intelligent Model Routing (Task 111.4)
Unified 70/30 Routing Control Card: Evaluates the optimised `2,250 input / 120 output` token profile using a single linked slider (`0–100%`) and synchronized two-tone split bar ensuring Simple (`Model S`) + Complex (`Model L`) shares always total `100%`, with a `Reset 70/30` button.
Routing Distribution & Results Breakdown:
- Donut visualization reflecting live `Simple / Complex` split.
- Aligned results card showing tier-level latency and separate INR costs: `Model S` (`1.50341 s`, Input `₹0.01800`, Output `₹0.00360`, Total `₹0.02160`) and `Model L` (`3.68125 s`, Input `₹0.09000`, Output `₹0.01440`, Total `₹0.10440`).
- Weighted Averages: `2.15676 s` average response time and `₹0.04644` average cost per request at `70/30`.
Quality Trade-Off Handling: Reports benchmark accuracy (`94%` Model L vs. `88%` Model S on `300` test chats), notes equal performance on simple intents (`70%` of requests), and avoids fabricating a combined accuracy figure.

5.6 Streaming Semantics & Formula Reference (Tasks 111.3(c) & 111.4(b))
Streaming Timeline Diagram: Static visual timeline on baseline Model L illustrating first-token arrival at `TTFT (0.83125 s)` followed by `7.00 s` of progressive token streaming to `Total (7.83125 s)`.
Key Formulas Reference: Consolidated monospace reference listing prefill, decode, TTFT, total latency, separate token pricing, and weighted routing equations.
Structured Output Constraint Banner: Explains why streaming is unsuitable when downstream consumers require a complete, valid JSON object (e.g., automated subscription pauses, billing updates, or schema-validated tool calls).

6. Mathematical Engine & Validation Design
All domain constants, typed schemas, and calculations reside centrally in `calculations.py`.

6.1 Core Configuration & Request Schemas
```python
@dataclass(frozen=True)
class ModelConfig:
    name: str
    type: str
    prefill_speed: float
    decode_speed: float
    network_overhead: float
    input_price_per_million: float
    output_price_per_million: float
    accuracy: float

@dataclass(frozen=True)
class TokenProfile:
    system_prompt_tokens: int
    conversation_history_tokens: int
    retrieved_account_tokens: int
    user_message_tokens: int
    output_tokens: int
```

6.2 Inference Latency & Cost Equations
```text
total_input_tokens = system_prompt + conversation_history + retrieved_account + user_message
prefill_time       = total_input_tokens / prefill_speed
decode_time        = output_tokens / decode_speed
ttft               = network_overhead + prefill_time
total_response_time = network_overhead + prefill_time + decode_time
decode_percentage  = (decode_time / total_response_time) * 100

input_cost         = (total_input_tokens * input_price_per_million) / 1,000,000
output_cost        = (output_tokens * output_price_per_million) / 1,000,000
total_cost         = input_cost + output_cost
```

6.3 Weighted Routing & Validation Guards
```text
average_response_time = (simple_pct * model_s_latency + complex_pct * model_l_latency) / 100
average_cost          = (simple_pct * model_s_cost    + complex_pct * model_l_cost) / 100
```
Validation rules implemented in `validate_token_profile`, `validate_model_config`, `get_model_config`, and `validate_routing_percentages` raise explicit `ValueError` exceptions for negative token counts, zero or negative model speeds, unknown or empty model identifiers, negative pricing/overhead, and routing splits that do not sum to `100%`.

7. Testing & Quality Assurance
Automated unit verification in `tests/test_calculations.py` validates baseline Model L and Model S outputs, helper comparisons, Scenario A and Scenario B optimisations, 70/30 routing costs, boundary inputs (`0` and `3,000,000` tokens), and strict `ValueError` validation guards.

7.1 Automated Test Results (6/6 Passed)
```text
============================= test session starts ==============================
platform darwin -- Python 3.13.16, pytest-9.2.0, pluggy-1.7.0 -- /Users/viketh/Desktop/LLM_CsaeStudy-91/.venv/bin/python
cachedir: .pytest_cache
rootdir: /Users/viketh/Desktop/LLM_CsaeStudy-91
plugins: anyio-4.16.0
collecting ... 
collected 6 items                                                              

tests/test_calculations.py::test_baseline_model_l_calculations PASSED    [ 16%]
tests/test_calculations.py::test_baseline_model_s_calculations PASSED    [ 33%]
tests/test_calculations.py::test_compare_models_helper PASSED            [ 50%]
tests/test_calculations.py::test_optimization_scenarios PASSED           [ 66%]
tests/test_calculations.py::test_routing_calculations_and_costs PASSED   [ 83%]
tests/test_calculations.py::test_zero_large_and_invalid_inputs PASSED    [100%]

============================== 6 passed in 0.02s ===============================
```

8. Setup & Execution Instructions
8.1 Prerequisites
Python 3.13 or later (`python3.13`)
`pip` package manager and virtual environment (`venv`)

8.2 Installation Steps
```bash
# 1. Enter the project directory
cd /Users/viketh/Desktop/LLM_CsaeStudy-91

# 2. Create and activate a virtual environment
python3.13 -m venv .venv
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run syntax check and automated test suite
python -m py_compile app.py calculations.py tests/test_calculations.py
pytest -v tests/test_calculations.py

# 5. Launch the Streamlit application
streamlit run app.py
```

9. Case Study Deliverables & Verified Metrics Summary
| Task / Component | Scope Covered | Verified Output / Value |
| :--- | :--- | :--- |
| Task 111.1 (`Overview`) | Parallel prefill vs. sequential decode diagnosis | `7.83125 s` Model L baseline (`89.39%` / `7.00 s` decode) |
| Task 111.2 (`Latency Analysis`) | Model L vs. Model S latency, TTFT, and INR cost comparison | Model L: `7.83125 s` (`₹0.17160`) vs. Model S: `3.01795 s` (`₹0.03600`) |
| Task 111.3 (`Optimisation Lab`) | Output cap (`280 → 120`) and history summary (`1,800 → 600`) | Scenario A: `3.83125 s` (`↓ 51.08%`); Scenario B: `3.68125 s` (`↓ 52.99%`) |
| Task 111.4 (`Model Routing`) | 70/30 traffic split on `2,250 / 120` profile + cost separation | `2.15676 s` avg latency (`↓ 72.46%` vs. baseline), `₹0.04644` avg cost |
| Tasks 111.3(c) & 111.4(b) (`Streaming`) | Perceived wait-time timeline & structured JSON suitability | `TTFT = 0.83125 s` first token; buffered mode required for JSON validation |

10. Conclusion
LLM Latency Lab fulfills all technical requirements of Case Study 91 (Gokul Dhara Dairy Co-operative) within a lightweight, self-contained Python and Streamlit architecture. By centralizing deterministic inference calculations in `calculations.py`, verifying edge cases with automated Pytest coverage, and presenting results in a cohesive monochrome editorial interface, the application demonstrates clearly where LLM response time goes and how prompt optimisation and intelligent model routing reduce both latency and operational cost.
