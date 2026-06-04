import json
import time
import os

from langchain_groq import ChatGroq

from state import AgentState
from tools.search_tools import search_company_context, find_contact_info
from prompts.email_prompts import ENRICHMENT_PROMPT


def profile_enricher_node(state: AgentState) -> dict:
    """
    Node 2: Enrich leads with company + contact intelligence.

    Metrics:
    - Avg enrichment time
    - Intent score
    - Contact discovery
    - Company context
    """

    print("[Profile Enricher] Starting enrichment pipeline...")

    llm = ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0.1,
        api_key=os.getenv("GROQ_API_KEY"),
    )

    raw_leads = state.get("leads", [])

    enriched_leads = []
    enrichment_times = []
    errors = []

    for i, lead in enumerate(raw_leads):

        company_name = lead.get(
            "company_name",
            lead.get("name", f"Company_{i}")
        )

        website = lead.get(
            "company_website",
            lead.get("website", "")
        )

        print(
            f"[Profile Enricher] Enriching "
            f"{i + 1}/{len(raw_leads)}: {company_name}"
        )

        start_time = time.time()

        try:

            # --------------------------------------------------
            # Company Research
            # --------------------------------------------------

            raw_context = search_company_context.invoke({
                "company_name": company_name,
                "website": website,
            })

            # --------------------------------------------------
            # Contact Discovery
            # --------------------------------------------------

            contact_data = find_contact_info.invoke({
                "company_name": company_name,
                "role": "Head of Sales OR VP Sales OR Founder OR CEO"
            })

            # --------------------------------------------------
            # LLM Enrichment
            # --------------------------------------------------

            chain = ENRICHMENT_PROMPT | llm

            response = chain.invoke({
                "company_name": company_name,
                "raw_context": str(raw_context)[:3000],
                "contact_info": contact_data.get(
                    "raw_contact_info",
                    ""
                )
            })

            raw_text = response.content.strip()

            # Debugging
            print(
                f"\n[Profile Enricher] Raw response for "
                f"{company_name}:\n{raw_text[:500]}\n"
            )

            try:

                # Remove markdown fences

                if "```json" in raw_text:
                    raw_text = (
                        raw_text
                        .split("```json")[1]
                        .split("```")[0]
                    )

                elif "```" in raw_text:
                    raw_text = (
                        raw_text
                        .split("```")[1]
                        .split("```")[0]
                    )

                raw_text = raw_text.strip()

                # Extract JSON object only

                start = raw_text.find("{")
                end = raw_text.rfind("}")

                if start != -1 and end != -1:
                    raw_text = raw_text[start:end + 1]

                enriched = json.loads(raw_text)

            except Exception as json_error:

                print(
                    f"[Profile Enricher] JSON Parse Error "
                    f"for {company_name}: {json_error}"
                )

                enriched = {
                    "company_name": company_name,
                    "company_website": website,
                    "industry": "Unknown",
                    "employee_count": 0,
                    "contact_name": "",
                    "contact_role": "",
                    "contact_email": "",
                    "contact_linkedin": "",
                    "pain_points": [],
                    "recent_signals": [],
                    "intent_score": 20,
                }

            # --------------------------------------------------
            # Safety Defaults
            # --------------------------------------------------

            enriched.setdefault(
                "company_name",
                company_name
            )

            enriched.setdefault(
                "company_website",
                website
            )

            enriched.setdefault(
                "industry",
                "Unknown"
            )

            enriched.setdefault(
                "employee_count",
                0
            )

            enriched.setdefault(
                "contact_name",
                ""
            )

            enriched.setdefault(
                "contact_role",
                ""
            )

            enriched.setdefault(
                "contact_email",
                ""
            )

            enriched.setdefault(
                "contact_linkedin",
                ""
            )

            enriched.setdefault(
                "pain_points",
                []
            )

            enriched.setdefault(
                "recent_signals",
                []
            )

            enriched.setdefault(
                "intent_score",
                20
            )

            enriched_leads.append(enriched)

        except Exception as e:

            error_msg = (
                f"Enrichment failed for "
                f"{company_name}: {str(e)}"
            )

            print(
                f"[Profile Enricher] ERROR: "
                f"{error_msg}"
            )

            errors.append(error_msg)

        elapsed = time.time() - start_time

        enrichment_times.append(elapsed)

        print(
            f"[Profile Enricher] "
            f"{company_name} done in "
            f"{elapsed:.1f}s"
        )

    avg_time = (
        sum(enrichment_times) /
        len(enrichment_times)
        if enrichment_times
        else 0
    )

    print(
        f"[Profile Enricher] Enriched "
        f"{len(enriched_leads)} leads. "
        f"Avg time: {avg_time:.1f}s"
    )

    return {
        "leads": enriched_leads,
        "avg_enrichment_time_sec": avg_time,
        "processing_status": "writing",
        "errors": errors,
    }