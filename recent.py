"""Fill the <!-- recent:start --> ... <!-- recent:end --> block in README.md
with chunky cartoon pop badges for the most recently pushed public repos."""

import json
import os
import re
import urllib.parse
import urllib.request

USER = os.environ.get("USER_NAME", "couder-04")
TOKEN = os.environ.get("ACCESS_TOKEN") or os.environ.get("GITHUB_TOKEN")
SKIP = {USER}
COUNT = 5

LANG_COLORS = {
    "Python": "38BDF8",
    "C++": "FF6B4A",
    "TypeScript": "C084FC",
    "JavaScript": "FACC15",
    "Jupyter Notebook": "FB923C",
    "HTML": "FB7185",
    "PLpgSQL": "34D399",
}


def fetch_repos():
    url = f"https://api.github.com/users/{USER}/repos?sort=pushed&type=owner&per_page=30"
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def build_badges(repos):
    pills = []
    for repo in repos:
        if repo["fork"] or repo["private"] or repo["name"] in SKIP:
            continue
        name = repo["name"]
        lang = repo.get("language") or "repo"
        color = LANG_COLORS.get(lang, "34D399")
        label = urllib.parse.quote(name.replace("-", "--").replace("_", "__"))
        msg = urllib.parse.quote(lang.replace("-", "--").replace("_", "__"))
        badge = f"https://img.shields.io/badge/{label}-{msg}-{color}?style=for-the-badge&labelColor=14161F"
        pills.append(f'<a href="{repo["html_url"]}"><img src="{badge}" alt="{name}" /></a>')
        if len(pills) == COUNT:
            break
    return " ".join(pills)


def main():
    try:
        row = build_badges(fetch_repos())
    except Exception as e:
        print(f"recent.py: skipping update ({e})")
        return

    with open("README.md", encoding="utf-8") as f:
        readme = f.read()

    block = f"<!-- recent:start -->\n<p>{row}</p>\n<!-- recent:end -->"
    new = re.sub(r"<!-- recent:start -->.*?<!-- recent:end -->", block, readme, flags=re.S)

    if new != readme:
        with open("README.md", "w", encoding="utf-8") as f:
            f.write(new)
        print("README.md updated")
    else:
        print("README.md already up to date")


if __name__ == "__main__":
    main()
