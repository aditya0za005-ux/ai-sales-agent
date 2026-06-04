import json
import os

from datetime import datetime
from langchain_groq import ChatGroq

from state import AgentState, EmailRecord
from prompts.email_prompts import COLD_EMAIL_PROMPT


def email_writer_node(state: AgentState) -> dict:
    """
    Node 3: Generate personalized cold emails.

    Filters:
    - intent_score >= 40

    Output:
    - email_records
    - errors
    """

    print("[Email Writer] Generating personalised emails...")

    llm = ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0.4,
        api_key=os.getenv("GROQ_API_KEY"),
    )

    leads = state.get("leads", [])

    sender_name = state["sender_name"]
    sender_company = state["sender_company"]
    product_description = state["product_description"]

    qualified_leads = [
        lead
        for lead in leads
        if lead.get("intent_score", 0) >= 40
    ]

    print(
        f"[Email Writer] "
        f"{len(qualified_leads)}/{len(leads)} "
        f"leads pass intent threshold (>=40)"
    )

    email_records = []
    errors = []

    for lead in qualified_leads:

        company_name = lead.get("company_name", "")

        contact_role = lead.get(
            "contact_role",
            "Head of Sales"
        )

        recent_signals = lead.get(
            "recent_signals",
            []
        )

        pain_points = lead.get(
            "pain_points",
            []
        )

        contact_email = lead.get(
            "contact_email",
            ""
        )

        print(
            f"[Email Writer] Writing email for "
            f"{company_name}..."
        )

        try:

            chain = COLD_EMAIL_PROMPT | llm

            response = chain.invoke({
                "sender_name": sender_name,
                "sender_company": sender_company,
                "product_description": product_description,
                "company_name": company_name,
                "contact_role": contact_role,
                "recent_signals": json.dumps(recent_signals),
                "pain_points": json.dumps(pain_points),
            })

            text = response.content.strip()

            # --------------------------------------
            # Remove markdown fences
            # --------------------------------------

            if "```json" in text:
                text = text.split("```json")[1].split("```")[0]

            elif "```" in text:
                text = text.split("```")[1].split("```")[0]

            text = text.strip()

            # --------------------------------------
            # Try JSON parse first
            # --------------------------------------

            subject = f"Quick idea for {company_name}"
            body = text

            try:

                start = text.find("{")
                end = text.rfind("}")

                if start != -1 and end != -1:
                    json_text = text[start:end + 1]

                    email_data = json.loads(json_text)

                    subject = email_data.get(
                        "subject",
                        subject
                    )

                    body = email_data.get(
                        "body",
                        body
                    )

            except Exception as json_error:

                print(
                    f"[Email Writer] JSON parse failed "
                    f"for {company_name}: {json_error}"
                )

                # Fallback:
                # Use raw LLM response as email body
                body = text

            record: EmailRecord = {
                "lead_email": contact_email,
                "subject": subject,
                "body": body,
                "sent_at": datetime.utcnow().isoformat(),
                "followup_day": 0,
                "status": "ready",
            }
            print("\nEMAIL RECORD DEBUG:")
            print(record)
            print() 
            email_records.append(record)

            print(
                f"[Email Writer] Email ready: "
                f"'{record['subject']}'"
            )

        except Exception as e:

            error_msg = (
                f"Email write failed for "
                f"{company_name}: {str(e)}"
            )

            print(
                f"[Email Writer] ERROR: "
                f"{error_msg}"
            )

            errors.append(error_msg)

    print(
        f"[Email Writer] "
        f"{len(email_records)} emails ready to send"
    )

    return {
        "emails_sent": email_records,
        "processing_status": "sending",
        "errors": errors,
    }