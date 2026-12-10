# LLM Latency Lab — Gokul Dhara Dairy Co-operative

A lightweight, Python-only **Streamlit** application investigating LLM inference latency, token economics, prompt optimisation, streaming perception, and intelligent model routing based on Case Study **91 Gokul Dhara Dairy Co-operative — *Where Does Response Time Go? Prefill, Decode, Time-to-First-Token and Streaming (CO1)***.

---

## Project Description

Gokul Dhara Dairy Co-operative's mobile chat assistant handles milk subscriptions, delivery pauses, and billing support, with customers experiencing ~7.8 seconds (`7.83125 s`) average reply latency. This application decomposes response time into fixed overhead, parallel prefill, and sequential decode across **Model L** (Large) and **Model S** (Small), and demonstrates how output length limits, context summarisation, streaming, and intent-based routing reduce latency and INR cost per request.

---

## Features

- **Overview**: Summarises the Gokul Dhara problem statement, baseline vs optimised results (`7.83125 s` → `3.68125 s` → `2.15676 s` routed, `₹0.04644` cost/request), Model L's decode bottleneck (`89.39%`), and **Task 111.1** prefill/decode mechanics and formulas.
- **Latency Analysis (Task 111.2)**: Displays Model L and Model S specifications, interactive token sliders defaulting to the baseline profile (`3,450` input / `280` output tokens), live latency & INR cost tables, and a grayscale breakdown chart.
- **Optimisation Lab (Task 111.3)**: Interactive toggles and comparison table for **Scenario A** (`280 → 120` output tokens, `3.83125 s`) and **Scenario B** (`120` output + `600`-token history summary, `3.68125 s`), explaining why reducing sequential decode outweighs reducing parallel prefill.
- **Model Routing (Task 111.4)**: Interactive routing split slider (default `70%` simple → Model S, `30%` complex → Model L) on the optimised `2,250 / 120` profile, showing separate input/output INR costs, weighted latency (`2.15676 s`), weighted cost (`₹0.04644`), and the `94%` vs `88%` accuracy trade-off without inventing a combined accuracy score.
- **Streaming & Methodology**: Explains why streaming lowers perceived wait time to TTFT (`0.83125 s`) without reducing total generation time, provides a static TTFT + decode timeline, explains why streaming is unsuitable when complete valid JSON objects are required, and lists all calculation formulas.

---

## Technology Stack

- **Python 3.13**
- **Streamlit** — Monochrome dark-charcoal UI and interactive controls
- **Plotly** — Grayscale latency and routing comparison charts
- **Pandas** — Structured comparison tables
- **Pytest** — Automated unit and scenario verification

---

## Installation Instructions

From the project root directory (`/Users/viketh/Desktop/LLM_CsaeStudy-91`):

```bash
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## Running Instructions

Start the Streamlit application:

```bash
streamlit run app.py
```

Then open [http://localhost:8501](http://localhost:8501) in your browser.

---

## Testing Instructions

Verify all mathematical formulas, optimisation scenarios, routing weights, INR costs, and error handling:

```bash
pytest -v tests/test_calculations.py
```

---

## Project Structure

```text
LLM_CsaeStudy-91/
│
├── app.py                     # Monochrome Streamlit UI (5 sidebar sections)
├── calculations.py            # Centralized latency, cost, optimisation & routing engine
├── requirements.txt           # Python dependencies
├── README.md                  # Project documentation
├── LLM-CaseStudy-91.pdf       # Original case study specification
│
└── tests/
    └── test_calculations.py   # Automated Pytest suite
```
