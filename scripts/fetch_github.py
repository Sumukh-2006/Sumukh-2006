"""Tiny GitHub REST client (stdlib only). Set GH_TOKEN (or GITHUB_TOKEN) to avoid the 60 req/h limit."""
import datetime as dt
import json
import os
import time
import urllib.error
import urllib.request
from zoneinfo import ZoneInfo

API = "https://api.github.com"


def _get(url):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "profile-asset-builder",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            retry = e.headers.get("Retry-After")
            if e.code in (403, 429) and retry and attempt < 3:
                time.sleep(min(int(retry), 60))
            elif e.code in (500, 502, 503, 504) and attempt < 3:
                time.sleep(2 ** attempt)
            else:
                raise RuntimeError(f"GitHub API {e.code} for {url}: {e.read()[:200]!r}") from e


def paged(url):
    page = 1
    while True:
        sep = "&" if "?" in url else "?"
        batch = _get(f"{url}{sep}per_page=100&page={page}")
        yield from batch
        if len(batch) < 100:
            return
        page += 1


def fetch_repos(cfg):
    """Pinned repos first (config order), then the most recently pushed public non-forks."""
    user = cfg["github_user"]
    pinned = list(cfg["repos"])
    meta = {r["name"]: r for r in paged(f"{API}/users/{user}/repos?sort=pushed&type=owner")}
    out = []
    for name in pinned:
        r = meta.get(name)
        out.append({"name": name, "pinned": True, "pushed": r["pushed_at"] if r else None})
    extra = [r for r in meta.values() if r["name"] not in pinned and not r["fork"]]
    extra.sort(key=lambda r: r["pushed_at"], reverse=True)
    for r in extra[: max(0, cfg["max_comets"] - len(out))]:
        out.append({"name": r["name"], "pinned": False, "pushed": r["pushed_at"]})
    return out


def fetch_commits(cfg):
    """All non-merge commits by the user in the configured repos -> [{repo, sha, date}] (local dates)."""
    user, tz = cfg["github_user"], ZoneInfo(cfg["timezone"])
    authors = [user] + list(cfg.get("author_emails", []))
    seen, out = set(), []
    for repo in cfg["repos"]:
        for author in authors:
            try:
                commits = list(paged(f"{API}/repos/{user}/{repo}/commits?author={author}"))
            except RuntimeError as e:
                print(f"  ! skipping {repo}/{author}: {e}")
                continue
            for c in commits:
                if c["sha"] in seen or len(c.get("parents", [])) > 1:
                    continue
                seen.add(c["sha"])
                when = dt.datetime.fromisoformat(c["commit"]["author"]["date"].replace("Z", "+00:00"))
                out.append({"repo": repo, "sha": c["sha"], "date": when.astimezone(tz).date().isoformat()})
    return out


def commit_lines_by_language(cfg, repo, sha):
    """Lines added in one commit, bucketed by language, honouring the exclude lists."""
    lang_cfg = cfg["languages"]
    detail = _get(f"{API}/repos/{cfg['github_user']}/{repo}/commits/{sha}")
    totals = {}
    for f in detail.get("files", []):
        name = f["filename"]
        low = name.lower()
        ext = os.path.splitext(low)[1]
        if ext in lang_cfg["exclude_ext"] or any(p in name for p in lang_cfg["exclude_paths"]):
            continue
        lang = lang_cfg["ext_map"].get(ext, "Other")
        totals[lang] = totals.get(lang, 0) + f.get("additions", 0)
    return totals
