"""Shared helpers for the profile asset generators (pure stdlib)."""
import html
import json
import os
import random

GOLD = "#FFD700"
WHITE = "#FFFFFF"
BLACK = "#000000"
RED = "#FF5252"      # threat colour, used only by the containment animation
GREY = "#6B6B6B"     # dim edges
FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def path(*parts):
    return os.path.join(ROOT, *parts)


def load(name):
    with open(path("data", name), encoding="utf-8") as f:
        return json.load(f)


def dump(name, obj):
    with open(path("data", name), "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)
        f.write("\n")


def save(rel, s):
    full = path(rel)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(s)
    print(f"wrote {rel} ({len(s):,} bytes)")


def esc(s):
    return html.escape(str(s), quote=True)


def head(w, h, label):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="{esc(label)}" font-family="{FONT}">'
        f'<rect width="{w}" height="{h}" rx="16" fill="{BLACK}"/>'
    )


def text(x, y, s, size=12, fill=WHITE, anchor="start", weight=400, extra=""):
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" '
        f'text-anchor="{anchor}" font-weight="{weight}" {extra}>{esc(s)}</text>'
    )


def stars(w, h, n=60, seed=7):
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        x, y = rnd.randint(0, w), rnd.randint(0, h)
        r = [0.6, 0.95, 1.3][i % 3]
        dur = 2.5 + (i % 5)
        out.append(
            f'<circle cx="{x}" cy="{y}" r="{r:.2f}" fill="{WHITE}">'
            f'<animate attributeName="r" values="0.3;1.2;0.3" dur="{dur}s" begin="-{i}s" repeatCount="indefinite"/></circle>'
        )
    return "".join(out)


def kf(attr, pts, T, tag="animate", extra=""):
    """Piecewise-linear SMIL animation over one cycle of T seconds.

    pts = [(t_seconds, value), ...]; the first/last value is held out to 0 and T.
    """
    pts = sorted(pts, key=lambda p: p[0])
    if pts[0][0] > 0:
        pts.insert(0, (0, pts[0][1]))
    if pts[-1][0] < T:
        pts.append((T, pts[-1][1]))
    times, vals, last = [], [], -1.0
    for t, v in pts:
        if times and t <= last:
            t = last + 1e-3
        times.append(t)
        vals.append(v)
        last = t
    times[-1] = T
    kt = ";".join(f"{t / T:.4f}" for t in times)
    return (
        f'<{tag} attributeName="{attr}" {extra} dur="{T}s" repeatCount="indefinite" '
        f'keyTimes="{kt}" values="{";".join(str(v) for v in vals)}"/>'
    )


def step(init, events, dt=0.35):
    """Turn [(t, new_value), ...] into keyframes that hold, then ease over dt seconds."""
    pts, prev = [(0, init)], init
    for t, v in events:
        pts.append((t, prev))
        pts.append((t + dt, v))
        prev = v
    return pts
