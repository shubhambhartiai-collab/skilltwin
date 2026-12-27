# ⚡ SkillTwin — AI Employee Flight Simulator

**Transform static company SOPs into high-pressure Day-1 roleplay simulations with exact policy citations, chaos testing, and manager readiness ROI analytics.**

---

## 🚨 The Problem
Traditional employee onboarding relies on passive PDF handbooks and static slide decks. New hires read policies once, then freeze or violate compliance rules during real Day-1 crises.

## 💡 The Solution
**SkillTwin** turns any company SOP (built-in presets or uploaded PDF/text) into an interactive flight simulator:
- **Day-1 Crisis Scenarios:** Customer Support, DevOps/SRE, and B2B Sales.
- **Chaos Mode (1–5):** Adjustable pressure levels testing empathy and compliance under stress.
- **Exact Policy Citations:** Cites exact SOP sections (e.g., SECTION 1.1, SECTION 2.4) for passes and violations.
- **Gold-Standard Ideal Response:** Shows the ideal compliant answer and highlights gaps.
- **Judge-Ready & BYO Key Support:** Uses server-side Streamlit Secrets by default for instant judge testing, plus an optional password-masked sidebar input for public users.

## 🧪 Live Verified Scenarios
| Scenario | Role | Verified Score | Verdict | Cited Policy Sections |
| :--- | :--- | :---: | :--- | :--- |
| **Customer Support Crisis** | Tier-1 Support Specialist | **95/100** | Ready for Solo Shifts | SECTION 1.1, SECTION 2.4 |
| **DevOps Incident** | Junior SRE / DevOps Engineer | **90/100** | Ready for Solo Shifts | SECTION 1.0, SECTION 2.1 |
| **B2B Sales Objection** | Account Executive (B2B SaaS) | **90/100** | Ready for Solo Shifts | SECTION 1.3, SECTION 2.2, SECTION 4.1 |

## 🛠️ Tech Stack
- **Frontend & Deployment:** Streamlit, Streamlit Community Cloud
- **AI Engine:** Google GenAI SDK (google-genai) with gemini-3.5-flash-lite
- **Data Visualization:** Plotly
- **Document Parsing:** pypdf

## 🚀 Run Locally
1. Clone: git clone https://github.com/shubhambhartiai-collab/skilltwin.git
2. Install: pip install -r requirements.txt
3. Add GEMINI_API_KEY in .streamlit/secrets.toml (or paste in the sidebar).
4. Run: streamlit run app.py
