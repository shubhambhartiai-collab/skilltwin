import json
import os
import plotly.graph_objects as go
import streamlit as st
from google import genai
from google.genai import types
from pypdf import PdfReader

st.set_page_config(
    page_title="SkillTwin | AI Employee Flight Simulator",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------- Premium Dark Cyber-SaaS CSS ----------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;600&display=swap');

    #MainMenu, footer, header { visibility: hidden; }

    .stApp {
        background: radial-gradient(circle at 15% 10%, #111936 0%, #070B14 45%, #05070D 100%);
        color: #E2E8F0;
        font-family: 'Inter', sans-serif;
    }
    section[data-testid="stSidebar"] {
        background: rgba(11, 16, 32, 0.90);
        border-right: 1px solid rgba(56, 189, 248, 0.18);
    }
    .hero-wrap {
        background: linear-gradient(135deg, rgba(15, 23, 42, 0.92), rgba(30, 41, 59, 0.58));
        border: 1px solid rgba(56, 189, 248, 0.25);
        border-radius: 16px;
        padding: 22px 26px;
        margin-bottom: 18px;
        box-shadow: 0 0 35px rgba(14, 165, 233, 0.08);
    }
    .hero-badge {
        display: inline-block;
        background: rgba(56, 189, 248, 0.12);
        color: #38BDF8;
        border: 1px solid rgba(56, 189, 248, 0.35);
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        padding: 4px 10px;
        border-radius: 999px;
        margin-bottom: 10px;
        text-transform: uppercase;
    }
    .main-title {
        font-size: 2.25rem;
        font-weight: 800;
        background: linear-gradient(90deg, #F8FAFC 0%, #38BDF8 55%, #A78BFA 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
        line-height: 1.2;
    }
    .sub-title {
        font-size: 0.98rem;
        color: #94A3B8;
        margin-top: 8px;
        margin-bottom: 0;
    }
    .scenario-box {
        background: linear-gradient(135deg, rgba(249, 115, 22, 0.12), rgba(239, 68, 68, 0.08));
        border: 1px solid rgba(249, 115, 22, 0.4);
        border-left: 4px solid #F97316;
        padding: 16px 18px;
        border-radius: 12px;
        margin: 12px 0 18px 0;
        color: #FFEDD5;
        font-size: 0.98rem;
        line-height: 1.55;
    }
    .scenario-label {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.75rem;
        font-weight: 600;
        color: #FB923C;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        margin-bottom: 6px;
        display: block;
    }
    div[data-testid="stMetric"] {
        background: rgba(15, 23, 42, 0.78);
        border: 1px solid rgba(148, 163, 184, 0.18);
        border-radius: 14px;
        padding: 14px 18px;
    }
    div[data-testid="stMetricLabel"] { color: #94A3B8 !important; font-weight: 600; font-size: 0.8rem; }
    div[data-testid="stMetricValue"] { color: #38BDF8 !important; font-weight: 800; font-family: 'JetBrains Mono', monospace; }
    button[data-baseweb="tab"] {
        background: transparent !important;
        color: #94A3B8 !important;
        font-weight: 600 !important;
        padding: 10px 18px !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #38BDF8 !important;
        border-bottom: 2px solid #38BDF8 !important;
        background: rgba(56, 189, 248, 0.08) !important;
    }
    .stButton > button[kind="primary"] {
        background: linear-gradient(90deg, #0284C7 0%, #6366F1 100%);
        color: #FFFFFF;
        border: none;
        border-radius: 10px;
        font-weight: 600;
    }
    .stTextArea textarea, .stTextInput input {
        background: rgba(15, 23, 42, 0.85) !important;
        color: #F1F5F9 !important;
        border: 1px solid rgba(148, 163, 184, 0.25) !important;
        border-radius: 10px !important;
    }
    .pricing-box {
        background: rgba(15, 23, 42, 0.7);
        border: 1px solid rgba(167, 139, 250, 0.3);
        border-radius: 12px;
        padding: 12px 14px;
        font-size: 0.82rem;
        color: #CBD5E1;
    }
    .status-pill {
        display: inline-block;
        padding: 6px 14px;
        border-radius: 999px;
        font-weight: 700;
        font-size: 0.85rem;
        background: rgba(56, 189, 248, 0.14);
        border: 1px solid rgba(56, 189, 248, 0.45);
        color: #7DD3FC;
        margin: 8px 0 14px 0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------- Demo Presets ----------------
PRESETS = {
    "Customer Support Crisis (SaaS Refund)": {
        "role": "Tier-1 Customer Support Specialist",
        "sop": """SECTION 1.1: Refund Eligibility
- Full refunds are allowed ONLY within 7 days of initial purchase.
- After 7 days, NO cash refunds are permitted. Offer a 30-day account credit or 1-on-1 onboarding call instead.

SECTION 2.4: Angry Customer Escalation
- Always acknowledge frustration first before quoting policy.
- Never blame the customer or another team.
- If a customer threatens legal action or chargeback, stay calm, do NOT promise a refund, and escalate immediately to Billing Lead (billing-esc@acme.io).

SECTION 3.2: Data & Privacy
- Never ask for a customer's password or full credit card number in chat/email.""",
        "sample_crisis": "I bought your Pro plan 18 days ago and never got time to use it! Refund my $99 immediately or I'm filing a chargeback with my bank right now and blasting you on Twitter!",
    },
    "DevOps Incident (Production Down)": {
        "role": "Junior SRE / DevOps Engineer",
        "sop": """SECTION 1.0: Severity-1 (P1) Response
- If production API returns 5xx errors for >2 minutes, declare a P1 incident in #incident-war-room immediately.
- Notify On-Call Lead within 5 minutes.

SECTION 2.1: Rollback Safety
- NEVER push hotfixes directly to the main branch during an active outage.
- First check the latest deployment hash; roll back to the previous stable release before investigating root cause.

SECTION 3.5: Customer Communication
- Post a transparent status update on StatusPage within 15 minutes. Do NOT share internal stack traces or database credentials publicly.""",
        "sample_crisis": "ALERT: Prod API is returning 502 Bad Gateway for 40% of users since the last deploy 4 minutes ago. Your manager is in a meeting. What are your exact first 3 actions?",
    },
    "B2B Sales Objection (Enterprise Deal)": {
        "role": "Account Executive (B2B SaaS)",
        "sop": """SECTION 1.3: Discounting Rules
- Standard maximum discount without VP approval is 10% on annual plans.
- Never offer >10% discount on monthly plans.

SECTION 2.2: Competitor Comparisons
- Never speak negatively about competitors. Focus on our 99.9% SLA, SOC2 compliance, and dedicated onboarding.

SECTION 4.1: Custom Security Requests
- For custom DPA or on-premise hosting, schedule a Solutions Architect call—do NOT promise custom engineering delivery dates.""",
        "sample_crisis": "Competitor X is giving us a 25% discount on a monthly plan. If you match 25% today AND promise on-premise hosting by next Friday, I'll sign right now.",
    },
}

MODEL_PRIORITY = [
    "gemini-3.5-flash-lite",
    "gemini-3.8-flash",
    "gemini-4-hydrogen",
    "gemini-3.1-flash-lite",
]

# ---------------- Helpers ----------------
def get_gemini_client(custom_key=None):
    api_key = (custom_key or "").strip()
    if not api_key:
        try:
            api_key = st.secrets.get("GEMINI_API_KEY")
        except Exception:
            api_key = None
    api_key = api_key or os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return None
    return genai.Client(api_key=api_key)

def call_gemini_auto(client, contents, config=None):
    last_err = None
    candidates = list(MODEL_PRIORITY)
    try:
        for m in client.models.list():
            name = getattr(m, "name", "").replace("models/", "")
            if (
                "gemini" in name
                and name not in candidates
                and "2.5" not in name
                and not any(x in name for x in ["embedding", "imagen", "veo", "aqa", "tts"])
            ):
                candidates.append(name)
    except Exception:
        pass

    for model_name in candidates:
        try:
            kwargs = {"model": model_name, "contents": contents}
            if config is not None:
                kwargs["config"] = config
            return client.models.generate_content(**kwargs), model_name
        except Exception as e:
            last_err = e
            continue

    raise RuntimeError(f"All Gemini models failed. Last error: {last_err}")

def extract_pdf_text(uploaded_file) -> str:
    reader = PdfReader(uploaded_file)
    return "\n".join(page.extract_text() or "" for page in reader.pages)

def evaluate_response(client, role, sop_text, scenario, user_answer, chaos_level):
    prompt = f"""
You are SkillTwin, an enterprise AI Employee Onboarding Evaluator.
Role: {role}
Chaos / Pressure Level (1=Calm, 5=Extreme Crisis): {chaos_level}/5

COMPANY SOP / POLICY:
{sop_text}

SIMULATED SCENARIO:
{scenario}

EMPLOYEE'S RESPONSE:
{user_answer}

Evaluate strictly against the SOP above. Return ONLY valid JSON with this exact structure:
{{
  "overall_score": <int 0-100>,
  "readiness_status": "<Ready for Solo Shifts | Needs Supervised Practice | High Risk - Retrain>",
  "policy_compliance": <int 0-100>,
  "communication_empathy": <int 0-100>,
  "crisis_handling": <int 0-100>,
  "exact_citations": [
    "<Exact SOP section violated or followed correctly + brief explanation>"
  ],
  "mistake_highlight": "<What went wrong or could be sharper in 1-2 sentences>",
  "ideal_response": "<A crisp, gold-standard response the employee should have given>"
}}
"""
    response, used_model = call_gemini_auto(
        client,
        prompt,
        config=types.GenerateContentConfig(response_mime_type="application/json"),
    )
    data = json.loads(response.text)
    data["_model"] = used_model
    return data

def generate_dynamic_scenario(client, role, sop_text, chaos_level):
    prompt = f"""
You are an enterprise training simulator.
Role: {role}
Chaos Level: {chaos_level}/5 (Higher = angrier stakeholder, tighter deadline, trickier policy edge-case)
Based ONLY on this SOP, write ONE realistic, high-pressure Day-1 message/ticket/incident (max 3 sentences) that tests whether the employee follows the rules.

SOP:
{sop_text}
"""
    res, _used_model = call_gemini_auto(client, prompt)
    return res.text.strip()

# ---------------- Sidebar ----------------
with st.sidebar:
    st.markdown("### ⚡ SkillTwin Control Hub")
    st.caption("Configure your enterprise simulation environment.")
    mode = st.radio("SOP Source", ["Quick Demo Preset (1-Click)", "Upload Custom PDF / Text"])

    if mode == "Quick Demo Preset (1-Click)":
        preset_name = st.selectbox("Select Role Preset", list(PRESETS.keys()))
        role = PRESETS[preset_name]["role"]
        sop_text = PRESETS[preset_name]["sop"]
        default_scenario = PRESETS[preset_name]["sample_crisis"]
    else:
        role = st.text_input("Target Employee Role", value="Operations Associate")
        uploaded_pdf = st.file_uploader("Upload Company SOP (PDF)", type=["pdf"])
        custom_text = st.text_area("Or Paste Policy / SOP Text", height=160)
        sop_text = extract_pdf_text(uploaded_pdf) if uploaded_pdf else custom_text
        default_scenario = "A client demands an urgent exception to your core policy before EOD."

    chaos_level = st.slider("🔥 Chaos Mode (Pressure Level)", 1, 5, 4)
    st.divider()
    user_api_key = st.text_input(
        "?? Custom Gemini API Key (Optional)",
        type="password",
        placeholder="Leave blank to use default demo key",
        help="Judges can leave this empty. Public users can paste their own Gemini API key here.",
    )
    st.divider()
    st.markdown(
        """
        <div class="pricing-box">
            <b>💎 B2B SaaS Pricing</b><br>
            • <b>Starter:</b> $99/mo (up to 15 seats)<br>
            • <b>Enterprise:</b> $499/mo (unlimited SOPs + LMS)
        </div>
        """,
        unsafe_allow_html=True,
    )

# ---------------- Main Hero ----------------
st.markdown(
    """
    <div class="hero-wrap">
        <span class="hero-badge">⚡ Enterprise EdTech • Live Flight Simulator</span>
        <div class="main-title">SkillTwin — AI Employee Flight Simulator</div>
        <div class="sub-title">Transform static company SOPs into high-pressure Day-1 roleplay simulations with exact policy citations, chaos testing, and manager readiness ROI analytics.</div>
    </div>
    """,
    unsafe_allow_html=True,
)

client = get_gemini_client(user_api_key)
if not client:
    st.warning("🔑 **GEMINI_API_KEY** not found. Add it to `.streamlit/secrets.toml` or environment variables.")

tab1, tab2, tab3 = st.tabs(["🎮 Live Simulation Arena", "📊 Manager Readiness & ROI", "📄 Active SOP Policy"])

with tab3:
    st.subheader(f"Loaded Policy — {role}")
    st.code(sop_text or "No SOP loaded yet.", language="markdown")

with tab1:
    if "scenario" not in st.session_state or st.session_state.get("last_role") != role:
        st.session_state["scenario"] = default_scenario
        st.session_state["last_role"] = role

    col_a, col_b = st.columns([4, 1.3])
    with col_a:
        st.markdown(f"**Active Role:** `{role}` &nbsp;|&nbsp; **Chaos Level:** `{chaos_level}/5`")
    with col_b:
        if st.button("🎲 New Chaos Scenario", use_container_width=True):
            if client and sop_text.strip():
                with st.spinner("Generating crisis scenario..."):
                    st.session_state["scenario"] = generate_dynamic_scenario(client, role, sop_text, chaos_level)
            else:
                st.error("API key or SOP missing.")

    st.markdown(
        f'<div class="scenario-box"><span class="scenario-label">🚨 Incoming Day-1 Crisis Scenario</span>{st.session_state["scenario"]}</div>',
        unsafe_allow_html=True,
    )

    user_answer = st.text_area(
        "Your Response as the Employee:",
        height=135,
        placeholder="Type how you would reply or what exact actions you would take under pressure...",
    )

    if st.button("⚡ Evaluate Response & Cite Policy", type="primary"):
        if not user_answer.strip():
            st.warning("Please type a response first.")
        elif not client:
            st.error("GEMINI_API_KEY is missing.")
        else:
            with st.spinner("Auditing response against company SOP..."):
                result = evaluate_response(
                    client, role, sop_text, st.session_state["scenario"], user_answer, chaos_level
                )
                st.session_state["last_result"] = result
                history = st.session_state.get("history", [])
                history.append(result)
                st.session_state["history"] = history

    if "last_result" in st.session_state:
        res = st.session_state["last_result"]
        st.divider()
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Overall Score", f"{res['overall_score']}/100")
        c2.metric("Policy Compliance", f"{res['policy_compliance']}%")
        c3.metric("Communication", f"{res['communication_empathy']}%")
        c4.metric("Crisis Handling", f"{res['crisis_handling']}%")

        st.markdown(
            f'<span class="status-pill">VERDICT: {res["readiness_status"]} • MODEL: {res.get("_model", "auto")}</span>',
            unsafe_allow_html=True,
        )
        st.markdown("#### 📌 Exact Policy Citations")
        for cite in res.get("exact_citations", []):
            st.write(f"- {cite}")

        st.warning(f"**Mistake / Gap Highlight:** {res['mistake_highlight']}")
        st.success(f"**Gold-Standard Ideal Response:**\n\n{res['ideal_response']}")

with tab2:
    st.subheader("Manager Readiness & Training ROI Dashboard")
    if "last_result" in st.session_state:
        res = st.session_state["last_result"]
        categories = ["Policy Compliance", "Communication", "Crisis Handling"]
        values = [res["policy_compliance"], res["communication_empathy"], res["crisis_handling"]]

        fig = go.Figure(
            data=go.Scatterpolar(
                r=values + [values[0]],
                theta=categories + [categories[0]],
                fill="toself",
                fillcolor="rgba(56, 189, 248, 0.22)",
                line=dict(color="#38BDF8", width=2.5),
            )
        )
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#E2E8F0"),
            polar=dict(
                bgcolor="rgba(15, 23, 42, 0.65)",
                radialaxis=dict(visible=True, range=[0, 100], gridcolor="rgba(148,163,184,0.2)"),
                angularaxis=dict(gridcolor="rgba(148,163,184,0.2)"),
            ),
            height=380,
            title="Employee Skill Radar",
        )
        st.plotly_chart(fig, use_container_width=True)

        m1, m2, m3 = st.columns(3)
        runs = len(st.session_state.get("history", []))
        m1.metric("Simulations Completed", runs)
        m2.metric("Est. Senior Mentor Hours Saved", f"{runs * 1.5:.1f} hrs")
        m3.metric("Est. Onboarding Cost Saved", f"${runs * 75}")
    else:
        st.info("Run at least one simulation in the **Live Simulation Arena** tab to populate the Manager Readiness & ROI Dashboard.")
