"""Builds assets/orbit.svg. Comets are your real repositories.

  python scripts/build_orbit.py            # render from data/repos.json (offline)
  python scripts/build_orbit.py --online   # refresh data/repos.json from the GitHub API first
"""
import datetime as dt
import math
import sys

from common import *

CX, CY = 500, 306
RINGS = [(155, 92), (240, 137), (325, 180), (432, 228)]
RING_PHASE = [0.0, 7.47, 4.47, 0.0]
ORBIT_DUR = 70
SLOT = 3  # seconds each comet is on screen


def pill_w(label):
    return round(7.3 * len(label) + 30, 1)


def ring_path(rx, ry):
    return f"M {CX + rx} {CY} A {rx} {ry} 0 1 1 {CX - rx} {CY} A {rx} {ry} 0 1 1 {CX + rx} {CY}"


def tech_ring(items, ring):
    rx, ry = RINGS[ring]
    p = ring_path(rx, ry)
    out = [f'<path d="{p}" fill="none" stroke="{GOLD}" stroke-width="1" stroke-linecap="round" stroke-dasharray="0.1 9"/>']
    for i, label in enumerate(items):
        w = pill_w(label)
        begin = RING_PHASE[ring] + i * ORBIT_DUR / len(items)
        out.append(
            f'<g><animateMotion dur="{ORBIT_DUR}s" begin="-{begin:.2f}s" repeatCount="indefinite" path="{p}"/>'
            f'<rect x="{-w / 2:.1f}" y="-12" width="{w}" height="24" rx="12" fill="{BLACK}" stroke="{GOLD}"/>'
            f'<circle cx="{-w / 2 + 12:.1f}" cy="0" r="4" fill="{GOLD}"/>'
            f'{text(7, 4, label, 12, anchor="middle")}</g>'
        )
    return "".join(out)


def fmt_push(iso):
    d = dt.datetime.fromisoformat(iso.replace("Z", "+00:00"))
    return f"{d.day} {d:%b}"


def comets(repos, limit):
    repos = repos[:limit]
    n = len(repos)
    T = n * SLOT
    out = []
    for i, r in enumerate(repos):
        label = ("★ " if r["pinned"] else "") + r["name"]
        if r.get("pushed"):
            label += f"  ·  {fmt_push(r['pushed'])}"
        width = 7.2 * len(label)
        top = i % 2 == 0
        y0, y1 = (30, 66) if top else (550, 568)
        ex_max = 975 - width - 10                      # keep the label inside the card
        sx = min(350 + 90 * ((i // 2) % 2), ex_max - 120)
        ex = min(sx + 310, ex_max)
        ang = math.degrees(math.atan2(y1 - y0, ex - sx))
        t0, t1 = i * SLOT, (i + 1) * SLOT
        op = kf("opacity", [(t0, 0), (t0 + 0.03, 1), (t1 - 0.03, 1), (t1, 0)], T)
        mv = kf("transform", [(t0, f"{sx},{y0}"), (t1, f"{ex:.0f},{y1}")], T, tag="animateTransform", extra='type="translate"')
        out.append(
            f'<g opacity="0">{op}{mv}'
            f'<g transform="rotate({ang:.1f})"><line x1="-90" y1="0" x2="0" y2="0" stroke="{GOLD}" stroke-width="2"/></g>'
            f'<circle r="4" fill="{WHITE}"/>{text(10, 4, label, 12)}</g>'
        )
    return "".join(out)


def render(cfg, repos):
    o = cfg["orbit"]
    parts = [head(1000, 600, f"{o['name']} at the centre, technologies in orbit, repositories passing as comets")]
    parts.append(stars(1000, 600, 60))
    for ring, items in enumerate(o["rings"]):
        parts.append(tech_ring(items, ring))

    centre_img_path = o.get("centre_image")
    centre_full_path = path(centre_img_path) if centre_img_path else None
    if centre_full_path and os.path.exists(centre_full_path):
        import base64
        with open(centre_full_path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("ascii")
        ext = os.path.splitext(centre_full_path)[1].lower().lstrip(".")
        mime = "image/png" if ext == "png" else "image/jpeg"
        data_uri = f"data:{mime};base64,{b64}"
        centre_node = (
            f'<defs><clipPath id="centre-clip"><circle cx="{CX}" cy="{CY}" r="52"/></clipPath></defs>'
            f'<circle cx="{CX}" cy="{CY}" r="52" fill="{BLACK}"/>'
            f'<image href="{data_uri}" xlink:href="{data_uri}" x="{CX - 52}" y="{CY - 52}" width="104" height="104" '
            f'clip-path="url(#centre-clip)" preserveAspectRatio="xMidYMid slice"/>'
        )
    else:
        centre_node = (
            f'<circle cx="{CX}" cy="{CY}" r="52" fill="{BLACK}"/>'
            f'{text(CX, CY + 13, o["initials"], 38, anchor="middle", weight=700)}'
        )

    parts.append(
        f'<circle cx="{CX}" cy="{CY}" r="62" fill="none" stroke="{GOLD}" stroke-width="1">'
        f'<animate attributeName="r" values="58;70;58" dur="4s" repeatCount="indefinite"/></circle>'
        f'{centre_node}'
        f'<circle cx="{CX}" cy="{CY}" r="52" fill="none" stroke="{GOLD}" stroke-width="2.5"/>'
    )
    parts.append(comets(repos, cfg["max_comets"]))
    parts.append(text(28, 40, o["name"], 24, weight=700))
    for i, line in enumerate(o["lines"]):
        parts.append(text(28, 62 + 17 * i, line, 12))
    parts.append(text(976, 592, "orbits: tech stack  ·  comets: repositories, pinned ★ first", 11, anchor="end"))
    parts.append("</svg>")
    return "".join(parts)


if __name__ == "__main__":
    cfg = load("config.json")
    if "--online" in sys.argv:
        import fetch_github as gh
        repos = gh.fetch_repos(cfg)
        dump("repos.json", {"repos": repos})
    repos = load("repos.json")["repos"]
    save("assets/orbit.svg", render(cfg, repos))
