"""Refresh public GitHub repository totals in the profile README."""
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
API = "https://api.github.com/users/rashnimagar"


def fetch(url):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "rashnimagar-profile"}
    if token := os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    with urlopen(Request(url, headers=headers), timeout=30) as response:
        return json.load(response)


def main():
    profile = fetch(API)
    repos, page = [], 1
    while True:
        batch = fetch(f"{API}/repos?per_page=100&page={page}")
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    stars = sum(repo["stargazers_count"] for repo in repos)
    forks = sum(repo["forks_count"] for repo in repos)
    block = (f"Public repositories: **{profile['public_repos']}** · "
             f"Stars: **{stars}** · Forks: **{forks}** · "
             f"Followers: **{profile['followers']}**")
    readme = ROOT / "README.md"
    source = readme.read_text(encoding="utf-8")
    start, end = "<!-- STATS:START -->", "<!-- STATS:END -->"
    before, remainder = source.split(start, 1)
    _, after = remainder.split(end, 1)
    readme.write_text(before + start + "\n" + block + "\n" + end + after, encoding="utf-8")


if __name__ == "__main__":
    main()
