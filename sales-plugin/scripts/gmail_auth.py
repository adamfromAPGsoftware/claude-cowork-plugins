#!/usr/bin/env python3
"""
Shared Google auth module for APG sales scripts.

Provides Gmail and Google Calendar service builders using the OAuth
refresh-token stored in .env. All scripts that need Google API access
import from here so the auth logic lives in one place.

If the stored refresh token was obtained without the calendar.readonly scope,
the first call to get_calendar_service() will detect the missing scope and
prompt a one-time re-consent flow, saving an updated token back to .env.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _paths import get_env_path as _get_env_path

ENV_PATH = _get_env_path()

# Combined scopes — if the stored token was obtained with fewer scopes,
# get_calendar_service(), get_docs_service(), or get_drive_service() will trigger re-consent.
SCOPES = [
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/calendar.readonly",
    "https://www.googleapis.com/auth/documents",
    "https://www.googleapis.com/auth/drive",
]


def write_env_key(key: str, value: str) -> None:
    """Update or append a key=value line in .env."""
    env_text = ENV_PATH.read_text() if ENV_PATH.exists() else ""
    lines = env_text.splitlines()
    updated = False
    new_lines = []
    for line in lines:
        if line.strip().startswith(f"{key}=") or line.strip().startswith(f"{key} ="):
            new_lines.append(f"{key}={value}")
            updated = True
        else:
            new_lines.append(line)
    if not updated:
        new_lines.append(f"{key}={value}")
    ENV_PATH.write_text("\n".join(new_lines) + "\n")


def run_oauth_flow(env: dict[str, str]) -> str:
    """
    Open the Gmail+Calendar OAuth consent flow in a browser, save the
    refresh token to .env, and return it.
    """
    try:
        from google_auth_oauthlib.flow import InstalledAppFlow
    except ImportError:
        sys.stderr.write("Run: pip install google-auth-oauthlib\n")
        sys.exit(1)

    client_id = env.get("GMAIL_CLIENT_ID", "")
    client_secret = env.get("GMAIL_CLIENT_SECRET", "")
    if not client_id or not client_secret:
        sys.stderr.write(
            "GMAIL_CLIENT_ID and GMAIL_CLIENT_SECRET must be set in .env\n"
            "See apg-sales-plugin/scripts/sheets-auth-setup.md for setup instructions.\n"
        )
        sys.exit(1)

    client_config = {
        "installed": {
            "client_id": client_id,
            "client_secret": client_secret,
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "redirect_uris": ["urn:ietf:wg:oauth:2.0:oob", "http://localhost"],
        }
    }

    print("  Opening browser for Google OAuth consent (Gmail + Calendar)...")
    flow = InstalledAppFlow.from_client_config(client_config, scopes=SCOPES)
    creds = flow.run_local_server(port=0, prompt="consent", access_type="offline")

    if not creds.refresh_token:
        sys.stderr.write(
            "No refresh token returned. Revoke access at "
            "https://myaccount.google.com/permissions and retry.\n"
        )
        sys.exit(1)

    write_env_key("GMAIL_REFRESH_TOKEN", creds.refresh_token)
    print("  Google token saved to .env")
    return creds.refresh_token


def build_credentials(env: dict[str, str]):
    from google.oauth2.credentials import Credentials
    return Credentials(
        token=None,
        refresh_token=env["GMAIL_REFRESH_TOKEN"],
        client_id=env["GMAIL_CLIENT_ID"],
        client_secret=env["GMAIL_CLIENT_SECRET"],
        token_uri="https://oauth2.googleapis.com/token",
        scopes=SCOPES,
    )


def get_gmail_service(env: dict[str, str]):
    """Return an authenticated Gmail API service."""
    try:
        from google.auth.exceptions import RefreshError
        from googleapiclient.discovery import build
    except ImportError:
        raise ImportError("Run: pip install google-api-python-client google-auth")

    if not env.get("GMAIL_REFRESH_TOKEN"):
        print("  No GMAIL_REFRESH_TOKEN — starting OAuth flow...")
        env["GMAIL_REFRESH_TOKEN"] = run_oauth_flow(env)

    creds = build_credentials(env)
    service = build("gmail", "v1", credentials=creds, cache_discovery=False)

    try:
        service.users().getProfile(userId="me").execute()
    except RefreshError:
        print("  Gmail token expired or revoked — re-running OAuth flow...")
        env["GMAIL_REFRESH_TOKEN"] = run_oauth_flow(env)
        creds = build_credentials(env)
        service = build("gmail", "v1", credentials=creds, cache_discovery=False)

    return service


def get_calendar_service(env: dict[str, str]):
    """Return an authenticated Google Calendar API service.

    If the existing refresh token doesn't include calendar.readonly scope,
    a one-time re-consent flow is triggered to obtain the expanded token.
    """
    try:
        from googleapiclient.discovery import build
        from googleapiclient.errors import HttpError
    except ImportError:
        raise ImportError("Run: pip install google-api-python-client google-auth")

    if not env.get("GMAIL_REFRESH_TOKEN"):
        print("  No GMAIL_REFRESH_TOKEN — starting OAuth flow...")
        env["GMAIL_REFRESH_TOKEN"] = run_oauth_flow(env)

    creds = build_credentials(env)
    service = build("calendar", "v3", credentials=creds, cache_discovery=False)

    # Verify calendar access — re-consent if scope was not previously granted
    try:
        service.calendarList().list(maxResults=1).execute()
    except HttpError as e:
        if e.resp.status in (401, 403):
            print("  Calendar access not yet authorised — re-running OAuth flow with calendar scope...")
            env["GMAIL_REFRESH_TOKEN"] = run_oauth_flow(env)
            creds = build_credentials(env)
            service = build("calendar", "v3", credentials=creds, cache_discovery=False)
        else:
            raise
    except Exception:
        # RefreshError — token fully invalid
        print("  Token invalid — re-running OAuth flow...")
        env["GMAIL_REFRESH_TOKEN"] = run_oauth_flow(env)
        creds = build_credentials(env)
        service = build("calendar", "v3", credentials=creds, cache_discovery=False)

    return service


def get_docs_service(env: dict[str, str]):
    """Return an authenticated Google Docs API service.

    If the existing refresh token doesn't include the documents scope,
    a one-time re-consent flow is triggered to obtain the expanded token.
    """
    try:
        from googleapiclient.discovery import build
        from googleapiclient.errors import HttpError
    except ImportError:
        raise ImportError("Run: pip install google-api-python-client google-auth")

    if not env.get("GMAIL_REFRESH_TOKEN"):
        print("  No GMAIL_REFRESH_TOKEN — starting OAuth flow...")
        env["GMAIL_REFRESH_TOKEN"] = run_oauth_flow(env)

    creds = build_credentials(env)
    service = build("docs", "v1", credentials=creds, cache_discovery=False)

    # Verify docs access — re-consent if scope was not previously granted
    try:
        service.documents().get(documentId="1").execute()
    except HttpError as e:
        if e.resp.status in (401, 403):
            print("  Google Docs access not yet authorised — re-running OAuth flow with documents scope...")
            env["GMAIL_REFRESH_TOKEN"] = run_oauth_flow(env)
            creds = build_credentials(env)
            service = build("docs", "v1", credentials=creds, cache_discovery=False)
        # 404 means auth worked fine, doc just doesn't exist — that's expected
    except Exception:
        print("  Token invalid — re-running OAuth flow...")
        env["GMAIL_REFRESH_TOKEN"] = run_oauth_flow(env)
        creds = build_credentials(env)
        service = build("docs", "v1", credentials=creds, cache_discovery=False)

    return service


def get_drive_service(env: dict[str, str]):
    """Return an authenticated Google Drive API service.

    If the existing refresh token doesn't include the drive scope,
    a one-time re-consent flow is triggered to obtain the expanded token.
    """
    try:
        from googleapiclient.discovery import build
        from googleapiclient.errors import HttpError
    except ImportError:
        raise ImportError("Run: pip install google-api-python-client google-auth")

    if not env.get("GMAIL_REFRESH_TOKEN"):
        print("  No GMAIL_REFRESH_TOKEN — starting OAuth flow...")
        env["GMAIL_REFRESH_TOKEN"] = run_oauth_flow(env)

    creds = build_credentials(env)
    service = build("drive", "v3", credentials=creds, cache_discovery=False)

    # Verify drive access — re-consent if scope was not previously granted
    try:
        service.files().list(pageSize=1).execute()
    except HttpError as e:
        if e.resp.status in (401, 403):
            print("  Google Drive access not yet authorised — re-running OAuth flow with drive scope...")
            env["GMAIL_REFRESH_TOKEN"] = run_oauth_flow(env)
            creds = build_credentials(env)
            service = build("drive", "v3", credentials=creds, cache_discovery=False)
        else:
            raise
    except Exception:
        print("  Token invalid — re-running OAuth flow...")
        env["GMAIL_REFRESH_TOKEN"] = run_oauth_flow(env)
        creds = build_credentials(env)
        service = build("drive", "v3", credentials=creds, cache_discovery=False)

    return service
