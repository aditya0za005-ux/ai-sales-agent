from langchain_tavily import TavilySearch
from langchain_core.tools import tool
from typing import List
import os


# ── Tavily web search (primary signal source) ─────────────────────────────
# Lazy initialisation so missing key at import time doesn't crash the module
def _get_tavily():
    return TavilySearch(
        max_results=5,
        search_depth="advanced",
        include_answer=True,
    )


class _LazyTavily:
    """Proxy that initialises TavilySearch on first use."""
    _client = None

    def invoke(self, payload):
        if self._client is None:
            self._client = _get_tavily()
        return self._client.invoke(payload)


tavily_search = _LazyTavily()


@tool
def search_funding_news(industry: str, days_back: int = 30) -> List[str]:
    """Search for recently funded B2B SaaS startups in a given industry."""
    query = f"{industry} B2B SaaS startup funding Series A Series B {days_back} days site:techcrunch.com OR site:yourstory.com OR site:inc42.com"
    results = tavily_search.invoke({"query": query})
    return [r["content"] for r in results if "content" in r]


@tool
def search_job_postings(company_name: str) -> List[str]:
    """Search for SDR / Sales / BDR job postings — signals they're scaling sales."""
    query = f"{company_name} hiring sales development representative SDR BDR outbound site:linkedin.com OR site:naukri.com"
    results = tavily_search.invoke({"query": query})
    return [r["content"] for r in results if "content" in r]


@tool
def search_company_context(company_name: str, website: str) -> str:
    """Get company overview, product info, recent news for personalisation."""
    query = f"{company_name} {website} product features customers case study 2024 2025"
    results = tavily_search.invoke({"query": query})
    combined = " ".join([r["content"] for r in results if "content" in r])
    return combined[:3000]  # keep it tight for the LLM context


@tool
def find_contact_info(company_name: str, role: str) -> dict:
    """
    Try to surface contact name + LinkedIn for a given role at a company.
    In production replace with Apollo.io or Hunter.io API call.
    """
    query = f"{company_name} {role} LinkedIn profile email"
    results = tavily_search.invoke({"query": query})
    raw = " ".join([r["content"] for r in results if "content" in r])
    return {"raw_contact_info": raw[:1500], "company": company_name, "role": role}
