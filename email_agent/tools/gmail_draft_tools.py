
from email.mime.text import MIMEText
from email.utils import parseaddr
import base64

from email_agent.services.gmail_auth import get_gmail_service


def create_reply_draft(message_id: str, reply_body: str) -> dict:
    """
    Create a reply draft in Gmail for an existing email.
    Does not send the email.
    """

    service = get_gmail_service()

    # Retrieve the original email's headers
    original = service.users().messages().get(
        userId="me",
        id=message_id,
        format="metadata",
        metadataHeaders=[
            "From",
            "Reply-To",
            "Subject",
            "Message-ID",
            "References"
        ]
    ).execute()

    headers = {
        header["name"].lower(): header["value"]
        for header in original.get("payload", {}).get("headers", [])
    }

    # Determine the reply recipient
    recipient = headers.get("reply-to") or headers.get("from")

    if not recipient:
        return {"success": False, "error": "Original sender not found."}

    # Prepare the reply subject
    subject = headers.get("subject", "No subject")

    if not subject.lower().startswith("re:"):
        subject = "Re: " + subject

    # Create the email message
    message = MIMEText(reply_body, "plain", "utf-8")
    message["To"] = recipient
    message["Subject"] = subject

    # Preserve email conversation threading
    original_message_id = headers.get("message-id")

    if original_message_id:
        message["In-Reply-To"] = original_message_id

        references = headers.get("references", "").strip()
        message["References"] = (
            references + " " + original_message_id
        ).strip()

    # Encode the email
    encoded_message = base64.urlsafe_b64encode(
        message.as_bytes()
    ).decode("utf-8")

    # Create a Gmail draft (NOT send)
    draft = service.users().drafts().create(
        userId="me",
        body={
            "message": {
                "raw": encoded_message,
                "threadId": original.get("threadId")
            }
        }
    ).execute()

    return {
        "success": True,
        "message": "Reply draft created successfully in Gmail.",
        "draft_id": draft["id"],
        "recipient": recipient,
        "subject": subject
    }
