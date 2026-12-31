#!/usr/bin/env python3
"""Sign in once on your own computer and print the refresh token for GitHub.

First: pip install google-auth-oauthlib
"""
import sys

from google_auth_oauthlib.flow import InstalledAppFlow

if len(sys.argv) != 2:
    raise SystemExit("Usage: python3 get_token.py client_secret.json")
flow = InstalledAppFlow.from_client_secrets_file(
    sys.argv[1], ["https://www.googleapis.com/auth/youtube.upload"])
login = flow.run_local_server(port=0, access_type="offline", prompt="consent")
print("\nYT_REFRESH_TOKEN (treat this like a password):\n")
print(login.refresh_token)
