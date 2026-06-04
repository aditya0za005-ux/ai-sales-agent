import json
from langchain_groq import ChatGroq
from datetime import datetime

from state import AgentState, EmailRecord
from prompts.email_prompts import FOLLOWUP_PROMPT
from tools.email_tools import send_email, simulate_send
import os


FOLLOWUP_SCHEDULE = [3, 7, 14]   # days after initial email


def followup_manager_node(state: AgentState) -> dict:
    """
    Node 5: Generate + schedule follow-up emails for the sequence.
    In production, you'd store emails in a DB and trigger on schedule.
    Here we generate all follow-ups immediately (for demo/portfolio purposes)
    and mark them as 'scheduled' with the target day.
    """
    print("[Follow-up Manager] Building follow-up sequences...")

    llm = ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0.3,
        api_key=os.getenv("GROQ_API_KEY"),
    )

    leads = state.get("leads", [])
    initial_emails = [e for e in state.get("emails_sent", []) if e.get("followup_day") == 0]
    sender_name = state["sender_name"]

    # Build a lookup: email → lead profile
    lead_map = {l.get("contact_email", ""): l for l in leads}

    followup_records = []
    errors = []

    for initial in initial_emails:
        if initial.get("status") not in ("sent", "simulated"):
            continue

        lead = lead_map.get(initial["lead_email"], {})
        company_name = lead.get("company_name", "Unknown")
        contact_role = lead.get("contact_role", "")
        pain_points = lead.get("pain_points", [])

        for day in FOLLOWUP_SCHEDULE:
            print(f"[Follow-up Manager] Day {day} follow-up for {company_name}...")

            try:
                chain = FOLLOWUP_PROMPT | llm
                response = chain.invoke({
                    "sender_name": sender_name,
                    "company_name": company_name,
                    "contact_role": contact_role,
                    "pain_points": json.dumps(pain_points),
                    "original_subject": initial["subject"],
                    "followup_day": day,
                })

                text = response.content
                if "```json" in text:
                    text = text.split("```json")[1].split("```")[0]
                elif "```" in text:
                    text = text.split("```")[1].split("```")[0]

                fu_data = json.loads(text.strip())

                record: EmailRecord = {
                    "lead_email": initial["lead_email"],
                    "subject": fu_data.get("subject", f"Re: {initial['subject']}"),
                    "body": fu_data.get("body", ""),
                    "sent_at": datetime.utcnow().isoformat(),
                    "followup_day": day,
                    "status": "scheduled",   # not sent yet — would trigger on schedule
                }
                followup_records.append(record)

            except Exception as e:
                error_msg = f"Follow-up gen failed for {company_name} day {day}: {str(e)}"
                errors.append(error_msg)
                print(f"[Follow-up Manager] ERROR: {error_msg}")

    print(f"[Follow-up Manager] Generated {len(followup_records)} follow-up emails")

    return {
        "emails_sent": followup_records,
        "processing_status": "done",
        "errors": errors,
    }
