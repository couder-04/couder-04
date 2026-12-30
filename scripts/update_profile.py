"""Refresh the profile: public PR data, the two pixel-art cards and the README lists.

Standard library only. Run with a token:  GITHUB_TOKEN=$(gh auth token) python scripts/update_profile.py
Only pull requests in public repositories are read, so private work never reaches this page.
"""

import datetime
import html
import json
import os
import pathlib
import re
import urllib.error
import urllib.parse
import urllib.request

from scenes import desk_scene, ridgeline, stars

ROOT = pathlib.Path(__file__).resolve().parent.parent
USER = os.environ.get("USER_NAME", "couder-04")
TOKENS = [t for t in (os.environ.get("ACCESS_TOKEN"), os.environ.get("GITHUB_TOKEN")) if t]
SHORT = {"Hello-FOSS-26_ModelShrinker": "ModelShrinker"}


def api(path, payload=None):
    error = RuntimeError("Set GITHUB_TOKEN")
    for token in TOKENS:
        req = urllib.request.Request(
            "https://api.github.com/" + path,
            data=json.dumps(payload).encode() if payload else None,
            headers={"Accept": "application/vnd.github+json", "Authorization": f"Bearer {token}"},
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            error = e  # an expired ACCESS_TOKEN falls through to GITHUB_TOKEN
    raise error


def pull_requests(state):
    query = urllib.parse.quote(f"author:{USER} type:pr is:public -user:{USER} is:{state}")
    found, page = [], 1
    while True:
        data = api(f"search/issues?q={query}&per_page=100&page={page}")
        if data.get("incomplete_results"):
            raise RuntimeError("GitHub returned partial search results; keeping the old page")
        found += data["items"]
        if len(found) >= data["total_count"] or not data["items"]:
            return found
        page += 1


def by_project(items, date_key):
    groups = {}
    for it in items:
        repo = it["repository_url"].split("/repos/")[1]
        groups.setdefault(repo, []).append(
            {"number": it["number"], "title": it["title"], "url": it["html_url"], "date": it[date_key][:10]})
    out = []
    for repo, prs in groups.items():
        meta = api(f"repos/{repo}")
        if meta["private"]:
            continue
        name = meta["name"]
        out.append({"repo": repo, "org": meta["owner"]["login"], "name": SHORT.get(name, name),
                    "avatar": meta["owner"]["avatar_url"], "stars": meta["stargazers_count"],
                    "prs": sorted(prs, key=lambda p: p["date"], reverse=True)})
    return sorted(out, key=lambda g: (-g["stars"], g["repo"]))


def calendar():
    q = "query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions weeks{firstDay contributionDays{contributionCount}}}}}}"
    data = api("graphql", {"query": q, "variables": {"u": USER}})
    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = [{"start": w["firstDay"], "count": sum(d["contributionCount"] for d in w["contributionDays"])}
             for w in cal["weeks"]]
    return cal["totalContributions"], weeks


def cell(text):
    return html.escape(text, quote=False).replace("|", "\\|").replace("[", "\\[").replace("]", "\\]")


def rows(groups):
    lines = ["| Organisation / project | Stars | Pull requests |", "| :--- | ---: | :--- |"]
    for g in groups:
        prs = "<br />".join(f"[#{p['number']}]({p['url']}) {cell(p['title'])}" for p in g["prs"])
        lines.append(f"| {g['org']} / [**{g['name']}**](https://github.com/{g['repo']}) | {stars(g['stars'])} | {prs} |")
    return "\n".join(lines)


def main():
    merged = by_project(pull_requests("merged"), "closed_at")
    review = by_project(pull_requests("open"), "created_at")
    total, weeks = calendar()
    count = sum(len(g["prs"]) for g in merged)
    waiting = sum(len(g["prs"]) for g in review)
    data = {"updated": datetime.date.today().isoformat(), "merged_count": count, "open_count": waiting,
            "contributions": total, "weeks": weeks, "merged": merged, "open": review}
    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "data/oss.json").write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (ROOT / "assets/desk.svg").write_text(desk_scene(merged, count), encoding="utf-8")
    (ROOT / "assets/ridgeline.svg").write_text(ridgeline(weeks, total), encoding="utf-8")

    block = (f"<!-- oss:start -->\n**{count} pull requests merged** in {len(merged)} projects, {waiting} in review.\n\n"
             f"{rows(merged)}\n\n<details>\n<summary><b>In review ({waiting})</b></summary>\n\n{rows(review)}\n\n"
             "</details>\n<!-- oss:end -->")
    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    new, hits = re.subn(r"<!-- oss:start -->.*?<!-- oss:end -->", lambda _: block, text, flags=re.S)
    if not hits:
        raise SystemExit("README.md has no oss markers")
    readme.write_text(new, encoding="utf-8")
    print(f"{count} merged in {len(merged)} projects, {waiting} in review, {total} contributions")


if __name__ == "__main__":
    main()
