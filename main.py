from dotenv import load_dotenv
load_dotenv()

from langgraph.graph import StateGraph, END

from state import AgentState
from nodes.signal_scanner import signal_scanner_node
from nodes.profile_enricher import profile_enricher_node
from nodes.email_writer import email_writer_node
from nodes.outreach_executor import outreach_executor_node
from nodes.followup_manager import followup_manager_node


# ── Conditional edge: stop if no leads found ──────────────────────────────────
def should_continue_after_scan(state: AgentState) -> str:
    leads = state.get("leads", [])
    if not leads:
        print("[Graph] No leads found — ending pipeline.")
        return "end"
    return "enrich"


def should_continue_after_enrich(state: AgentState) -> str:
    leads = state.get("leads", [])
    enriched = [l for l in leads if l.get("intent_score", 0) >= 40]
    if not enriched:
        print("[Graph] No high-intent leads after enrichment — ending pipeline.")
        return "end"
    return "write"


# ── Build the graph ───────────────────────────────────────────────────────────
def build_sales_agent() -> StateGraph:
    graph = StateGraph(AgentState)

    # Add nodes
    graph.add_node("signal_scanner", signal_scanner_node)
    graph.add_node("profile_enricher", profile_enricher_node)
    graph.add_node("email_writer", email_writer_node)
    graph.add_node("outreach_executor", outreach_executor_node)
    graph.add_node("followup_manager", followup_manager_node)

    # Entry point
    graph.set_entry_point("signal_scanner")

    # Conditional edges
    graph.add_conditional_edges(
        "signal_scanner",
        should_continue_after_scan,
        {"enrich": "profile_enricher", "end": END},
    )
    graph.add_conditional_edges(
        "profile_enricher",
        should_continue_after_enrich,
        {"write": "email_writer", "end": END},
    )

    # Linear edges
    graph.add_edge("email_writer", "outreach_executor")
    graph.add_edge("outreach_executor", "followup_manager")
    graph.add_edge("followup_manager", END)

    return graph.compile()


# ── Run the agent ─────────────────────────────────────────────────────────────
def run_agent(
    target_icp: str,
    product_description: str,
    sender_name: str,
    sender_company: str,
) -> AgentState:

    agent = build_sales_agent()

    initial_state: AgentState = {
        "target_icp": target_icp,
        "product_description": product_description,
        "sender_name": sender_name,
        "sender_company": sender_company,
        "raw_signals": [],
        "leads": [],
        "emails_sent": [],
        "current_lead_index": 0,
        "processing_status": "scanning",
        "errors": [],
        "total_leads_found": 0,
        "total_emails_sent": 0,
        "avg_enrichment_time_sec": 0.0,
    }

    print("\n🚀 Sales Agent Starting...\n")
    final_state = agent.invoke(initial_state)
    print("\n✅ Sales Agent Complete.\n")

    return final_state


if __name__ == "__main__":
    result = run_agent(
        target_icp="B2B SaaS startups in India with Series A or Series B funding, hiring sales teams",
        product_description=(
            "AI-powered outbound sales agent that automates lead research, "
            "enrichment, and personalised cold email outreach — replacing manual SDR work. "
            "Processes 200+ leads/day vs 20-30 for a human SDR."
        ),
        sender_name="Aditya",
        sender_company="SalesFlow AI",
    )

    print(f"\n📊 Final Stats:")
    print(f"   Leads found:      {result.get('total_leads_found', 0)}")
    print(f"   Emails sent:      {result.get('total_emails_sent', 0)}")
    print(f"   Avg enrich time:  {result.get('avg_enrichment_time_sec', 0):.1f}s")
    print(f"   Errors:           {len(result.get('errors', []))}")
