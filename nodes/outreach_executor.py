from state import AgentState, EmailRecord
from tools.email_tools import send_email, simulate_send
from datetime import datetime
import os


def outreach_executor_node(state: AgentState) -> dict:
    """
    Node 4: Send (or simulate) the generated emails.
    Set DRY_RUN=true in .env to simulate without actually sending.
    Updates email records with sent status.
    """
    dry_run = os.getenv("DRY_RUN", "true").lower() == "true"
    print(f"[Outreach Executor] Mode: {'DRY RUN (simulated)' if dry_run else 'LIVE SEND'}")

    emails = state.get("emails_sent", [])
    sender_name = state["sender_name"]

    sent_count = 0
    updated_records = []
    errors = []

    for record in emails:
        if record.get("status") != "ready":
            updated_records.append(record)
            continue

        to_email = record["lead_email"]
        subject = record["subject"]
        body = record["body"]

        print(f"[Outreach Executor] Sending to {to_email}: '{subject}'")

        if dry_run:
            result = simulate_send(to_email, subject, body)
        else:
            result = send_email.invoke({
                "to_email": to_email,
                "subject": subject,
                "body": body,
                "sender_name": sender_name,
            })

        updated_record = dict(record)
        updated_record["status"] = result.get("status", "error")
        updated_record["sent_at"] = result.get("sent_at", datetime.utcnow().isoformat())

        if result.get("status") in ("sent", "simulated"):
            sent_count += 1

        if result.get("status") == "error":
            errors.append(f"Send failed to {to_email}: {result.get('message', 'unknown')}")

        updated_records.append(updated_record)

    print(f"[Outreach Executor] Sent {sent_count}/{len(emails)} emails")

    return {
        "emails_sent": updated_records,
        "total_emails_sent": sent_count,
        "processing_status": "followup",
        "errors": errors,
    }
