"""Builds assets/activity.svg and assets/languages.svg.

  python scripts/build_stats.py            # render from data/*.json (offline)
  python scripts/build_stats.py --online   # refresh data/*.json from the GitHub API first
"""
import datetime as dt
import sys
from datetime import date, timedelta

from common import *

NUMBER_WORDS = {3: "Three", 4: "Four", 5: "Five", 6: "Six", 7: "Seven", 8: "Eight", 9: "Nine", 10: "Ten"}


def cell_style(n):
    if n == 0:
        return 14, "hollow"
    if n <= 2:
        return 6, ACCENT
    if n <= 5:
        return 10, ACCENT
    if n <= 10:
        return 14, ACCENT
    return 14, WHITE


def render_activity(data, weeks):
    days = {date.fromisoformat(k): v for k, v in data["days"].items()}
    end = date.fromisoformat(data["grid_end"])
    first = min(days) if days else end
    end_sunday = end - timedelta(days=(end.weekday() + 1) % 7)
    grid_start = first - timedelta(days=(first.weekday() + 1) % 7)
    grid_start = max(grid_start, end_sunday - timedelta(weeks=weeks - 1))   # rolling window
    window = {d: n for d, n in days.items() if d >= grid_start}

    cells, month_labels, prev_month = [], [], None
    d, ncols = grid_start, 0
    while d <= end:
        idx = (d - grid_start).days
        col, row = idx // 7, idx % 7
        ncols = max(ncols, col + 1)
        n = window.get(d, 0)
        s, style = cell_style(n)
        x = 28 + 17 * col + (14 - s) / 2
        y = 102 + 17 * row + (14 - s) / 2
        if style == "hollow":
            cells.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{s}" height="{s}" rx="3" fill="{BLACK}" stroke="{ACCENT}" stroke-width="0.5"><title>{d}: {n}</title></rect>')
        else:
            cells.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{s}" height="{s}" rx="3" fill="{style}"><title>{d}: {n}</title></rect>')
        d += timedelta(days=1)
    for col in range(ncols):
        ws = grid_start + timedelta(weeks=col)
        if ws.month != prev_month:
            month_labels.append(text(28 + 17 * col, 92, ws.strftime("%b"), 10))
            prev_month = ws.month

    commits = sum(window.values())
    active = sum(1 for n in window.values() if n > 0)
    best, run, cur = 0, 0, grid_start
    while cur <= end:
        run = run + 1 if window.get(cur, 0) > 0 else 0
        best = max(best, run)
        cur += timedelta(days=1)
    busiest = max(window.values()) if window else 0
    shown_start = max(date.fromisoformat(data["range_label_start"]), grid_start)
    label_end = date.fromisoformat(data["range_label_end"])
    title = f"Commit days, {shown_start.day} {shown_start:%b} to {label_end.day} {label_end:%b %Y}"

    out = [head(1000, 280, f"{commits} commits on {active} active days")]
    out.append(text(28, 36, "ACTIVITY", 11, extra='letter-spacing="3"'))
    out.append(text(28, 62, title, 18, weight=700))
    out += month_labels + cells
    for (x, y, lab, val) in [
        (720, 110, "COMMITS", f"{commits}"),
        (850, 110, "ACTIVE DAYS", f"{active}"),
        (720, 182, "LONGEST STREAK", f"{best} days"),
        (850, 182, "BUSIEST DAY", f"{busiest} commits"),
    ]:
        out.append(text(x, y, lab, 10, extra='letter-spacing="1.5"'))
        out.append(text(x, y + 28, val, 22, weight=700))
    n_repos = NUMBER_WORDS.get(len(load("config.json")["repos"]), str(len(load("config.json")["repos"])))
    out.append(text(28, 264, f"Counted from my commits in {n_repos.lower()} public project repos. Bigger square = more commits; white = over 10.", 10.5))
    out.append("</svg>")
    return "".join(out)


def render_languages(data, top_n):
    by = dict(data["by_language"])
    other = by.pop("Other", 0)
    ranked = sorted(by.items(), key=lambda kv: kv[1], reverse=True)
    rows = ranked[:top_n]
    other += sum(v for _, v in ranked[top_n:])
    if other:
        rows.append(("Other", other))
    total = sum(v for _, v in rows) or 1
    peak = max(v for _, v in rows) or 1
    last_text_y = 100 + 38 * (len(rows) - 1)
    foot_y = last_text_y + 34
    h = foot_y + 16
    out = [head(1000, h, "Share of languages in code lines added by me")]
    out.append(text(28, 36, "LANGUAGES", 11, extra='letter-spacing="3"'))
    out.append(text(28, 62, f"{total:,} code lines added in my commits", 18, weight=700))
    for i, (name, n) in enumerate(rows):
        ty = 100 + 38 * i
        ry = ty - 10
        w = max(6.0, 620 * n / peak)
        out.append(text(28, ty, name, 13))
        out.append(f'<rect x="190" y="{ry}" width="620" height="12" rx="6" fill="{BLACK}" stroke="{ACCENT}" stroke-width="0.6"/>')
        out.append(f'<rect x="190" y="{ry}" width="{w:.1f}" height="12" rx="6" fill="{ACCENT}"></rect>')
        out.append(text(880, ty, f"{100 * n / total:.1f}%", 13, anchor="end", weight=700))
        out.append(text(972, ty, f"{n:,}", 11, anchor="end"))
    n_repos = NUMBER_WORDS.get(len(load("config.json")["repos"]), "The")
    out.append(text(28, foot_y, f"{n_repos} public project repos, merge commits excluded. Notebooks, data, docs and generated results not counted.", 10.5))
    out.append("</svg>")
    return "".join(out)


def refresh(cfg):
    import fetch_github as gh
    print("fetching commits ...")
    commits = gh.fetch_commits(cfg)
    if not commits:
        raise SystemExit("no commits returned; refusing to overwrite existing data")
    days, langs = {}, {}
    for c in commits:
        days[c["date"]] = days.get(c["date"], 0) + 1
    print(f"  {len(commits)} commits on {len(days)} days; reading per-commit language stats ...")
    for c in commits:
        for lang, n in gh.commit_lines_by_language(cfg, c["repo"], c["sha"]).items():
            langs[lang] = langs.get(lang, 0) + n
    today = dt.datetime.now(dt.timezone.utc).astimezone(__import__("zoneinfo").ZoneInfo(cfg["timezone"])).date()
    dump("activity.json", {
        "grid_end": today.isoformat(),
        "range_label_start": min(days),
        "range_label_end": today.isoformat(),
        "days": dict(sorted(days.items())),
    })
    dump("languages.json", {"by_language": dict(sorted(langs.items(), key=lambda kv: -kv[1]))})


if __name__ == "__main__":
    cfg = load("config.json")
    if "--online" in sys.argv:
        refresh(cfg)
    save("assets/activity.svg", render_activity(load("activity.json"), cfg["heatmap_weeks"]))
    save("assets/languages.svg", render_languages(load("languages.json"), cfg["languages"]["top_n"]))
