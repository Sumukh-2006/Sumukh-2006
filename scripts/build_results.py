"""Builds assets/containment-results.svg from data/containment_results.json.

It refuses to render until every value is filled in, so unverified numbers never reach a public README.
  python scripts/build_results.py          # real chart (needs real data)
  python scripts/build_results.py --demo   # watermarked preview with fake numbers -> preview/
"""
import sys

from common import *

DEMO_VALUES = [4.1, 9.8, 8.7, 7.9, 12.4, 6.6, 10.2, 9.1, 11.5, 7.2]


def render(d, demo=False):
    rows = d["series"]
    rows = sorted(rows, key=lambda r: r["value"], reverse=not d["lower_is_better"])
    peak = max(r["value"] for r in rows) or 1
    n = len(rows)
    foot = 92 + 32 * n + 22
    h = foot + 20
    out = [head(1000, h, f"{d['title']}: {d['metric']}")]
    out.append(text(28, 36, "RESULTS", 11, extra='letter-spacing="3"'))
    out.append(text(28, 62, d["title"], 18, weight=700))
    better = "lower is better" if d["lower_is_better"] else "higher is better"
    out.append(text(28, 82, f"{d['metric']}  ·  {better}", 12))
    for i, r in enumerate(rows):
        ty = 112 + 32 * i
        ours = bool(r.get("ours"))
        out.append(text(28, ty, r["name"], 13, ACCENT if ours else WHITE, weight=700 if ours else 400))
        out.append(f'<rect x="250" y="{ty - 10}" width="560" height="12" rx="6" fill="{BLACK}" stroke="{ACCENT}" stroke-width="0.6"/>')
        w = max(6.0, 560 * r["value"] / peak)
        out.append(f'<rect x="250" y="{ty - 10}" width="{w:.1f}" height="12" rx="6" fill="{ACCENT if ours else WHITE}"/>')
        out.append(text(880, ty, f"{r['value']:g}{d.get('unit', '')}", 13, anchor="end", weight=700))
    runs = f"{d['runs']:,} runs  ·  " if d.get("runs") else ""
    out.append(text(28, foot, runs + d["note"], 10.5))
    if demo:
        out.append(f'<g transform="rotate(-12 500 {h / 2})" opacity="0.55">{text(500, h / 2 + 14, "DEMO DATA, NOT REAL RESULTS", 46, RED, "middle", 700)}</g>')
    out.append("</svg>")
    return "".join(out)


def validate(d):
    problems = []
    if not d.get("runs"):
        problems.append("'runs' is empty")
    if "FILL ME" in d["metric"] or "FILL ME" in d["note"]:
        problems.append("'metric' / 'note' still say FILL ME")
    for r in d["series"]:
        if r.get("value") is None:
            problems.append(f"no value for '{r['name']}'")
    return problems


if __name__ == "__main__":
    d = load("containment_results.json")
    if "--demo" in sys.argv:
        import copy
        d = copy.deepcopy(d)
        d["metric"], d["note"], d["runs"] = "agents compromised at containment (made-up numbers)", "preview of the layout only", None
        for r, v in zip(d["series"], DEMO_VALUES):
            r["value"] = v
        save("preview/containment-results-DEMO.svg", render(d, demo=True))
    else:
        problems = validate(d)
        if problems:
            print("Not rendering containment-results.svg yet. Fix data/containment_results.json:")
            for p in problems[:6]:
                print("  -", p)
            sys.exit(1)
        save("assets/containment-results.svg", render(d))
