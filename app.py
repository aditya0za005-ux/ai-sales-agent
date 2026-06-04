import streamlit as st
import time
import json
from dotenv import load_dotenv
load_dotenv()

from main import run_agent

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="SalesFlow AI Agent",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

    html, body, [class*="css"] {
        font-family: 'Space Grotesk', sans-serif;
    }
    .stApp { background-color: #0a0a0f; color: #e8e8f0; }

    .metric-card {
        background: linear-gradient(135deg, #13131f 0%, #1a1a2e 100%);
        border: 1px solid #2a2a4a;
        border-radius: 12px;
        padding: 20px;
        text-align: center;
    }
    .metric-num {
        font-size: 2.5rem;
        font-weight: 700;
        color: #7c6af5;
        font-family: 'JetBrains Mono', monospace;
    }
    .metric-label {
        font-size: 0.85rem;
        color: #888;
        margin-top: 4px;
        text-transform: uppercase;
        letter-spacing: 0.08em;
    }

    .lead-card {
        background: #13131f;
        border: 1px solid #2a2a4a;
        border-left: 3px solid #7c6af5;
        border-radius: 8px;
        padding: 16px;
        margin-bottom: 12px;
    }
    .intent-badge {
        display: inline-block;
        padding: 2px 10px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
        font-family: 'JetBrains Mono', monospace;
    }
    .intent-high { background: #1a3a1a; color: #4ade80; border: 1px solid #4ade80; }
    .intent-med  { background: #3a3a1a; color: #fbbf24; border: 1px solid #fbbf24; }
    .intent-low  { background: #3a1a1a; color: #f87171; border: 1px solid #f87171; }

    .email-preview {
        background: #0d0d1a;
        border: 1px solid #2a2a4a;
        border-radius: 8px;
        padding: 16px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.8rem;
        white-space: pre-wrap;
        color: #c0c0d8;
    }

    .status-pill {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
    }
    .status-sent { background: #1a3a1a; color: #4ade80; }
    .status-scheduled { background: #1a2a3a; color: #60a5fa; }
    .status-simulated { background: #2a2a1a; color: #fbbf24; }

    .section-header {
        font-size: 1.1rem;
        font-weight: 600;
        color: #7c6af5;
        border-bottom: 1px solid #2a2a4a;
        padding-bottom: 8px;
        margin: 20px 0 14px 0;
        text-transform: uppercase;
        letter-spacing: 0.06em;
    }

    div[data-testid="stButton"] button {
        background: linear-gradient(135deg, #7c6af5, #5b4fcf);
        color: white;
        border: none;
        border-radius: 8px;
        font-family: 'Space Grotesk', sans-serif;
        font-weight: 600;
        padding: 12px 28px;
        font-size: 1rem;
        width: 100%;
        cursor: pointer;
    }
    div[data-testid="stButton"] button:hover {
        background: linear-gradient(135deg, #9080ff, #7c6af5);
    }

    .stTextArea textarea, .stTextInput input {
        background: #13131f !important;
        border: 1px solid #2a2a4a !important;
        color: #e8e8f0 !important;
        border-radius: 8px !important;
        font-family: 'Space Grotesk', sans-serif !important;
    }
</style>
""", unsafe_allow_html=True)


# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ⚡ SalesFlow AI")
    st.markdown("*Autonomous outbound sales agent*")
    st.divider()

    st.markdown("### Agent Config")
    sender_name = st.text_input("Your Name", value="Aditya")
    sender_company = st.text_input("Your Company", value="SalesFlow AI")

    st.divider()
    st.markdown("### Target ICP")
    target_icp = st.text_area(
        "Describe your ideal customer",
        value="B2B SaaS startups in India with Series A or Series B funding that are actively scaling their sales team",
        height=120,
    )

    st.divider()
    st.markdown("### Your Product")
    product_description = st.text_area(
        "What you're selling",
        value=(
            "AI-powered outbound sales agent that automates lead research, enrichment, "
            "and personalised cold email outreach — replacing manual SDR work. "
            "Processes 200+ leads/day vs 20-30 for a human SDR at 1/10th the cost."
        ),
        height=120,
    )

    st.divider()
    st.caption("DRY_RUN=true in .env → emails simulated, not sent")


# ── Main area ─────────────────────────────────────────────────────────────────
st.markdown("# ⚡ SalesFlow AI Agent")
st.markdown("*Scans market signals → enriches leads → writes personalised emails → executes outreach*")
st.divider()

if "result" not in st.session_state:
    st.session_state.result = None

col1, col2, col3 = st.columns([1, 1, 1])
with col2:
    run_btn = st.button("🚀 Run Sales Agent", use_container_width=True)

if run_btn:
    with st.status("Running autonomous sales pipeline...", expanded=True) as status:
        st.write("📡 Scanning market signals...")
        time.sleep(0.5)

        st.write("🔍 Finding & enriching leads...")
        t_start = time.time()

        try:
            result = run_agent(
                target_icp=target_icp,
                product_description=product_description,
                sender_name=sender_name,
                sender_company=sender_company,
            )
            st.session_state.result = result
            elapsed = time.time() - t_start
            status.update(label=f"✅ Pipeline complete in {elapsed:.1f}s", state="complete")

        except Exception as e:
            status.update(label=f"❌ Error: {str(e)}", state="error")
            st.error(str(e))


# ── Results ───────────────────────────────────────────────────────────────────
if st.session_state.result:
    result = st.session_state.result

    # Stats row
    st.markdown('<div class="section-header">Pipeline Metrics</div>', unsafe_allow_html=True)
    m1, m2, m3, m4 = st.columns(4)

    with m1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-num">{result.get('total_leads_found', 0)}</div>
            <div class="metric-label">Leads Found</div>
        </div>""", unsafe_allow_html=True)

    with m2:
        qualified = len([l for l in result.get("leads", []) if l.get("intent_score", 0) >= 40])
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-num">{qualified}</div>
            <div class="metric-label">Qualified</div>
        </div>""", unsafe_allow_html=True)

    with m3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-num">{result.get('total_emails_sent', 0)}</div>
            <div class="metric-label">Emails Generated</div>
        </div>""", unsafe_allow_html=True)

    with m4:
        avg_t = result.get("avg_enrichment_time_sec", 0)
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-num">{avg_t:.1f}s</div>
            <div class="metric-label">Avg Enrich Time</div>
        </div>""", unsafe_allow_html=True)

    # Leads
    leads = result.get("leads", [])
    if leads:
        st.markdown('<div class="section-header">Enriched Lead Profiles</div>', unsafe_allow_html=True)

        for lead in sorted(leads, key=lambda x: x.get("intent_score", 0), reverse=True):
            score = lead.get("intent_score", 0)
            badge_class = "intent-high" if score >= 70 else ("intent-med" if score >= 40 else "intent-low")

            with st.expander(f"🏢 {lead.get('company_name', 'Unknown')} — {lead.get('funding_stage', '')}  |  Intent: {score}/100"):
                c1, c2 = st.columns(2)
                with c1:
                    st.markdown(f"**Contact Role:** {lead.get('contact_role', 'N/A')}")
                    st.markdown(f"**Industry:** {lead.get('industry', 'N/A')}")
                    st.markdown(f"**Employees:** {lead.get('employee_count', 'N/A')}")
                    st.markdown(f"**Email:** `{lead.get('contact_email', 'N/A')}`")
                with c2:
                    st.markdown("**Recent Signals:**")
                    for sig in lead.get("recent_signals", []):
                        st.markdown(f"• {sig}")
                    st.markdown("**Pain Points:**")
                    for pp in lead.get("pain_points", []):
                        st.markdown(f"• {pp}")

       # Emails
    emails = result.get("emails_sent", [])

    if emails:
        initial_emails = [
            e for e in emails
            if e.get("followup_day", 0) == 0
        ]

        followup_emails = [
            e for e in emails
            if e.get("followup_day", 0) > 0
        ]

        st.markdown(
            '<div class="section-header">Initial Outreach Emails</div>',
            unsafe_allow_html=True
        )

        for email in initial_emails:
            status_class = f"status-{email.get('status', 'scheduled')}"

            with st.expander(
                f"📧 {email.get('lead_email', '')} — \"{email.get('subject', '')}\""
            ):
                st.markdown(
                    f'<span class="status-pill {status_class}">'
                    f'{email.get("status", "").upper()}'
                    f'</span>',
                    unsafe_allow_html=True
                )

                st.markdown(
                    f"**Subject:** {email.get('subject', '')}"
                )

                st.divider()

                st.markdown(
                    f"<div class='email-preview'>{email.get('body', '')}</div>",
                    unsafe_allow_html=True
                )

        if followup_emails:
            st.markdown(
                '<div class="section-header">Follow-up Sequence (Scheduled)</div>',
                unsafe_allow_html=True
            )

            for email in sorted(
                followup_emails,
                key=lambda x: x.get("followup_day", 0)
            ):
                with st.expander(
                    f"🔄 Day {email.get('followup_day')} → "
                    f"{email.get('lead_email', '')} — "
                    f"\"{email.get('subject', '')}\""
                ):
                    st.markdown(
                        f'<span class="status-pill status-scheduled">'
                        f'SCHEDULED DAY {email.get("followup_day")}'
                        f'</span>',
                        unsafe_allow_html=True
                    )

                    st.markdown(
                        f"<div class='email-preview'>{email.get('body', '')}</div>",
                        unsafe_allow_html=True
                    )

    # Errors
    errors = result.get("errors", [])

    if errors:
        with st.expander(f"⚠️ {len(errors)} Errors"):
            for err in errors:
                st.error(err)