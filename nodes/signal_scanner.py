import json
import os

from langchain_groq import ChatGroq

from state import AgentState
from tools.search_tools import search_funding_news, tavily_search
from prompts.email_prompts import SIGNAL_SCANNER_PROMPT


def signal_scanner_node(state: AgentState) -> dict:
    """
    Node 1: Scan the market for companies matching the ICP.
    Uses Tavily to find funding news, hiring signals, and product launches.
    Returns raw signals + initial company list.
    """

    print("[Signal Scanner] Starting market scan...")

    llm = ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0.1,
        api_key=os.getenv("GROQ_API_KEY"),
    )

    icp = state["target_icp"]

    # --------------------------------------------------
    # Gather Market Signals
    # --------------------------------------------------

    raw_chunks = []

    try:
        funding_query = f"B2B SaaS startup Series A Series B funding 2025 {icp}"

        funding_results = tavily_search.invoke({
            "query": funding_query
        })

        raw_chunks.extend([
            r.get("content", "")
            for r in funding_results
            if isinstance(r, dict)
        ])

    except Exception as e:
        print(f"[Signal Scanner] Funding search failed: {e}")

    try:
        hiring_query = (
            f"{icp} SaaS company hiring "
            f"sales development representative 2025"
        )

        hiring_results = tavily_search.invoke({
            "query": hiring_query
        })

        raw_chunks.extend([
            r.get("content", "")
            for r in hiring_results
            if isinstance(r, dict)
        ])

    except Exception as e:
        print(f"[Signal Scanner] Hiring search failed: {e}")

    try:
        launch_query = (
            f"{icp} B2B SaaS "
            f"product launch new feature 2025"
        )

        launch_results = tavily_search.invoke({
            "query": launch_query
        })

        raw_chunks.extend([
            r.get("content", "")
            for r in launch_results
            if isinstance(r, dict)
        ])

    except Exception as e:
        print(f"[Signal Scanner] Product launch search failed: {e}")

    combined_signals = "\n\n".join(raw_chunks)[:6000]

    print(
        f"[Signal Scanner] Combined signal length: "
        f"{len(combined_signals)}"
    )

    # --------------------------------------------------
    # LLM Extraction
    # --------------------------------------------------

    chain = SIGNAL_SCANNER_PROMPT | llm

    response = chain.invoke({
        "icp": icp,
        "raw_signals": combined_signals,
    })

    # --------------------------------------------------
    # Robust JSON Parsing
    # --------------------------------------------------

    companies = []

    try:

        text = response.content.strip()

        # Remove markdown fences

        if "```json" in text:
            text = text.split("```json")[1].split("```")[0]

        elif "```" in text:
            text = text.split("```")[1].split("```")[0]

        text = text.strip()

        # Extract JSON array first

        start = text.find("[")
        end = text.rfind("]")

        if start != -1 and end != -1:

            text = text[start:end + 1]

        else:

            start = text.find("{")
            end = text.rfind("}")

            if start != -1 and end != -1:
                text = text[start:end + 1]

        parsed = json.loads(text)

        if isinstance(parsed, dict):
            companies = parsed.get("companies", [])

        elif isinstance(parsed, list):
            companies = parsed

        else:
            companies = []

    except Exception as e:

        print(f"[Signal Scanner] JSON parse error: {e}")

        print("\n===== RAW LLM RESPONSE =====")
        print(response.content[:2000])
        print("============================\n")

        companies = []

    # --------------------------------------------------
    # Cleanup
    # --------------------------------------------------

    cleaned_companies = []

    for company in companies:

        if not isinstance(company, dict):
            continue

        cleaned_companies.append({
            "company_name": company.get(
                "company_name",
                company.get("name", "")
            ),

            "company_website": company.get(
                "company_website",
                company.get("website", "")
            ),

            "signal": company.get(
                "signal",
                ""
            ),

            "funding_stage": company.get(
                "funding_stage",
                "Unknown"
            ),

            "employee_count_range": company.get(
                "employee_count_range",
                "Unknown"
            ),
        })

    print(
        f"[Signal Scanner] Found "
        f"{len(cleaned_companies)} companies "
        f"from market signals"
    )

    print("\n===== COMPANIES FOUND =====")

    for company in cleaned_companies:
        print(company)

    print("===========================\n")

    return {
        "raw_signals": [combined_signals],
        "leads": cleaned_companies,
        "total_leads_found": len(cleaned_companies),
        "processing_status": "enriching",
        "errors": [],
    }