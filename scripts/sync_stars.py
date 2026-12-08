"""Sync public GitHub stars while preserving curated categories and copy."""

import argparse
from copy import deepcopy
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import yaml


def fetch_page(url, token, attempts=5):
    headers = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "yeats-public-stars-sync"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    for attempt in range(attempts):
        try:
            with urlopen(Request(url, headers=headers), timeout=30) as response:
                data = json.load(response)
            if not isinstance(data, list) or any(
                not isinstance(repo, dict)
                or not isinstance(repo.get("full_name"), str)
                or not re.fullmatch(r"[\w.-]+/[\w.-]+", repo["full_name"])
                or repo.get("private") is True
                for repo in data
            ):
                raise RuntimeError("Invalid public repository page; existing data retained.")
            return data
        except HTTPError as error:
            rate_limited = error.code == 429 or (error.code == 403 and (
                error.headers.get("Retry-After") or error.headers.get("X-RateLimit-Remaining") == "0"))
            if not (rate_limited or 500 <= error.code <= 599):
                raise RuntimeError(f"GitHub HTTP {error.code}; check authentication or access. Existing data retained.") from None
            hint = error.headers.get("Retry-After", "0")
            delay = max(2 ** attempt, int(hint) if hint.isdigit() else 0)
            reset = error.headers.get("X-RateLimit-Reset", "0")
            if rate_limited and reset.isdigit():
                delay = max(delay, int(reset) - time.time())
            if delay > 60:
                raise RuntimeError("GitHub rate limit requires a later retry; existing data retained.") from None
        except (URLError, TimeoutError, ConnectionError):
            delay = 2 ** attempt
        if attempt == attempts - 1:
            raise RuntimeError("GitHub request failed after retries; existing data retained.")
        print(f"Temporary GitHub request failure; retry {attempt + 1}/{attempts - 1} in {delay:.0f}s.")
        time.sleep(delay)


def fetch_stars(username, token):
    if not re.fullmatch(r"[A-Za-z0-9-]+", username):
        raise ValueError("Invalid GitHub username")
    result = {}
    # New stars append to the end rather than shifting the first pages.
    for page in range(1, 1001):
        batch = fetch_page(f"https://api.github.com/users/{username}/starred?per_page=100&page={page}&sort=created&direction=asc", token)
        for repo in batch:
            result[repo["full_name"].lower()] = repo
        if len(batch) < 100:
            return result
    raise RuntimeError("Pagination limit reached; existing data retained.")


def merge_stars(data, starred):
    if not isinstance(data, dict) or not isinstance(data.get("categories"), list):
        raise ValueError("Invalid stars.yml categories")
    result = deepcopy(data)
    existing, removed = set(), 0
    for category in result["categories"]:
        kept = []
        for item in category["items"]:
            key = item["name"].lower()
            existing.add(key)
            if key in starred:
                kept.append(item)
            else:
                removed += 1
        category["items"] = kept
    added = sorted(set(starred) - existing)
    if added:
        inbox = next((c for c in result["categories"] if c["id"] == "inbox"), None)
        if inbox is None:
            inbox = {"id": "inbox", "name": {"zh": "待分类", "en": "Inbox"}, "items": []}
            result["categories"].append(inbox)
        for key in added:
            repo = starred[key]
            inbox["items"].append({"name": repo["full_name"], "desc": (repo.get("description") or "")[:80], "lang": repo.get("language") or ""})
    return result, len(added), removed


def sync(path, username, token, dry_run=False):
    # All pages must succeed before preparing the replacement file.
    starred = fetch_stars(username, token)
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    result, added, removed = merge_stars(data, starred)
    summary = f"Public stars: {len(starred)}; added: {added}; removed: {removed}."
    print(summary)
    if dry_run:
        return
    result["synced_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    serialized = yaml.safe_dump(result, allow_unicode=True, sort_keys=False, width=120)
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, suffix=".tmp", delete=False) as handle:
            temp_path = Path(handle.name)
            handle.write(serialized)
        temp_path.replace(path)
    finally:
        if temp_path and temp_path.exists():
            temp_path.unlink()
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as handle:
            handle.write(f"## Stars sync\n\n{summary}\n\nAll pages fetched successfully; curated categories and descriptions retained.\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", type=Path, default=Path("_data/stars.yml"))
    parser.add_argument("--user", default=os.environ.get("STARS_USER", "YeatsLiao"))
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    try:
        sync(args.file, args.user, os.environ.get("GH_TOKEN", ""), args.dry_run)
    except (RuntimeError, ValueError, OSError, yaml.YAMLError) as error:
        print(f"Stars sync failed: {error}", file=sys.stderr)
        sys.exit(1)
