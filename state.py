from typing import TypedDict, List, Optional, Annotated
from operator import add


class LeadProfile(TypedDict):
    company_name: str
    company_website: str
    industry: str
    funding_stage: str
    employee_count: str
    contact_name: str
    contact_role: str
    contact_email: str
    contact_linkedin: str
    pain_points: List[str]
    recent_signals: List[str]       # funding news, job posts, product launches
    intent_score: int               # 0-100, how likely they need outbound help


class EmailRecord(TypedDict):
    lead_email: str
    subject: str
    body: str
    sent_at: str
    followup_day: int               # 0=initial, 3=day3, 7=day7, 14=day14
    status: str                     # sent | opened | replied | bounced


class AgentState(TypedDict):
    # Input
    target_icp: str                 # Ideal Customer Profile description
    product_description: str        # What our product/service does
    sender_name: str
    sender_company: str

    # Pipeline
    raw_signals: Annotated[List[str], add]          # market signals found
    leads: Annotated[List[LeadProfile], add]        # enriched lead profiles
    emails_sent: Annotated[List[EmailRecord], add]  # all emails dispatched

    # Control flow
    current_lead_index: int
    processing_status: str          # scanning | enriching | writing | sending | done
    errors: Annotated[List[str], add]

    # Stats (for resume-worthy metrics)
    total_leads_found: int
    total_emails_sent: int
    avg_enrichment_time_sec: float
