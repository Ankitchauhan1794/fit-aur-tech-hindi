#!/usr/bin/env python3
"""Create ONE unpublished Blogger draft from a JSON file.

Default run is local validation only (no network, exit 0).
Use --create-draft only after the four BLOGGER_* secrets are configured.
Before creating, it checks live + draft posts for the exact same title
and refuses to create a duplicate.
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

def fail(message):
    print(message, file=sys.stderr)
    raise SystemExit(1)

def load_post(path):
    try:
        post = json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception as exc:
        fail(f"Cannot read valid JSON from {path}: {exc}")
    if not isinstance(post, dict):
        fail("Post JSON must be an object.")
    title = post.get("title")
    content = post.get("content")
    labels = post.get("labels", [])
    if not isinstance(title, str) or not title.strip():
        fail("Draft requires a non-empty title.")
    if not isinstance(content, str) or "<h2>" not in content:
        fail("Draft requires HTML content with at least one <h2>.")
    if "{{" in content or "}}" in content:
        fail("Draft content still contains a {{placeholder}}.")
    if not isinstance(labels, list) or not all(isinstance(x, str) and x.strip() for x in labels):
        fail("labels must be a list of non-empty strings.")
    # Only send the fields Blogger needs.
    return {"title": title.strip(), "content": content, "labels": labels}

def request_json(url, body=None, content_type=None, token=None, method=None):
    headers = {}
    if content_type:
        headers["Content-Type"] = content_type
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        detail = ""
        try:
            payload = json.loads(error.read().decode("utf-8", "replace"))
            detail = payload.get("error", {}).get("message", "") if isinstance(payload, dict) else ""
        except Exception:
            pass
        fail(f"Google API returned HTTP {error.code}" + (f": {detail}" if detail else "."))
    except (urllib.error.URLError, TimeoutError) as error:
        fail(f"Network/timeout error: {error}. Check Blogger drafts before retrying; Google may have accepted the request.")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="content/blogger/browser-cache.json")
    parser.add_argument("--create-draft", action="store_true")
    args = parser.parse_args()

    post = load_post(args.input)
    print(f"Local validation passed: {post['title']}")
    if not args.create_draft:
        print("No network request made. Re-run with --create-draft to create one unpublished draft.")
        return 0

    blog_id = os.environ.get("BLOGGER_BLOG_ID", "").strip()
    credentials = {
        "client_id": os.environ.get("BLOGGER_CLIENT_ID", ""),
        "client_secret": os.environ.get("BLOGGER_CLIENT_SECRET", ""),
        "refresh_token": os.environ.get("BLOGGER_REFRESH_TOKEN", ""),
        "grant_type": "refresh_token",
    }
    if not blog_id.isdigit() or not all(credentials.values()):
        fail("Configure BLOGGER_BLOG_ID, BLOGGER_CLIENT_ID, BLOGGER_CLIENT_SECRET and BLOGGER_REFRESH_TOKEN as GitHub Actions secrets. Never paste them in chat.")

    token_data = request_json(
        "https://oauth2.googleapis.com/token",
        urllib.parse.urlencode(credentials).encode(),
        "application/x-www-form-urlencoded",
        method="POST",
    )
    token = token_data.get("access_token")
    if not token:
        fail("Google token response had no access_token. Check OAuth setup / refresh-token expiry.")

    # Dedupe: exact-title check across live and draft posts.
    for status in ("live", "draft"):
        query = urllib.parse.urlencode({"status": status, "fetchBodies": "false", "maxResults": "500"})
        listing = request_json(
            f"https://www.googleapis.com/blogger/v3/blogs/{blog_id}/posts?{query}",
            token=token, method="GET",
        )
        for item in listing.get("items", []):
            if item.get("title", "").strip() == post["title"]:
                fail(f"Duplicate refused: a {status} post with this exact title already exists (ID: {item.get('id')}).")

    draft = request_json(
        f"https://www.googleapis.com/blogger/v3/blogs/{blog_id}/posts?isDraft=true",
        json.dumps(post, ensure_ascii=False).encode("utf-8"),
        "application/json",
        token=token,
        method="POST",
    )
    print(f"Draft created (unpublished). Blogger post ID: {draft.get('id')}")
    print("Next: open Blogger drafts, check on a real phone, add screenshots, verify every link as an outsider, then ask live-or-schedule before publishing.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
