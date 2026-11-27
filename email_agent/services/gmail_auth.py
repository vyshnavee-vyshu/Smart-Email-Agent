
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# Read-only Gmail permission
SCOPES = ["https://www.googleapis.com/auth/gmail.readonly",
           "https://www.googleapis.com/auth/gmail.compose"
]

# Project root directory
BASE_DIR = Path(__file__).resolve().parents[2]

CREDENTIALS_FILE = BASE_DIR / "credentials.json"
TOKEN_FILE = BASE_DIR / "token.json"


def get_gmail_service():
    """Authenticate the user and return a Gmail API service."""

    creds = None

    # Load existing authentication token
    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(
            str(TOKEN_FILE), SCOPES
        )

    # Refresh or request authentication
    if not creds or not creds.valid:

        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())

        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                str(CREDENTIALS_FILE), SCOPES
            )

            creds = flow.run_local_server(port=0)

        # Save authentication token locally
        TOKEN_FILE.write_text(creds.to_json())

    # Connect to Gmail API
    service = build(
        "gmail",
        "v1",
        credentials=creds
    )

    return service


if __name__ == "__main__":

    print("Connecting to Gmail...")

    service = get_gmail_service()

    profile = service.users().getProfile(
        userId="me"
    ).execute()

    print("\nGMAIL CONNECTION SUCCESSFUL!")
    print("Connected account:", profile["emailAddress"])
    print("Total messages:", profile["messagesTotal"])
