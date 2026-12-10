"""Streamlit UI for Gokul Dhara Dairy Co-operative — LLM Latency Lab."""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from calculations import (
    BASELINE_REQUEST_PROFILE,
    MODELS,
    ROUTING_DEFAULTS,
    TokenProfile,
    calculate_latency,
    compare_models,
    default_baseline_profile,
    default_optimized_profile,
    simulate_optimizations,
    simulate_routing,
)

st.set_page_config(
    page_title="LLM Latency Lab — Gokul Dhara",
    page_icon="▣",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Monochrome Editorial Theme & Layout System
# ---------------------------------------------------------------------------
MONOCHROME_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap');

:root {
    --primary-color: #D4D6DC;
    --bg-canvas: #0E0F11;
    --bg-sidebar: #111214;
    --bg-card: #16171A;
    --bg-card-alt: #1C1E22;
    --border-subtle: #26282D;
    --border-strong: #363940;
    --text-primary: #F4F5F6;
    --text-secondary: #A1A6AF;
    --text-muted: #7C818A;
}

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    color: var(--text-primary);
}

/* Main canvas & remove distracting Streamlit toolbar/branding */
[data-testid="stAppViewContainer"] {
    background-color: var(--bg-canvas);
    color: var(--text-primary);
}

[data-testid="stHeader"] {
    background: transparent !important;
    border-bottom: none !important;
    height: 2.25rem !important;
}

[data-testid="stToolbar"],
[data-testid="stAppDeployButton"],
[data-testid="stMainMenu"],
[data-testid="stDecoration"],
#MainMenu,
footer {
    display: none !important;
}

/* Full-width content area with proper top clearance so headings never clip */
[data-testid="stMainBlockContainer"],
.block-container {
    max-width: 100% !important;
    padding: 2.5rem 2.25rem 2rem 2.25rem !important;
}

@media (max-width: 768px) {
    [data-testid="stMainBlockContainer"],
    .block-container {
        padding: 2.5rem 1.1rem 1.5rem 1.1rem !important;
    }
}

/* Sidebar styling */
[data-testid="stSidebar"] {
    background-color: var(--bg-sidebar);
    border-right: 1px solid #222428;
    min-width: 262px !important;
    max-width: 268px !important;
}

[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {
    padding: 1.35rem 1rem 1.25rem 1rem;
}

/* Sidebar navigation pill buttons */
[data-testid="stSidebar"] .stButton > button {
    width: 100%;
    justify-content: flex-start !important;
    gap: 0.65rem;
    border-radius: 12px !important;
    padding: 0.56rem 0.85rem !important;
    font-size: 0.83rem !important;
    font-weight: 500 !important;
    text-align: left !important;
    box-shadow: none !important;
    transition: background-color 0.15s ease, border-color 0.15s ease, color 0.15s ease;
}

[data-testid="stSidebar"] .stButton > button > div {
    flex: 0 1 auto !important;
    text-align: left !important;
}

[data-testid="stSidebar"] .stButton > button p {
    text-align: left !important;
    white-space: nowrap !important;
    font-size: 0.83rem !important;
}

[data-testid="stSidebar"] .stButton > button[kind="secondary"] {
    background-color: transparent !important;
    border: 1px solid transparent !important;
    color: #9DA2AB !important;
}

[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover {
    background-color: #1A1B1F !important;
    border-color: #26282D !important;
    color: #F4F5F6 !important;
}

[data-testid="stSidebar"] .stButton > button[kind="primary"] {
    background-color: #23252A !important;
    border: 1px solid #363940 !important;
    color: #F4F5F6 !important;
}

/* Subtle monochrome line icons for sidebar nav buttons */
[data-testid="stSidebar"] .stButton > button::before {
    content: "";
    width: 15px;
    height: 15px;
    flex-shrink: 0;
    background-color: currentColor;
    -webkit-mask-size: contain;
    -webkit-mask-repeat: no-repeat;
    -webkit-mask-position: center;
    mask-size: contain;
    mask-repeat: no-repeat;
    mask-position: center;
    opacity: 0.88;
}

[data-testid="stSidebar"] .stElementContainer:nth-of-type(2) button::before {
    -webkit-mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.9' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M3 10.5 12 3l9 7.5V20a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z'/%3E%3C/svg%3E");
    mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.9' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M3 10.5 12 3l9 7.5V20a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z'/%3E%3C/svg%3E");
}
[data-testid="stSidebar"] .stElementContainer:nth-of-type(3) button::before {
    -webkit-mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.9' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M3 3v18h18'/%3E%3Cpath d='M8 16v-5'/%3E%3Cpath d='M13 16V8'/%3E%3Cpath d='M18 16v-8'/%3E%3C/svg%3E");
    mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.9' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M3 3v18h18'/%3E%3Cpath d='M8 16v-5'/%3E%3Cpath d='M13 16V8'/%3E%3Cpath d='M18 16v-8'/%3E%3C/svg%3E");
}
[data-testid="stSidebar"] .stElementContainer:nth-of-type(4) button::before {
    -webkit-mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.9' stroke-linecap='round' stroke-linejoin='round'%3E%3Cline x1='4' y1='21' x2='4' y2='14'/%3E%3Cline x1='4' y1='10' x2='4' y2='3'/%3E%3Cline x1='12' y1='21' x2='12' y2='12'/%3E%3Cline x1='12' y1='8' x2='12' y2='3'/%3E%3Cline x1='20' y1='21' x2='20' y2='16'/%3E%3Cline x1='20' y1='12' x2='20' y2='3'/%3E%3Cline x1='1' y1='14' x2='7' y2='14'/%3E%3Cline x1='9' y1='8' x2='15' y2='8'/%3E%3Cline x1='17' y1='16' x2='23' y2='16'/%3E%3C/svg%3E");
    mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.9' stroke-linecap='round' stroke-linejoin='round'%3E%3Cline x1='4' y1='21' x2='4' y2='14'/%3E%3Cline x1='4' y1='10' x2='4' y2='3'/%3E%3Cline x1='12' y1='21' x2='12' y2='12'/%3E%3Cline x1='12' y1='8' x2='12' y2='3'/%3E%3Cline x1='20' y1='21' x2='20' y2='16'/%3E%3Cline x1='20' y1='12' x2='20' y2='3'/%3E%3Cline x1='1' y1='14' x2='7' y2='14'/%3E%3Cline x1='9' y1='8' x2='15' y2='8'/%3E%3Cline x1='17' y1='16' x2='23' y2='16'/%3E%3C/svg%3E");
}
[data-testid="stSidebar"] .stElementContainer:nth-of-type(5) button::before {
    -webkit-mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.9' stroke-linecap='round' stroke-linejoin='round'%3E%3Ccircle cx='18' cy='18' r='3'/%3E%3Ccircle cx='6' cy='6' r='3'/%3E%3Cpath d='M6 21V9a9 9 0 0 0 9 9'/%3E%3C/svg%3E");
    mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.9' stroke-linecap='round' stroke-linejoin='round'%3E%3Ccircle cx='18' cy='18' r='3'/%3E%3Ccircle cx='6' cy='6' r='3'/%3E%3Cpath d='M6 21V9a9 9 0 0 0 9 9'/%3E%3C/svg%3E");
}
[data-testid="stSidebar"] .stElementContainer:nth-of-type(6) button::before {
    -webkit-mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.9' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M2 6h4'/%3E%3Cpath d='M2 10h4'/%3E%3Cpath d='M2 14h4'/%3E%3Cpath d='M2 18h4'/%3E%3Crect width='16' height='20' x='4' y='2' rx='2'/%3E%3Cpath d='M9.5 8h5'/%3E%3Cpath d='M9.5 12H16'/%3E%3Cpath d='M9.5 16H14'/%3E%3C/svg%3E");
    mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.9' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M2 6h4'/%3E%3Cpath d='M2 10h4'/%3E%3Cpath d='M2 14h4'/%3E%3Cpath d='M2 18h4'/%3E%3Crect width='16' height='20' x='4' y='2' rx='2'/%3E%3Cpath d='M9.5 8h5'/%3E%3Cpath d='M9.5 12H16'/%3E%3Cpath d='M9.5 16H14'/%3E%3C/svg%3E");
}

/* Monochrome controls (sliders, toggles, radios, main buttons) */
[data-baseweb="checkbox"] > div:first-child {
    background-color: #2B2D33 !important;
    border-color: #3C3F47 !important;
}
[data-baseweb="checkbox"]:has(input:checked) > div:first-child {
    background-color: #D4D6DC !important;
    border-color: #D4D6DC !important;
}
[data-baseweb="checkbox"]:has(input:checked) > div:first-child > div {
    background-color: #0E0F11 !important;
}

[data-testid="stSlider"] [role="slider"] {
    background-color: #F4F5F6 !important;
    border-color: #F4F5F6 !important;
    box-shadow: none !important;
}
[data-testid="stSlider"] [data-testid="stSliderThumbValue"] {
    color: #F4F5F6 !important;
}

/* Standardised Bordered Containers */
[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: var(--bg-card);
    border: 1px solid var(--border-subtle) !important;
    border-radius: 16px !important;
    padding: 0.7rem 0.9rem !important;
}

[data-testid="stExpander"] {
    background-color: var(--bg-card);
    border: 1px solid var(--border-subtle) !important;
    border-radius: 16px !important;
}

/* Main area action pill buttons */
[data-testid="stMain"] .stButton > button {
    background-color: #1D1E22;
    color: #F4F5F6;
    border: 1px solid #34373E;
    border-radius: 9999px;
    padding: 0.4rem 1rem;
    font-size: 0.82rem;
    font-weight: 500;
    white-space: nowrap;
}
[data-testid="stMain"] .stButton > button:hover {
    background-color: #F4F5F6;
    color: #0E0F11;
    border-color: #F4F5F6;
}

/* Consistent Typography & Surface Cards */
.page-kicker {
    font-size: 0.72rem;
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: #8E9299;
    margin-bottom: 0.25rem;
}

.page-heading {
    font-size: 1.75rem;
    font-weight: 600;
    letter-spacing: -0.025em;
    color: #F4F5F6;
    margin: 0 0 0.25rem 0;
    line-height: 1.22;
}

.page-sub {
    font-size: 0.92rem;
    color: #A1A6AF;
    margin: 0 0 1.2rem 0;
}

.ui-card {
    background-color: #16171A;
    border: 1px solid #26282D;
    border-radius: 16px;
    padding: 1.15rem 1.3rem;
    height: 100%;
}

.ui-card-title {
    font-size: 0.88rem;
    font-weight: 500;
    color: #A1A6AF;
    margin-bottom: 0.5rem;
}

.ui-card-value {
    font-size: 1.95rem;
    font-weight: 600;
    letter-spacing: -0.03em;
    color: #F4F5F6;
    font-variant-numeric: tabular-nums;
    white-space: nowrap;
    line-height: 1.15;
}

.ui-card-sub {
    font-size: 0.83rem;
    color: #A1A6AF;
    margin-top: 0.35rem;
}

.ui-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.3rem;
    border-radius: 9999px;
    background-color: #23252A;
    border: 1px solid #34373E;
    color: #F4F5F6;
    padding: 0.26rem 0.75rem;
    font-size: 0.82rem;
    font-weight: 500;
    white-space: nowrap;
}

.ui-banner {
    background-color: #16171A;
    border: 1px solid #26282D;
    border-radius: 16px;
    padding: 0.95rem 1.25rem;
    display: flex;
    align-items: center;
    gap: 0.9rem;
}

.ui-banner-icon {
    width: 30px;
    height: 30px;
    border-radius: 9999px;
    border: 1px solid #363940;
    background-color: #1D1E22;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    color: #F4F5F6;
    font-size: 0.85rem;
}

.ui-banner-title {
    font-size: 0.88rem;
    font-weight: 600;
    color: #F4F5F6;
}

.ui-banner-text {
    font-size: 0.84rem;
    color: #B4B8C0;
    margin-top: 0.1rem;
    line-height: 1.48;
}

.ui-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 0.85rem;
}
.ui-table th {
    text-align: left;
    color: #A1A6AF;
    font-weight: 500;
    padding: 0.58rem 0.7rem;
    border-bottom: 1px solid #26282D;
    white-space: nowrap;
}
.ui-table td {
    padding: 0.62rem 0.7rem;
    color: #F4F5F6;
    border-bottom: 1px solid #1F2126;
    font-variant-numeric: tabular-nums;
    white-space: nowrap;
}
.ui-table tr:last-child td {
    border-bottom: none;
}

.ui-table th.num,
.ui-table td.num {
    text-align: right;
}

.formula-line {
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 0.8rem;
    color: #E2E4E9;
    line-height: 1.8;
}

.split-bar-track {
    width: 100%;
    height: 8px;
    border-radius: 9999px;
    background-color: #2A2C32;
    overflow: hidden;
    display: flex;
    margin-top: 0.35rem;
}
</style>
"""

st.markdown(MONOCHROME_CSS, unsafe_allow_html=True)


def render_heading(section_label: str, title: str, subtitle: str) -> None:
    """Render clean editorial section kicker, heading, and subtitle."""
    st.markdown(
        f'<div class="page-kicker">LLM Latency Lab · {section_label}</div>'
        f'<div class="page-heading">{title}</div>'
        f'<div class="page-sub">{subtitle}</div>',
        unsafe_allow_html=True,
    )


def style_grayscale_fig(fig: go.Figure, height: int = 205) -> go.Figure:
    """Apply strict grayscale minimal styling to Plotly figures."""
    fig.update_layout(
        height=height,
        margin=dict(l=8, r=8, t=30, b=8),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color="#A1A6AF", size=11),
        legend=dict(
            orientation="h",
            traceorder="normal",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0.0,
            font=dict(color="#D4D6DC", size=11),
        ),
        xaxis=dict(
            gridcolor="#222429",
            zerolinecolor="#2A2C32",
            tickfont=dict(color="#A1A6AF"),
        ),
        yaxis=dict(
            gridcolor="#222429",
            zerolinecolor="#2A2C32",
            tickfont=dict(color="#A1A6AF"),
        ),
        hoverlabel=dict(
            bgcolor="#1D1E22",
            bordercolor="#363940",
            font=dict(color="#F4F5F6", size=12),
        ),
    )
    return fig


def make_donut_chart(
    labels: list[str],
    values: list[float],
    colors: list[str],
    center_text: str,
    show_legend: bool = False,
    height: int = 175,
) -> go.Figure:
    """Build a compact grayscale donut chart."""
    fig = go.Figure(
        data=[
            go.Pie(
                labels=labels,
                values=values,
                hole=0.68,
                marker=dict(colors=colors, line=dict(color="#16171A", width=2)),
                textinfo="none",
                sort=False,
                direction="clockwise",
                hovertemplate="<b>%{label}</b><br>%{percent}<extra></extra>",
            )
        ]
    )
    fig.add_annotation(
        text=f"<b>{center_text}</b>",
        x=0.5,
        y=0.5,
        font=dict(size=17, color="#F4F5F6"),
        showarrow=False,
    )
    fig.update_layout(
        height=height,
        margin=dict(l=4, r=4, t=4, b=4),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=show_legend,
        legend=dict(
            orientation="v",
            yanchor="middle",
            y=0.5,
            xanchor="left",
            x=1.0,
            font=dict(color="#D4D6DC", size=11),
        ),
        hoverlabel=dict(
            bgcolor="#1D1E22",
            bordercolor="#363940",
            font=dict(color="#F4F5F6", size=12),
        ),
    )
    return fig


# ---------------------------------------------------------------------------
# Sidebar Navigation (Clean Pill Buttons — Zero Default Radio Circles)
# ---------------------------------------------------------------------------
SECTIONS = [
    "Overview",
    "Latency Analysis",
    "Optimisation Lab",
    "Model Routing",
    "Streaming & Methodology",
]

if "active_section" not in st.session_state:
    st.session_state.active_section = "Overview"


def _select_section(name: str) -> None:
    st.session_state.active_section = name


with st.sidebar:
    st.markdown(
        """
        <div style="padding: 0.1rem 0.2rem 1rem 0.2rem; margin-bottom: 0.2rem;">
            <div style="font-size: 1.12rem; font-weight: 600; line-height: 1.2; color: #F4F5F6;">LLM Latency Lab</div>
            <div style="font-size: 0.78rem; color: #A1A6AF; margin-top: 0.25rem; line-height: 1.35;">
                Gokul Dhara Dairy Co-operative
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    for idx, sec in enumerate(SECTIONS):
        is_active = st.session_state.active_section == sec
        st.button(
            sec,
            key=f"nav_btn_{idx}",
            type="primary" if is_active else "secondary",
            width="stretch",
            on_click=_select_section,
            args=(sec,),
        )

    st.markdown(
        """
        <div style="margin-top: 1.8rem; padding: 0.65rem 0.45rem; border-top: 1px solid #222428; display: flex; align-items: center; gap: 0.5rem; color: #989CA4; font-size: 0.78rem;">
            <span style="display:inline-flex; align-items:center; justify-content:center; width:17px; height:17px; border-radius:9999px; border:1px solid #52555C; font-size:0.68rem;">i</span>
            <span>Case Study 91 (CO1)</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

active_section = st.session_state.active_section


# ---------------------------------------------------------------------------
# Section 1: Overview
# ---------------------------------------------------------------------------
def render_overview() -> None:
    render_heading(
        "Overview",
        "Overview",
        "Understanding where response time goes — and how to reduce it.",
    )

    baseline = default_baseline_profile()
    model_l = calculate_latency(baseline, model_name="Model L")
    opt_res = simulate_optimizations(baseline_profile=baseline)
    opt_l = opt_res.scenarios[2].metrics
    routing_res = simulate_routing()
    opt_reduction_pct = opt_res.scenarios[2].latency_reduction_percentage
    overall_reduction_pct = (
        (model_l.total_response_time - routing_res.average_response_time)
        / model_l.total_response_time
    ) * 100.0

    # Row 1: Original vs Optimised KPI cards
    c1, c2 = st.columns(2, gap="medium")
    with c1:
        st.markdown(
            f"""
            <div class="ui-card">
                <div class="ui-card-title">Original Latency</div>
                <div class="ui-card-value">{model_l.total_response_time:.5f} s</div>
                <div class="ui-card-sub">Reported ~7.8 s baseline on Model L (3,450 input / 280 output tokens)</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f"""
            <div class="ui-card">
                <div class="ui-card-title">Optimised Latency</div>
                <div style="display:flex; align-items:center; justify-content:space-between; gap:0.75rem;">
                    <div class="ui-card-value">{opt_l.total_response_time:.5f} s</div>
                    <span class="ui-pill">↓ {opt_reduction_pct:.2f}%</span>
                </div>
                <div class="ui-card-sub">
                    With 70/30 routing: <strong style="color:#F4F5F6;">{routing_res.average_response_time:.5f} s</strong>
                    (↓ {overall_reduction_pct:.2f}%) · ₹{routing_res.average_cost:.5f} avg cost
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height: 0.7rem'></div>", unsafe_allow_html=True)

    # Row 2: Latency Breakdown + Decode Contribution Donut
    left_col, right_col = st.columns([1.65, 1], gap="medium")
    with left_col:
        with st.container(border=True):
            st.markdown(
                '<div style="font-size:0.92rem; font-weight:500; color:#F4F5F6;">Latency Breakdown (Model L)</div>',
                unsafe_allow_html=True,
            )
            fig = go.Figure(
                data=[
                    go.Bar(
                        name="Overhead (0.40 s)",
                        y=["Model L"],
                        x=[model_l.network_overhead],
                        orientation="h",
                        marker_color="#D4D6DC",
                        hovertemplate="<b>Overhead</b><br>%{x:.5f} s<extra></extra>",
                    ),
                    go.Bar(
                        name="Prefill (0.43125 s)",
                        y=["Model L"],
                        x=[model_l.prefill_time],
                        orientation="h",
                        marker_color="#989CA4",
                        hovertemplate="<b>Prefill</b><br>%{x:.5f} s<extra></extra>",
                    ),
                    go.Bar(
                        name="Decode (7.00 s)",
                        y=["Model L"],
                        x=[model_l.decode_time],
                        orientation="h",
                        marker_color="#52555C",
                        hovertemplate="<b>Decode</b><br>%{x:.5f} s<extra></extra>",
                    ),
                ]
            )
            fig.update_layout(barmode="stack", yaxis=dict(showticklabels=False))
            fig.add_annotation(
                x=model_l.total_response_time,
                y="Model L",
                text=f"  {model_l.total_response_time:.2f} s",
                xanchor="left",
                showarrow=False,
                font=dict(color="#F4F5F6", size=12),
            )
            fig.update_xaxes(range=[0, 9.0])
            style_grayscale_fig(fig, height=160)
            st.plotly_chart(fig, width="stretch")

    with right_col:
        with st.container(border=True):
            st.markdown(
                '<div style="font-size:0.92rem; font-weight:500; color:#F4F5F6;">Decode Contribution</div>',
                unsafe_allow_html=True,
            )
            donut = make_donut_chart(
                labels=["Decode", "Prefill + Overhead"],
                values=[model_l.decode_percentage, 100.0 - model_l.decode_percentage],
                colors=["#D4D6DC", "#34373E"],
                center_text=f"{model_l.decode_percentage:.1f}%",
                height=160,
            )
            st.plotly_chart(donut, width="stretch")

    st.markdown("<div style='height: 0.7rem'></div>", unsafe_allow_html=True)

    # Row 3: Key Insight Banner
    st.markdown(
        """
        <div class="ui-banner">
            <div class="ui-banner-icon">
                <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M9 18h6"/><path d="M10 22h4"/><path d="M15.09 14c.18-.98.65-1.74 1.41-2.5A4.65 4.65 0 0 0 18 8 6 6 0 0 0 6 8c0 1 .23 2.23 1.5 3.5A4.61 4.61 0 0 1 8.91 14"/></svg>
            </div>
            <div>
                <div class="ui-banner-title">Key Insight</div>
                <div class="ui-banner-text">
                    Gokul Dhara's engineering team suspected network delays, but fixed overhead is only 0.40 s.
                    Most of the latency (89.39% / 7.00 s) comes from sequential token generation (decode), not initial processing.
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("<div style='height: 0.7rem'></div>", unsafe_allow_html=True)

    # Task 111.1 — Prefill & Decode Explanation + Core Formulas
    with st.expander("Task 111.1 — Prefill vs Decode Mechanics & Core Formulas", expanded=False):
        p_col, d_col = st.columns(2, gap="medium")
        with p_col:
            st.markdown("**Prefill Phase (Parallel Input Processing)**")
            st.write(
                "Reads all prompt tokens simultaneously to populate the KV cache via parallel "
                "matrix multiplications, achieving high throughput (8,000–20,000 tok/s)."
            )
            st.markdown(
                """
                <div class="formula-line">Prefill Time = Input Tokens / Prefill Speed</div>
                <div class="formula-line">TTFT = Fixed Overhead + Prefill Time</div>
                """,
                unsafe_allow_html=True,
            )
        with d_col:
            st.markdown("**Decode Phase (Sequential Output Generation)**")
            st.write(
                "Generates one output token per step because token t+1 depends on token t. "
                "Reloading weights and KV cache per token makes decode memory-bound (40–110 tok/s)."
            )
            st.markdown(
                """
                <div class="formula-line">Decode Time = Output Tokens / Decode Speed</div>
                <div class="formula-line">Total Response Time = Fixed Overhead + Prefill Time + Decode Time</div>
                """,
                unsafe_allow_html=True,
            )


# ---------------------------------------------------------------------------
# Section 2: Latency Analysis (Task 111.2)
# ---------------------------------------------------------------------------
def _reset_latency_sliders() -> None:
    st.session_state.la_sys = BASELINE_REQUEST_PROFILE["system_prompt_tokens"]
    st.session_state.la_hist = BASELINE_REQUEST_PROFILE["conversation_history_tokens"]
    st.session_state.la_ret = BASELINE_REQUEST_PROFILE["retrieved_account_tokens"]
    st.session_state.la_usr = BASELINE_REQUEST_PROFILE["user_message_tokens"]
    st.session_state.la_out = BASELINE_REQUEST_PROFILE["output_tokens"]


def render_latency_analysis() -> None:
    render_heading(
        "Latency Analysis",
        "Latency Analysis",
        "Breakdown of prefill and decode times across Model L and Model S.",
    )

    if "la_sys" not in st.session_state:
        _reset_latency_sliders()

    profile = TokenProfile(
        system_prompt_tokens=st.session_state.la_sys,
        conversation_history_tokens=st.session_state.la_hist,
        retrieved_account_tokens=st.session_state.la_ret,
        user_message_tokens=st.session_state.la_usr,
        output_tokens=st.session_state.la_out,
    )
    cmp = compare_models(profile)
    m_l = cmp["model_l"]
    m_s = cmp["model_s"]

    # Row 1: Model L vs Model S summary cards
    c1, c2 = st.columns(2, gap="medium")
    with c1:
        st.markdown(
            f"""
            <div class="ui-card">
                <div class="ui-card-title">Model L (Large)</div>
                <div class="ui-card-value">{m_l.total_response_time:.5f} s</div>
                <div class="ui-card-sub">TTFT: {m_l.ttft:.5f} s · Prefill: {m_l.prefill_time:.5f} s · Decode: {m_l.decode_time:.5f} s ({m_l.decode_percentage:.2f}%) · ₹{m_l.cost.total_cost:.5f}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f"""
            <div class="ui-card">
                <div class="ui-card-title">Model S (Small)</div>
                <div class="ui-card-value">{m_s.total_response_time:.5f} s</div>
                <div class="ui-card-sub">TTFT: {m_s.ttft:.5f} s · Prefill: {m_s.prefill_time:.5f} s · Decode: {m_s.decode_time:.5f} s ({m_s.decode_percentage:.2f}%) · ₹{m_s.cost.total_cost:.5f}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height: 0.7rem'></div>", unsafe_allow_html=True)

    # Row 2: Spec & Calculated Table Left + Compact Grouped Chart Right
    left_col, right_col = st.columns([1.05, 1.15], gap="medium")
    with left_col:
        st.markdown(
            f"""
            <div class="ui-card">
                <table class="ui-table">
                    <thead>
                        <tr><th>Parameter</th><th class="num">Model L</th><th class="num">Model S</th></tr>
                    </thead>
                    <tbody>
                        <tr><td>Prefill Speed (tok/s)</td><td class="num">{int(MODELS['Model L'].prefill_speed):,}</td><td class="num">{int(MODELS['Model S'].prefill_speed):,}</td></tr>
                        <tr><td>Decode Speed (tok/s)</td><td class="num">{int(MODELS['Model L'].decode_speed):,}</td><td class="num">{int(MODELS['Model S'].decode_speed):,}</td></tr>
                        <tr><td>Fixed Overhead</td><td class="num">{MODELS['Model L'].network_overhead:.1f} s</td><td class="num">{MODELS['Model S'].network_overhead:.1f} s</td></tr>
                        <tr><td>Input / Output Price (₹/M)</td><td class="num">40 / 120</td><td class="num">8 / 30</td></tr>
                        <tr><td>Total Input / Output Tokens</td><td class="num">{m_l.total_input_tokens:,} / {m_l.output_tokens:,}</td><td class="num">{m_s.total_input_tokens:,} / {m_s.output_tokens:,}</td></tr>
                    </tbody>
                </table>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with right_col:
        with st.container(border=True):
            st.markdown(
                '<div style="font-size:0.92rem; font-weight:500; color:#F4F5F6;">Latency Comparison</div>',
                unsafe_allow_html=True,
            )
            categories = ["Prefill", "TTFT", "Decode", "Total"]
            fig = go.Figure(
                data=[
                    go.Bar(
                        name="Model L",
                        x=categories,
                        y=[m_l.prefill_time, m_l.ttft, m_l.decode_time, m_l.total_response_time],
                        marker_color="#D4D6DC",
                        hovertemplate="<b>Model L</b><br>%{x}: %{y:.5f} s<extra></extra>",
                    ),
                    go.Bar(
                        name="Model S",
                        x=categories,
                        y=[m_s.prefill_time, m_s.ttft, m_s.decode_time, m_s.total_response_time],
                        marker_color="#6C7078",
                        hovertemplate="<b>Model S</b><br>%{x}: %{y:.5f} s<extra></extra>",
                    ),
                ]
            )
            fig.update_layout(barmode="group")
            style_grayscale_fig(fig, height=205)
            st.plotly_chart(fig, width="stretch")

    st.markdown("<div style='height: 0.7rem'></div>", unsafe_allow_html=True)

    # Row 3: Interactive Token Sliders
    with st.container(border=True):
        h_col, b_col = st.columns([4, 1])
        with h_col:
            st.markdown(
                '<div style="font-size:0.92rem; font-weight:500; color:#F4F5F6;">Request Token Profile</div>',
                unsafe_allow_html=True,
            )
        with b_col:
            st.button("Reset Baseline", key="la_reset_btn", on_click=_reset_latency_sliders)

        s1, s2, s3 = st.columns(3, gap="medium")
        with s1:
            st.slider("System prompt tokens", 0, 5000, step=50, key="la_sys")
            st.slider("User message tokens", 0, 500, step=10, key="la_usr")
        with s2:
            st.slider("Conversation history tokens", 0, 6000, step=50, key="la_hist")
            st.slider("Output reply tokens", 0, 800, step=10, key="la_out")
        with s3:
            st.slider("Retrieved account tokens", 0, 2000, step=25, key="la_ret")


# ---------------------------------------------------------------------------
# Section 3: Optimisation Lab (Task 111.3)
# ---------------------------------------------------------------------------
def _reset_optimisation_toggles() -> None:
    st.session_state.opt_out = False
    st.session_state.opt_hist = False


def render_optimisation_lab() -> None:
    render_heading(
        "Optimisation Lab",
        "Optimisation Lab",
        "Reduce latency with output token caps and conversation history summarisation.",
    )

    if "opt_out" not in st.session_state:
        st.session_state.opt_out = True
    if "opt_hist" not in st.session_state:
        st.session_state.opt_hist = True

    # Row 1: Two toggle cards side by side
    t1, t2 = st.columns(2, gap="medium")
    with t1:
        with st.container(border=True):
            a_col, b_col = st.columns([0.55, 4])
            with a_col:
                output_opt = st.toggle("Output cap", key="opt_out", label_visibility="collapsed")
            with b_col:
                st.markdown(
                    '<div style="font-size:0.92rem; font-weight:500; color:#F4F5F6;">Reduce Output Tokens</div>'
                    '<div style="font-size:0.8rem; color:#A1A6AF;">280 → 120 tokens</div>',
                    unsafe_allow_html=True,
                )
    with t2:
        with st.container(border=True):
            a_col, b_col = st.columns([0.55, 4])
            with a_col:
                history_opt = st.toggle("History summary", key="opt_hist", label_visibility="collapsed")
            with b_col:
                st.markdown(
                    '<div style="font-size:0.92rem; font-weight:500; color:#F4F5F6;">Summarise History</div>'
                    '<div style="font-size:0.8rem; color:#A1A6AF;">1,800 → 600 tokens</div>',
                    unsafe_allow_html=True,
                )

    sim = simulate_optimizations(
        output_optimization_enabled=output_opt,
        history_summarization_enabled=history_opt,
        model_name="Model L",
    )
    active = sim.active_scenario

    st.markdown("<div style='height: 0.65rem'></div>", unsafe_allow_html=True)

    # Active Selection Bar + Reset Pill
    r_left, r_right = st.columns([4, 1])
    with r_left:
        st.markdown(
            f"""
            <div style="display:flex; flex-wrap:wrap; gap:0.55rem; align-items:center;">
                <span class="ui-pill">Active: {active.label}</span>
                <span class="ui-pill">TTFT: {active.metrics.ttft:.5f} s</span>
                <span class="ui-pill">Total: {active.metrics.total_response_time:.5f} s</span>
                <span class="ui-pill">Saved: {active.latency_reduction_percentage:.2f}%</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with r_right:
        st.button("Reset Baseline", key="opt_reset", on_click=_reset_optimisation_toggles)

    st.markdown("<div style='height: 0.7rem'></div>", unsafe_allow_html=True)

    # Row 2: Scenario Comparison Table
    orig, scen_a, scen_b = sim.scenarios
    st.markdown(
        f"""
        <div class="ui-card">
            <table class="ui-table">
                <thead>
                    <tr>
                        <th>Scenario</th>
                        <th class="num">Input / Output</th>
                        <th class="num">Prefill (s)</th>
                        <th class="num">Decode (s)</th>
                        <th class="num">TTFT (s)</th>
                        <th class="num">Total Time (s)</th>
                        <th class="num">Reduction</th>
                    </tr>
                </thead>
                <tbody>
                    <tr>
                        <td>Baseline</td>
                        <td class="num">{orig.metrics.total_input_tokens:,} / {orig.metrics.output_tokens}</td>
                        <td class="num">{orig.metrics.prefill_time:.5f}</td>
                        <td class="num">{orig.metrics.decode_time:.5f}</td>
                        <td class="num">{orig.metrics.ttft:.5f}</td>
                        <td class="num">{orig.metrics.total_response_time:.5f}</td>
                        <td class="num">—</td>
                    </tr>
                    <tr>
                        <td>A. 120 Output Tokens</td>
                        <td class="num">{scen_a.metrics.total_input_tokens:,} / {scen_a.metrics.output_tokens}</td>
                        <td class="num">{scen_a.metrics.prefill_time:.5f}</td>
                        <td class="num">{scen_a.metrics.decode_time:.5f}</td>
                        <td class="num">{scen_a.metrics.ttft:.5f}</td>
                        <td class="num">{scen_a.metrics.total_response_time:.5f}</td>
                        <td class="num">↓ {scen_a.latency_reduction_percentage:.2f}%</td>
                    </tr>
                    <tr>
                        <td>B. 120 Tokens + Summary</td>
                        <td class="num">{scen_b.metrics.total_input_tokens:,} / {scen_b.metrics.output_tokens}</td>
                        <td class="num">{scen_b.metrics.prefill_time:.5f}</td>
                        <td class="num">{scen_b.metrics.decode_time:.5f}</td>
                        <td class="num">{scen_b.metrics.ttft:.5f}</td>
                        <td class="num">{scen_b.metrics.total_response_time:.5f}</td>
                        <td class="num">↓ {scen_b.latency_reduction_percentage:.2f}%</td>
                    </tr>
                </tbody>
            </table>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("<div style='height: 0.7rem'></div>", unsafe_allow_html=True)

    # Row 3: Summary Insight Banner
    st.markdown(
        f"""
        <div class="ui-banner">
            <div class="ui-banner-icon">✓</div>
            <div class="ui-banner-text" style="margin-top:0;">
                Optimisation reduces Model L response time by <strong style="color:#F4F5F6;">{scen_b.latency_reduction_percentage:.2f}%</strong>
                (from {orig.metrics.total_response_time:.5f} s to {scen_b.metrics.total_response_time:.5f} s).
                Output reduction saves 4.00000 s of sequential decode, while history summarisation saves 0.15000 s of parallel prefill.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Section 4: Model Routing (Task 111.4)
# ---------------------------------------------------------------------------
def _reset_routing_split() -> None:
    st.session_state.route_simple_pct = int(ROUTING_DEFAULTS["simple_intent_percentage"])


def render_model_routing() -> None:
    render_heading(
        "Model Routing",
        "Model Routing",
        "Route requests intelligently across Model S and Model L on the optimised profile (2,250 input / 120 output tokens).",
    )

    if "route_simple_pct" not in st.session_state:
        _reset_routing_split()

    simple_pct = st.session_state.route_simple_pct
    complex_pct = 100 - simple_pct

    # Row 1: Unified, symmetrical 70/30 Routing Control Card
    with st.container(border=True):
        h_left, h_mid, h_right = st.columns([2.2, 2.2, 0.9])
        with h_left:
            st.markdown(
                f'<div style="font-size:0.92rem; font-weight:500; color:#F4F5F6;">Simple Intents → Model S: <strong>{simple_pct}%</strong></div>',
                unsafe_allow_html=True,
            )
        with h_mid:
            st.markdown(
                f'<div style="font-size:0.92rem; font-weight:500; color:#A1A6AF; text-align:right;">Complex Intents → Model L: <strong style="color:#F4F5F6;">{complex_pct}%</strong></div>',
                unsafe_allow_html=True,
            )
        with h_right:
            st.button("Reset 70/30", key="route_reset", on_click=_reset_routing_split)

        simple_pct = st.slider(
            "Simple Intents Percentage",
            min_value=0,
            max_value=100,
            key="route_simple_pct",
            label_visibility="collapsed",
        )
        complex_pct = 100 - simple_pct
        st.markdown(
            f"""
            <div class="split-bar-track" aria-hidden="true">
                <div style="width:{simple_pct}%; background:#D4D6DC;"></div>
                <div style="width:{complex_pct}%; background:#4A4D55;"></div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    routing = simulate_routing(
        simple_intent_percentage=float(simple_pct),
        complex_intent_percentage=float(complex_pct),
        profile=default_optimized_profile(),
    )
    m_s = routing.simple_model_metrics
    m_l = routing.complex_model_metrics

    st.markdown("<div style='height: 0.7rem'></div>", unsafe_allow_html=True)

    # Row 2: Routing Distribution Donut Left + Clean Aligned Routing Results Right
    left_col, right_col = st.columns([0.95, 1.45], gap="medium")
    with left_col:
        with st.container(border=True):
            st.markdown(
                '<div style="font-size:0.92rem; font-weight:500; color:#F4F5F6;">Routing Distribution</div>',
                unsafe_allow_html=True,
            )
            donut = make_donut_chart(
                labels=["Model S (Simple)", "Model L (Complex)"],
                values=[float(simple_pct), float(complex_pct)],
                colors=["#D4D6DC", "#52555C"],
                center_text=f"{simple_pct}/{complex_pct}",
                show_legend=True,
                height=190,
            )
            st.plotly_chart(donut, width="stretch")

    with right_col:
        st.markdown(
            f"""
            <div class="ui-card">
                <div style="font-size:0.92rem; font-weight:500; color:#F4F5F6; margin-bottom:0.75rem;">
                    Routing Results (Optimised Profile)
                </div>
                <table class="ui-table">
                    <thead>
                        <tr>
                            <th>Tier</th>
                            <th class="num">Share</th>
                            <th class="num">Latency</th>
                            <th class="num">Input Cost</th>
                            <th class="num">Output Cost</th>
                            <th class="num">Total Cost</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td>Model S (Simple)</td>
                            <td class="num">{simple_pct}%</td>
                            <td class="num">{m_s.total_response_time:.5f} s</td>
                            <td class="num">₹{m_s.cost.input_cost:.5f}</td>
                            <td class="num">₹{m_s.cost.output_cost:.5f}</td>
                            <td class="num">₹{m_s.cost.total_cost:.5f}</td>
                        </tr>
                        <tr>
                            <td>Model L (Complex)</td>
                            <td class="num">{complex_pct}%</td>
                            <td class="num">{m_l.total_response_time:.5f} s</td>
                            <td class="num">₹{m_l.cost.input_cost:.5f}</td>
                            <td class="num">₹{m_l.cost.output_cost:.5f}</td>
                            <td class="num">₹{m_l.cost.total_cost:.5f}</td>
                        </tr>
                    </tbody>
                </table>
                <div style="display:grid; grid-template-columns:1fr 1fr; gap:1rem; margin-top:0.9rem; padding-top:0.85rem; border-top:1px solid #26282D;">
                    <div>
                        <div style="font-size:0.78rem; color:#A1A6AF;">Weighted Avg Response Time</div>
                        <div style="font-size:1.35rem; font-weight:600; color:#F4F5F6; font-variant-numeric:tabular-nums; margin-top:0.15rem;">
                            {routing.average_response_time:.5f} s
                        </div>
                        <div style="font-size:0.75rem; color:#8E9299; font-variant-numeric:tabular-nums; margin-top:0.22rem;">
                            vs. Model L ({m_l.total_response_time:.5f} s): ↓ {routing.latency_reduction_vs_always_l_pct:.2f}% ({routing.latency_saved_vs_always_l:.5f} s faster)
                        </div>
                    </div>
                    <div>
                        <div style="font-size:0.78rem; color:#A1A6AF;">Weighted Avg Cost / Request</div>
                        <div style="font-size:1.35rem; font-weight:600; color:#F4F5F6; font-variant-numeric:tabular-nums; margin-top:0.15rem;">
                            ₹{routing.average_cost:.5f}
                        </div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height: 0.7rem'></div>", unsafe_allow_html=True)

    # Row 3: Accuracy Banner
    st.markdown(
        """
        <div class="ui-banner">
            <div class="ui-banner-icon">i</div>
            <div class="ui-banner-text" style="margin-top:0;">
                <strong style="color:#F4F5F6;">Model L (94%)</strong> is more accurate for complex queries;
                <strong style="color:#F4F5F6;">Model S (88%)</strong> performs equally well on simple intents (70% of chats).
                No combined accuracy percentage is invented because subgroup accuracy is not reported in the case study.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Section 5: Streaming & Methodology
# ---------------------------------------------------------------------------
def render_streaming_and_methodology() -> None:
    render_heading(
        "Streaming & Methodology",
        "Streaming & Methodology",
        "Understand streaming and review the key formulas.",
    )

    m_l = calculate_latency(default_baseline_profile(), model_name="Model L")

    # Row 1: Streaming Timeline Left + Key Formulas Right
    left_col, right_col = st.columns(2, gap="medium")
    with left_col:
        st.markdown(
            f"""
            <div class="ui-card">
                <div style="font-size:0.92rem; font-weight:500; color:#F4F5F6;">Streaming Timeline (Baseline Model L)</div>
                <div style="margin: 1.25rem 0 0.8rem 0; display:flex; align-items:center;">
                    <span style="width:11px; height:11px; border-radius:9999px; border:2px solid #F4F5F6; background:#16171A; flex-shrink:0;"></span>
                    <span style="height:2px; width:20%; background:#7C818A;"></span>
                    <span style="width:11px; height:11px; border-radius:9999px; background:#F4F5F6; flex-shrink:0;"></span>
                    <span style="height:2px; flex:1; background:#D4D6DC;"></span>
                    <span style="color:#F4F5F6; font-size:0.9rem; line-height:1;">▸</span>
                </div>
                <div style="display:flex; justify-content:space-between; font-size:0.8rem; color:#A1A6AF;">
                    <div>
                        <div style="color:#F4F5F6; font-weight:500;">TTFT</div>
                        <div>({m_l.ttft:.5f} s)</div>
                    </div>
                    <div style="text-align:center;">
                        <div style="color:#F4F5F6; font-weight:500;">Tokens Streamed</div>
                        <div>(Next {m_l.decode_time:.2f} s)</div>
                    </div>
                    <div style="text-align:right;">
                        <div style="color:#F4F5F6; font-weight:500;">Total</div>
                        <div>({m_l.total_response_time:.5f} s)</div>
                    </div>
                </div>
                <div style="margin-top: 0.95rem; font-size: 0.83rem; color: #A1A6AF; line-height: 1.5;">
                    Streaming lowers the user's perceived waiting time to <strong style="color:#F4F5F6;">TTFT ({m_l.ttft:.5f} s)</strong>
                    instead of <strong style="color:#F4F5F6;">{m_l.total_response_time:.5f} s</strong>, while total generation time stays unchanged.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with right_col:
        st.markdown(
            """
            <div class="ui-card">
                <div style="font-size:0.92rem; font-weight:500; color:#F4F5F6; margin-bottom:0.65rem;">Key Formulas</div>
                <div class="formula-line">Prefill Time = Input Tokens / Prefill Speed</div>
                <div class="formula-line">Decode Time = Output Tokens / Decode Speed</div>
                <div class="formula-line">TTFT = Fixed Overhead + Prefill Time</div>
                <div class="formula-line">Total Time = Fixed Overhead + Prefill + Decode</div>
                <div class="formula-line">Input Cost = (Input Tokens / 1,000,000) × Input Price</div>
                <div class="formula-line">Output Cost = (Output Tokens / 1,000,000) × Output Price</div>
                <div class="formula-line">Weighted Time = (0.70 × Model S) + (0.30 × Model L)</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height: 0.7rem'></div>", unsafe_allow_html=True)

    # Row 2: Unsuitable JSON Streaming Case
    st.markdown(
        """
        <div class="ui-banner">
            <div class="ui-banner-icon">!</div>
            <div>
                <div class="ui-banner-title">When Streaming Is Unsuitable — Task 111.4(b)</div>
                <div class="ui-banner-text">
                    Streaming is unsuitable whenever the application needs a complete, valid structured JSON object
                    before processing—such as automated milk subscription pauses, billing updates, or schema-validated tool calls—because
                    partial JSON fragments cannot be parsed or validated safely mid-stream.
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Keyed Router (isolates each section DOM cleanly)
# ---------------------------------------------------------------------------
page_slot = st.empty()
with page_slot.container(key=f"section_{SECTIONS.index(active_section)}"):
    if active_section == "Overview":
        render_overview()
    elif active_section == "Latency Analysis":
        render_latency_analysis()
    elif active_section == "Optimisation Lab":
        render_optimisation_lab()
    elif active_section == "Model Routing":
        render_model_routing()
    else:
        render_streaming_and_methodology()
