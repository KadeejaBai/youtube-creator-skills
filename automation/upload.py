#!/usr/bin/env python3
"""Upload one video to YouTube using the title and description in its storyboard."""
import argparse
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

TOKEN_URL = "https://oauth2.googleapis.com/token"
UPLOAD_URL = "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status"


def details(board, privacy):
    """Build the request body, refusing anything YouTube would reject."""
    info = board.get("upload", {})
    title, description = info.get("title", "").strip(), info.get("description", "").strip()
    if not 0 < len(title) <= 100 or set("<>") & set(title + description):
        raise SystemExit("upload.title must be 1 to 100 characters, and < or > cannot be used")
    if len(description.encode()) > 5000:
        raise SystemExit("upload.description is too long")
    if privacy not in ("private", "unlisted", "public"):
        raise SystemExit("privacy must be private, unlisted or public")
    return {
        "snippet": {"title": title, "description": description, "categoryId": info.get("category", "26")},
        "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True},
    }


def call(request):
    try:
        return urllib.request.urlopen(request, timeout=300)
    except urllib.error.HTTPError as err:
        raise SystemExit(f"YouTube answered {err.code}: {err.read().decode(errors='replace')[:800]}")


def access_token():
    form = {"client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
            "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}
    with call(urllib.request.Request(TOKEN_URL, urllib.parse.urlencode(form).encode())) as reply:
        return json.load(reply)["access_token"]


def upload(video, body, token):
    data = Path(video).read_bytes()
    start = urllib.request.Request(UPLOAD_URL, json.dumps(body).encode(), {
        "Authorization": f"Bearer {token}", "Content-Type": "application/json; charset=UTF-8",
        "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(len(data))})
    with call(start) as reply:
        session = reply.headers["Location"]
    with call(urllib.request.Request(session, data, {"Content-Type": "video/mp4"}, method="PUT")) as reply:
        return json.load(reply)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("storyboard")
    parser.add_argument("video", nargs="?")
    parser.add_argument("--privacy", default="private")
    parser.add_argument("--check", action="store_true", help="only check the title and description")
    args = parser.parse_args()
    body = details(json.loads(Path(args.storyboard).read_text(encoding="utf-8")), args.privacy)
    if args.check:
        print(f"Ready: {body['snippet']['title']}")
        return
    result = upload(args.video, body, access_token())
    print(f"Uploaded as {result['status']['privacyStatus']}: https://youtu.be/{result['id']}")


if __name__ == "__main__":
    main()
