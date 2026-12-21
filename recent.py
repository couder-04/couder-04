"""Fill the <!-- recent:start --> ... <!-- recent:end --> block in README.md
with my most recently pushed public repos. Runs in the daily workflow.
No extra dependencies, just the standard library."""

import json
import os
import re
import urllib.request
from datetime import datetime

USER = os.environ.get("USER_NAME", "couder-04")
TOKEN = os.environ.get("ACCESS_TOKEN") or os.environ.get("GITHUB_TOKEN")
SKIP = {USER}  # don't list the profile repo itself
COUNT = 5


def fetch_repos():
    url = f"https://api.github.com/users/{USER}/repos?sort=pushed&type=owner&per_page=30"
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def build_lines(repos):
    lines = []
    for repo in repos:
        if repo["fork"] or repo["private"] or repo["name"] in SKIP:
            continue
        pushed = datetime.strptime(repo["pushed_at"], "%Y-%m-%dT%H:%M:%SZ")
        desc = (repo.get("description") or "").strip()
        if len(desc) > 90:
            desc = desc[:87].rsplit(" ", 1)[0] + "..."
        lang = repo.get("language")
        line = f"- [{repo['name']}]({repo['html_url']})"
        if desc:
            line += f" — {desc}"
        meta = [m for m in (lang, pushed.strftime("%b %d, %Y")) if m]
        line += f" <sub>{' · '.join(meta)}</sub>"
        lines.append(line)
        if len(lines) == COUNT:
            break
    return lines


def main():
    try:
        lines = build_lines(fetch_repos())
    except Exception as e:  # keep the old block if the API is having a bad day
        print(f"recent.py: skipping update ({e})")
        return

    with open("README.md", encoding="utf-8") as f:
        readme = f.read()

    block = "<!-- recent:start -->\n" + "\n".join(lines) + "\n<!-- recent:end -->"
    new = re.sub(r"<!-- recent:start -->.*?<!-- recent:end -->", block, readme, flags=re.S)

    if new != readme:
        with open("README.md", "w", encoding="utf-8") as f:
            f.write(new)
        print("README.md updated")
    else:
        print("README.md already up to date")


if __name__ == "__main__":
    main()
