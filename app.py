import os
import sys
from datetime import datetime

import pandas as pd
import streamlit as st
import altair as alt
import plotly.graph_objects as go


BASE_DIR = os.path.dirname(
    os.path.abspath(__file__)
)

SRC_DIR = os.path.join(
    BASE_DIR,
    "src"
)

if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)


from risk_engine import compute_risk_score
from behavior_engine import analyze_behavior
from intervention_engine import decide_intervention
from explanation_engine import generate_explanation


st.set_page_config(
    page_title="PRISM — AI Risk Manager",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================================
# CONSTANTS & LOGIC PRESERVATION
# ==========================================================

DECISION_COLORS = {
    "ALLOW": "#059669",
    "MONITOR": "#2563EB",
    "VERIFY": "#D97706",
    "HOLD": "#EA580C",
    "BLOCK": "#DC2626"
}

DEMO_FEATURES = {
    "normal": {
        "V1": 1.20, "V2": 0.15, "V3": 0.50, "V4": -0.20, "V5": 0.30,
        "V6": 0.10, "V7": 0.20, "V8": -0.10, "V9": 0.30, "V10": 0.20,
        "V11": -0.10, "V12": 0.20, "V13": 0.10, "V14": 0.10, "V15": -0.20,
        "V16": 0.20, "V17": 0.10, "V18": 0.10, "V19": 0.20, "V20": 0.00,
        "V21": 0.10, "V22": 0.10, "V23": 0.00, "V24": 0.10, "V25": 0.10,
        "V26": 0.00, "V27": 0.10, "V28": 0.00
    },
    "unusual": {
        "V1": 0.50, "V2": -0.30, "V3": 0.80, "V4": 0.40, "V5": -0.50,
        "V6": 0.20, "V7": -0.40, "V8": 0.30, "V9": -0.20, "V10": 0.40,
        "V11": -0.30, "V12": 0.50, "V13": 0.20, "V14": -0.40, "V15": 0.30,
        "V16": -0.20, "V17": 0.40, "V18": -0.10, "V19": 0.20, "V20": 0.10,
        "V21": -0.20, "V22": 0.20, "V23": -0.10, "V24": 0.20, "V25": -0.20,
        "V26": 0.10, "V27": -0.10, "V28": 0.10
    },
    "new_device": {
        "V1": 0.20, "V2": -0.50, "V3": 0.30, "V4": 0.60, "V5": -0.40,
        "V6": 0.30, "V7": -0.30, "V8": 0.20, "V9": 0.50, "V10": -0.20,
        "V11": 0.40, "V12": -0.30, "V13": 0.20, "V14": 0.50, "V15": -0.20,
        "V16": 0.30, "V17": -0.30, "V18": 0.20, "V19": 0.40, "V20": -0.10,
        "V21": 0.20, "V22": -0.20, "V23": 0.10, "V24": 0.20, "V25": -0.10,
        "V26": 0.20, "V27": -0.20, "V28": 0.10
    },
    "velocity": {
        "V1": -1.50, "V2": 1.20, "V3": -1.10, "V4": 1.40, "V5": -1.30,
        "V6": 0.80, "V7": -1.00, "V8": 0.70, "V9": -1.20, "V10": 1.10,
        "V11": -0.80, "V12": 1.30, "V13": -0.70, "V14": -1.50, "V15": 0.90,
        "V16": -1.00, "V17": 1.20, "V18": -0.80, "V19": 0.70, "V20": 0.50,
        "V21": -0.60, "V22": 0.80, "V23": -0.40, "V24": 0.60, "V25": -0.50,
        "V26": 0.70, "V27": -0.80, "V28": 0.50
    },
    "critical": {
        "V1": -2.50, "V2": 2.10, "V3": -2.20, "V4": 2.40, "V5": -2.10,
        "V6": 1.80, "V7": -2.00, "V8": 1.50, "V9": -2.20, "V10": 2.00,
        "V11": -1.80, "V12": 2.30, "V13": -1.60, "V14": -2.50, "V15": 1.70,
        "V16": -1.90, "V17": 2.20, "V18": -1.70, "V19": 1.50, "V20": 1.20,
        "V21": -1.40, "V22": 1.60, "V23": -1.10, "V24": 1.30, "V25": -1.20,
        "V26": 1.50, "V27": -1.70, "V28": 1.10
    }
}


def add_demo_features(transaction, profile_name):
    transaction.update(
        DEMO_FEATURES.get(
            profile_name,
            DEMO_FEATURES["normal"]
        )
    )
    return transaction


# ==========================================================
# MODERN FINTECH DASHBOARD STYLING
# ==========================================================

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    :root { --bg: #0F172A; --card: #1E293B; --line: #334155; --muted: #CBD5E1; --text: #F8FAFC; }
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
    .stApp { background: radial-gradient(circle at 85% 0%, rgba(56,189,248,.12), transparent 28rem), var(--bg); color: var(--text); }
    [data-testid="stHeader"] { background: transparent; }
    [data-testid="stSidebar"] { background: linear-gradient(180deg, #101B31 0%, #0B1222 100%); border-right: 1px solid var(--line); }
    [data-testid="stSidebar"] * { color: #F8FAFC !important; }
    [data-testid="stSidebar"] hr { border-color: #475569; }
    [data-testid="stSidebar"] input, [data-testid="stSidebar"] textarea { color: #F8FAFC !important; background: #172033 !important; caret-color: #67E8F9; }
    [data-testid="stSidebar"] input::placeholder { color: #94A3B8 !important; opacity: 1; }
    [data-testid="stSidebar"] [data-testid="stNumberInput"] > div { background: #172033 !important; border: 1px solid #475569 !important; border-radius: 10px !important; box-shadow: inset 0 0 0 1px rgba(103,232,249,.04); }
    [data-testid="stSidebar"] [data-testid="stNumberInput"] > div:focus-within { border-color: #22D3EE !important; box-shadow: 0 0 0 2px rgba(34,211,238,.16) !important; }
    [data-testid="stSidebar"] [data-testid="stNumberInput"] button { background: #24324A !important; color: #BAE6FD !important; border: 0 !important; }
    [data-testid="stSidebar"] [data-testid="stNumberInput"] button:hover { background: #334155 !important; color: #67E8F9 !important; }
    [data-testid="stSidebar"] [data-baseweb="select"], [data-testid="stSidebar"] [data-baseweb="select"] * { color: #F8FAFC !important; background-color: #172033 !important; }
    [data-testid="stSidebar"] [data-baseweb="popover"], [data-testid="stSidebar"] [role="listbox"], [data-testid="stSidebar"] [role="option"] { background-color: #1E293B !important; color: #F8FAFC !important; }
    [data-testid="stSidebar"] button { color: #F8FAFC !important; }
    [data-testid="stSidebar"] [data-testid="stPills"] button, [data-testid="stSidebar"] .stPills button, [data-testid="stSidebar"] [role="radiogroup"] button { background: #1E293B !important; background-color: #1E293B !important; border: 1px solid #64748B !important; color: #F8FAFC !important; box-shadow: none !important; }
    [data-testid="stSidebar"] [data-testid="stPills"] button:hover, [data-testid="stSidebar"] .stPills button:hover, [data-testid="stSidebar"] [role="radiogroup"] button:hover { background: #334155 !important; color: #FFFFFF !important; border-color: #67E8F9 !important; }
    [data-testid="stSidebar"] [data-testid="stPills"] button[aria-pressed="true"], [data-testid="stSidebar"] .stPills button[aria-pressed="true"], [data-testid="stSidebar"] [role="radiogroup"] button[aria-checked="true"], [data-testid="stSidebar"] [role="radiogroup"] button[aria-selected="true"] { background: linear-gradient(90deg, #0E7490, #4F46E5) !important; background-color: #0E7490 !important; border-color: #67E8F9 !important; color: #FFFFFF !important; }
    [data-testid="stSidebar"] [data-testid="stSegmentedControl"] button, [data-testid="stSidebar"] [role="tablist"] button { color: #F8FAFC !important; background: #1E293B !important; background-color: #1E293B !important; border-color: #475569 !important; }
    [data-testid="stSidebar"] [data-testid="stSegmentedControl"] button[aria-pressed="true"], [data-testid="stSidebar"] [role="tablist"] button[aria-selected="true"] { background: #0E7490 !important; background-color: #0E7490 !important; color: #FFFFFF !important; }
    h1, h2, h3, h4, h5, h6, p, label, [data-testid="stMetricLabel"] { color: var(--text) !important; }
    .hero-banner { background: linear-gradient(120deg, #172554 0%, #312E81 52%, #164E63 100%); border: 1px solid rgba(125,211,252,.25); border-radius: 20px; padding: 30px 34px; color: #FFF; margin-bottom: 24px; box-shadow: 0 18px 50px rgba(8,47,73,.32); position: relative; overflow: hidden; }
    .hero-banner:after { content: ''; position: absolute; width: 260px; height: 260px; border-radius: 50%; right: -85px; top: -120px; background: rgba(34,211,238,.15); }
    .hero-title { font-size: clamp(26px, 3vw, 38px); font-weight: 800; letter-spacing: -1px; margin-bottom: 8px; position: relative; z-index: 1; }
    .hero-sub { font-size: 14px; color: #BAE6FD; max-width: 820px; line-height: 1.6; position: relative; z-index: 1; }
    .decision-pill { border-radius: 14px; color: #FFF; font-size: 25px; font-weight: 800; text-align: center; padding: 16px; letter-spacing: 1px; box-shadow: 0 8px 22px rgba(0,0,0,.22); }
    .metric-container { background: linear-gradient(145deg, rgba(30,41,59,.96), rgba(15,23,42,.96)); border: 1px solid var(--line); border-radius: 14px; padding: 16px 18px; min-height: 82px; transition: transform .2s ease, border-color .2s ease; }
    .metric-container:hover { transform: translateY(-3px); border-color: rgba(34,211,238,.65); }
    .metric-label { font-size: 11px; font-weight: 700; color: var(--muted); text-transform: uppercase; letter-spacing: .8px; }
    .metric-val { font-size: 23px; font-weight: 800; color: var(--text); margin-top: 5px; }
    [data-testid="stMetric"] { background: var(--card); border: 1px solid var(--line); border-radius: 14px; padding: 15px; }
    [data-testid="stMetricValue"] { color: var(--text) !important; }
    .stTabs [data-baseweb="tab-list"] { gap: 6px; background: rgba(30,41,59,.8); padding: 6px; border: 1px solid var(--line); border-radius: 13px; }
    .stTabs [data-baseweb="tab"] { height: 40px; border-radius: 9px; font-weight: 700; font-size: 12px; color: var(--muted); }
    .stTabs [aria-selected="true"] { background: linear-gradient(90deg, #0E7490, #4F46E5) !important; color: #FFF !important; box-shadow: 0 4px 15px rgba(14,116,144,.25); }
    .stButton > button[kind="primary"] { background: linear-gradient(100deg, #06B6D4, #6366F1); border: 0; color: white; font-weight: 800; border-radius: 11px; min-height: 46px; box-shadow: 0 8px 20px rgba(6,182,212,.2); }
    .stButton > button { border-radius: 9px; border-color: var(--line); }
    [data-testid="stDataFrame"] { border: 1px solid var(--line); border-radius: 12px; overflow: hidden; }
    .stAlert { border-radius: 12px; }
    </style>
    """,
    unsafe_allow_html=True
)


# ==========================================================
# HERO HEADER
# ==========================================================

st.markdown(
    """
    <div class="hero-banner">
        <div class="hero-title">🛡️ PRISM AI Risk Manager</div>
        <div class="hero-sub">
            Real-time automated transaction scoring, behavioral anomaly evaluation, and cost-optimized risk intervention decisioning engine.
        </div>
    </div>
    """,
    unsafe_allow_html=True
)


# ==========================================================
# INTERACTIVE SIDEBAR CONFIGURATION
# ==========================================================

with st.sidebar:
    st.markdown("### ⚙️ Scenario Configuration")
    
    mode = st.segmented_control(
        "Mode Select",
        options=["Manual Scenario", "Demo Scenarios"],
        default="Manual Scenario",
        selection_mode="single"
    )

    demo_profile = "normal"

    if mode == "Demo Scenarios":
        st.markdown("**Quick Preset Selector**")
        
        scenario_options = {
            "🟢 Normal": ("normal", 1500.0, 400.0, 1450.0, 14, 1, False, False),
            "🟡 Unusual Amount": ("unusual", 1500.0, 400.0, 3800.0, 15, 2, False, False),
            "🟠 New Device/Location": ("new_device", 1500.0, 400.0, 1700.0, 18, 2, True, True),
            "🔴 High Velocity": ("velocity", 1500.0, 400.0, 2200.0, 3, 9, True, False),
            "🚨 Critical Fraud": ("critical", 1500.0, 400.0, 12000.0, 3, 10, True, True)
        }
        
        selected_label = st.pills(
            "Select Scenario",
            options=list(scenario_options.keys()),
            default="🟢 Normal"
        )
        
        demo_profile, avg_amount, std_amount, amount, hour, txns_last_hour, is_new_device, is_new_location = scenario_options[selected_label]
        
        st.markdown(
            f"""
            <div style="background: linear-gradient(145deg, #1E293B, #172033); border: 1px solid #475569; border-radius: 12px; padding: 13px; margin-top: 10px; box-shadow: 0 8px 20px rgba(0,0,0,.18);">
                <div style="font-size: 11px; font-weight: 800; color: #67E8F9; text-transform: uppercase; letter-spacing: .6px;">Loaded Profile Data</div>
                <div style="font-size: 13px; color: #F8FAFC; margin-top: 6px; line-height: 1.7;">
                    • <b>Amount:</b> ₹{amount:,.2f}<br>
                    • <b>Time:</b> {hour:02d}:00 | <b>Frequency:</b> {txns_last_hour} txns/hr<br>
                    • <b>New Device:</b> {'Yes' if is_new_device else 'No'} | <b>New Location:</b> {'Yes' if is_new_location else 'No'}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    else:
        st.markdown("**User Historical Baseline**")
        
        if "avg_val" not in st.session_state:
            st.session_state.avg_val = 1500.0
            st.session_state.std_val = 400.0

        avg_amount = st.number_input("Average Txn Amount (₹)", min_value=1.0, value=st.session_state.avg_val, step=100.0)
        std_amount = st.number_input("Txn Std Deviation (₹)", min_value=1.0, value=st.session_state.std_val, step=50.0)

        st.divider()
        st.markdown("**Incoming Transaction Specs**")
        
        amount = st.slider("Transaction Amount (₹)", min_value=100.0, max_value=20000.0, value=1500.0, step=100.0)
        hour = st.slider("Transaction Hour (00:00 - 23:00)", 0, 23, datetime.now().hour)
        txns_last_hour = st.select_slider("Transactions in Past Hour", options=list(range(1, 15)), value=1)
        
        st.markdown("**Device & Context Risk**")
        c1, c2 = st.columns(2)
        with c1:
            is_new_device = st.toggle("New Device", value=False)
        with c2:
            is_new_location = st.toggle("New Location", value=False)

    st.divider()
    run = st.button("🚀 Analyze Risk", type="primary", use_container_width=True)


# ==========================================================
# EXECUTION & LOGIC PRESERVATION
# ==========================================================

if run:
    transaction = {
        "amount": float(amount),
        "Amount": float(amount),
        "hour": int(hour),
        "Time": float(hour * 3600),
        "txns_last_hour": int(txns_last_hour),
        "is_new_device": bool(is_new_device),
        "is_new_location": bool(is_new_location)
    }

    if mode == "Demo Scenarios":
        transaction = add_demo_features(transaction, demo_profile)
    else:
        transaction = add_demo_features(transaction, "normal")

    user_profile = {
        "avg_amount": float(avg_amount),
        "std_amount": float(std_amount)
    }

    try:
        risk_result = compute_risk_score(transaction, user_profile)
    except Exception as error:
        st.error(f"Engine Evaluation Error: {error}")
        st.stop()

    behavior_result = analyze_behavior(transaction, user_profile)
    intervention_result = decide_intervention(risk_result["total_score"], transaction, behavior_result)
    explanation = generate_explanation(risk_result, behavior_result, intervention_result)

    decision = intervention_result["decision"]
    risk_score = risk_result["total_score"]
    risk_level = risk_result["risk_level"]
    fraud_probability = risk_result["fraud_probability"]
    ml_score = risk_result["ml_risk_score"]
    behavioral_risk = risk_result["behavioral_risk_score"]
    decision_risk = intervention_result["decision_risk"]
    trust_score = intervention_result["trust_score"]

    color = DECISION_COLORS.get(decision, "#64748B")

    # ==========================================================
    # RESULTS DASHBOARD
    # ==========================================================

    st.markdown("### 🎯 Decision Banner")
    
    k1, k2, k3, k4 = st.columns([1.2, 1, 1, 1])
    
    with k1:
        st.markdown(
            f"""
            <div class="decision-pill" style="background: {color};">
                {decision}
            </div>
            """,
            unsafe_allow_html=True
        )
    with k2:
        st.markdown(
            f"""
            <div class="metric-container">
                <div class="metric-label">PRISM Risk Score</div>
                <div class="metric-val">{risk_score:.1f} <span style="font-size:13px; color:#64748B;">/ 100</span></div>
            </div>
            """,
            unsafe_allow_html=True
        )
    with k3:
        st.markdown(
            f"""
            <div class="metric-container">
                <div class="metric-label">Customer Trust</div>
                <div class="metric-val">{trust_score:.1f} <span style="font-size:13px; color:#64748B;">/ 100</span></div>
            </div>
            """,
            unsafe_allow_html=True
        )
    with k4:
        st.markdown(
            f"""
            <div class="metric-container">
                <div class="metric-label">Decision Risk</div>
                <div class="metric-val">{decision_risk:.1f} <span style="font-size:13px; color:#64748B;">/ 100</span></div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.info(f"**Action Plan:** {intervention_result['action']}")

    st.divider()

    # ==========================================================
    # INTERACTIVE TABBED VIEWS
    # ==========================================================

    t_overview, t_breakdown, t_sim, t_specs = st.tabs([
        "📊 Transaction Summary",
        "🧠 Behavioral Signals",
        "🧪 Intervention Optimization",
        "🔍 Audit & Models"
    ])

    # TAB 1: SUMMARY
    with t_overview:
        st.markdown("#### Transaction & Intelligence Snapshot")
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Transaction Amount", f"₹{amount:,.2f}")
        m2.metric("Customer Average", f"₹{avg_amount:,.2f}")
        m3.metric("Frequency Velocity", f"{txns_last_hour} txns/hr")
        m4.metric("Time", f"{hour:02d}:00")

        st.markdown("---")
        st.markdown("#### Primary Score Comparison")

        signals = ["ML Fraud Risk", "Behavioral Anomaly", "Combined Score", "Trust Index"]
        scores = [ml_score, behavioral_risk, risk_score, trust_score]
        
        colors = [
            "#EF4444" if ml_score > 60 else "#3B82F6",
            "#F59E0B" if behavioral_risk > 50 else "#6366F1",
            "#DC2626" if risk_score > 70 else ("#F59E0B" if risk_score > 40 else "#10B981"),
            "#059669" if trust_score > 60 else "#EF4444"
        ]

        fig = go.Figure()

        fig.add_trace(go.Bar(
            y=signals,
            x=scores,
            orientation='h',
            marker=dict(
                color=colors,
                line=dict(color='rgba(255,255,255,.72)', width=1.2),
                cornerradius=8
            ),
            text=[f"{s:.1f}" for s in scores],
            texttemplate="<b>%{text}</b> / 100",
            textposition='auto',
            insidetextanchor='end',
            textfont=dict(color='#FFFFFF', size=13, family="Inter"),
            customdata=[[signal, score] for signal, score in zip(signals, scores)],
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                "Risk index: <b>%{customdata[1]:.1f}</b> / 100<br>"
                "Click, hover, or use the toolbar to inspect<extra></extra>"
            ),
            cliponaxis=False
        ))

        fig.add_vrect(x0=0, x1=35, fillcolor="#10B981", opacity=0.055, line_width=0, layer="below")
        fig.add_vrect(x0=35, x1=70, fillcolor="#F59E0B", opacity=0.055, line_width=0, layer="below")
        fig.add_vrect(x0=70, x1=100, fillcolor="#EF4444", opacity=0.055, line_width=0, layer="below")
        fig.add_vline(x=35, line_dash="dot", line_color="rgba(148,163,184,.45)", line_width=1)
        fig.add_vline(x=70, line_dash="dot", line_color="rgba(148,163,184,.45)", line_width=1)
        for band_x, band_label, band_color in [(17.5, "LOW", "#6EE7B7"), (52.5, "MEDIUM", "#FCD34D"), (85, "HIGH", "#FCA5A5")]:
            fig.add_annotation(x=band_x, y=1.16, xref="x", yref="paper", text=band_label, showarrow=False, font=dict(size=10, color=band_color, family="Inter"), opacity=.9)

        fig.update_layout(
            xaxis=dict(
                range=[0, 100],
                title=dict(text="RISK INDEX  •  0 = LOW  |  100 = HIGH", font=dict(size=11, color="#CBD5E1")),
                gridcolor="rgba(148,163,184,.18)",
                zeroline=False,
                showline=False,
                tickfont=dict(size=11, color="#CBD5E1"),
                fixedrange=False
            ),
            yaxis=dict(
                autorange="reversed",
                tickfont=dict(size=13, color="#F8FAFC", family="Inter"),
                fixedrange=True
            ),
            plot_bgcolor="#14213D",
            paper_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=22, r=30, t=42, b=48),
            height=320,
            bargap=0.32,
            hovermode="closest",
            hoverlabel=dict(
                bgcolor="#0B1222",
                bordercolor="#67E8F9",
                font_size=13,
                font_color="#F8FAFC",
                font_family="Inter"
            ),
            modebar=dict(
                bgcolor="rgba(15,23,42,.75)",
                color="#94A3B8",
                activecolor="#67E8F9"
            ),
            showlegend=False
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={
                "displayModeBar": True,
                "displaylogo": False,
                "responsive": True,
                "scrollZoom": False,
                "modeBarButtonsToRemove": ["lasso2d", "select2d"]
            }
        )

    # TAB 2: BEHAVIORAL BREAKDOWN
    with t_breakdown:
        col_left, col_right = st.columns(2)

        with col_left:
            st.markdown("#### Risk Factor Weightings")
            components = risk_result.get("components", {})
            if components:
                risk_df = pd.DataFrame({
                    "Factor": list(components.keys()),
                    "Contribution": list(components.values())
                })
                
                factor_chart = alt.Chart(risk_df).mark_bar(cornerRadiusEnd=4).encode(
                    x=alt.X("Contribution:Q", title="Weight Contribution"),
                    y=alt.Y("Factor:N", sort="-x", title=None),
                    color=alt.value("#4F46E5"),
                    tooltip=["Factor", "Contribution"]
                ).properties(height=260)
                
                st.altair_chart(factor_chart, use_container_width=True)

        with col_right:
            st.markdown("#### Customer Behavioral Metrics")
            deviation = behavior_result.get("deviation_pct", 0)
            z_score = behavior_result.get("z_score", 0)

            st.metric("Amount Deviation", f"{deviation:.1f}%")
            st.metric("Statistical Z-Score", f"{z_score:.2f}")

            if behavior_result.get("is_anomalous", False):
                st.warning("⚠️ Behavioral anomaly detected against baseline profile.")
            else:
                st.success("✅ Transaction aligns with typical behavior.")

        flags = behavior_result.get("behavior_flags", [])
        if flags:
            st.markdown("#### Active Risk Flags")
            for flag in flags:
                st.warning(f"🚩 {flag}")

    # TAB 3: COST OPTIMIZATION SIMULATION
    with t_sim:
        st.markdown("#### Expected Business Cost Simulation")
        st.caption("PRISM models fraud losses, friction, and operational costs across intervention strategies.")

        simulations = intervention_result.get("simulations", {})
        rows = []
        for action_name, values in simulations.items():
            rows.append({
                "Intervention": action_name,
                "Expected Fraud Loss": values.get("fraud_loss", 0),
                "Customer Friction": values.get("friction_cost", 0),
                "Revenue Loss": values.get("revenue_loss", 0),
                "Operational Cost": values.get("operational_cost", 0),
                "Total Expected Cost": values.get("total_cost", 0)
            })

        sim_df = pd.DataFrame(rows)

        if not sim_df.empty:
            st.dataframe(
                sim_df.style.highlight_min(
                    subset=["Total Expected Cost"],
                    color="#D1FAE5"
                ).format({
                    "Expected Fraud Loss": "₹{:,.2f}",
                    "Customer Friction": "₹{:,.2f}",
                    "Revenue Loss": "₹{:,.2f}",
                    "Operational Cost": "₹{:,.2f}",
                    "Total Expected Cost": "₹{:,.2f}"
                }),
                use_container_width=True,
                hide_index=True
            )

            cost_chart = alt.Chart(sim_df).mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4).encode(
                x=alt.X("Intervention:N", title="Intervention Option"),
                y=alt.Y("Total Expected Cost:Q", title="Cost (₹)"),
                color=alt.condition(
                    alt.datum.Intervention == intervention_result["decision"],
                    alt.value("#059669"),
                    alt.value("#94A3B8")
                ),
                tooltip=["Intervention", "Total Expected Cost"]
            ).properties(height=260)

            st.altair_chart(cost_chart, use_container_width=True)

            best_index = sim_df["Total Expected Cost"].idxmin()
            best_action = sim_df.loc[best_index, "Intervention"]
            best_cost = sim_df.loc[best_index, "Total Expected Cost"]

            st.success(f"🏆 **Lowest Expected Cost Choice: {best_action}** (Total projected cost: **₹{best_cost:,.2f}**)")

    # TAB 4: EXPLANATION & MODEL INFO
    with t_specs:
        st.markdown("#### Explainability Analysis")
        st.markdown(explanation)

        st.divider()
        st.markdown("#### Underlying Machine Learning Specifications")
        
        sc1, sc2 = st.columns(2)
        with sc1:
            st.write("**Model:** Logistic Regression")
            st.write("**Dataset:** Credit Card Fraud Detection")
            st.write("**Training Samples:** 227,845")
            st.write("**Testing Samples:** 56,962")
        with sc2:
            st.write("**Features:** Time + V1–V28 + Amount")
            st.write("**ROC-AUC:** 0.9721")
            st.write("**PR-AUC:** 0.7190")
            st.write("**Fraud Recall:** 91.84%")

else:
    # LANDING STATE
    st.info("💡 Set transaction details in the left sidebar and click **🚀 Analyze Risk** to start.")
    
    st.markdown("### How PRISM Works")
    c_a, c_b, c_c = st.columns(3)
    
    with c_a:
        st.markdown("#### 1. ML Detection")
        st.caption("Calculates fraud likelihood using trained statistical classification models.")
        st.markdown("#### 4. Cost Simulation")
        st.caption("Simulates friction, fraud, and operational costs across all interventions.")

    with c_b:
        st.markdown("#### 2. Behavioral Intelligence")
        st.caption("Compares current transaction attributes against historic profile behavior.")
        st.markdown("#### 5. Optimal Intervention")
        st.caption("Automatically chooses the action minimizing overall business expense.")

    with c_c:
        st.markdown("#### 3. Risk Fusion")
        st.caption("Combines statistical ML prediction with real-time user behavioral metrics.")
        st.markdown("#### 6. Explainability")
        st.caption("Generates clear audit trails explaining why an action was recommended.")