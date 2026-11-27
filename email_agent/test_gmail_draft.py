
from email_agent.tools.gmail_tools import get_recent_emails
from email_agent.tools.gmail_draft_tools import create_reply_draft

print("Fetching your recent emails...\n")

result = get_recent_emails(5)
emails = result["emails"]

if not emails:
    print("No emails found in your inbox.")
    raise SystemExit

for i, email in enumerate(emails, start=1):
    print(f"{i}. From: {email['sender']}")
    print(f"   Subject: {email['subject']}\n")

choice = int(input("Choose an email number to create a test reply draft: "))

if choice < 1 or choice > len(emails):
    print("Invalid selection.")
    raise SystemExit

selected_email = emails[choice - 1]

print("\nSelected:", selected_email["subject"])

reply = input("\nEnter your test reply: ")

if not reply.strip():
    print("Reply cannot be empty.")
    raise SystemExit

confirmation = input(
    "\nCreate this reply as a Gmail draft? Type YES to continue: "
)

if confirmation == "YES":
    result = create_reply_draft(
        selected_email["id"],
        reply
    )

    print("\nResult:")
    print(result)
else:
    print("Draft creation cancelled.")
