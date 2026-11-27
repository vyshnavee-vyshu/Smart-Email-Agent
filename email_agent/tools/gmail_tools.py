
import base64

from email_agent.services.gmail_auth import get_gmail_service


def extract_email_body(payload):
    """Extract readable text from a Gmail message."""

    body = ""

    mime_type = payload.get("mimeType", "")

    if mime_type == "text/plain":
        data = payload.get("body", {}).get("data")

        if data:
            body = base64.urlsafe_b64decode(
                data + "=" * (-len(data) % 4)
            ).decode("utf-8", errors="replace")

    # Handle multipart emails
    for part in payload.get("parts", []):
        part_body = extract_email_body(part)

        if part_body:
            body += "\n" + part_body

    return body.strip()


def get_recent_emails(max_results: int = 5) -> dict:
    """
    Fetch recent emails from the user's Gmail inbox.

    Args:
        max_results: Number of recent emails to retrieve (1-10).

    Returns:
        Recent emails with sender, subject, date and body.
    """

    max_results = max(1, min(max_results, 10))

    service = get_gmail_service()

    # Retrieve recent message IDs
    results = service.users().messages().list(
        userId="me",
        maxResults=max_results,
        labelIds=["INBOX"]
    ).execute()

    messages = results.get("messages", [])

    emails = []

    for message in messages:

        email_data = service.users().messages().get(
            userId="me",
            id=message["id"],
            format="full"
        ).execute()

        headers = email_data.get("payload", {}).get("headers", [])

        header_map = {
            header["name"].lower(): header["value"]
            for header in headers
        }

        emails.append({
            "id": message["id"],
            "sender": header_map.get("from", "Unknown"),
            "subject": header_map.get("subject", "No subject"),
            "date": header_map.get("date", "Unknown"),
            "body": extract_email_body(
                email_data.get("payload", {})
            )[:5000],
            "snippet": email_data.get("snippet", "")
        })

    return {
        "total_retrieved": len(emails),
        "emails": emails
    }


if __name__ == "__main__":

    print("Fetching recent Gmail messages...\n")

    result = get_recent_emails(5)

    print("Total emails retrieved:", result["total_retrieved"])

    for index, email in enumerate(result["emails"], start=1):

        print(f"\n{'=' * 50}")
        print(f"EMAIL {index}")
        print(f"{'=' * 50}")

        print("From:", email["sender"])
        print("Subject:", email["subject"])
        print("Date:", email["date"])
        print("Body:", email["body"][:500])
