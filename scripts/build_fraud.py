"""Builds assets/fraud-resilience.svg from data/fraud_runs.json.

Add `recovery_seconds` to any scenario and a recovery-time bar column appears automatically.
Nothing is invented: scenarios with no timing simply have no bar.
"""
from common import *

ROW0, STEP = 112, 46


def render(data):
    sc = data["scenarios"]
    timed = [s for s in sc if s.get("recovery_seconds") is not None]
    h = ROW0 + STEP * len(sc) + 24
    out = [head(1000, h, f"{data['title']}: " + ", ".join(f"{s['name']} {s['result']}" for s in sc))]
    out.append(text(28, 36, "RESILIENCE", 11, extra='letter-spacing="3"'))
    out.append(text(28, 62, data["title"], 18, weight=700))
    out.append(text(28, 84, data["subtitle"], 12))
    peak = max((s["recovery_seconds"] for s in timed), default=1) or 1
    if timed:
        out.append(text(700, 98, "RECOVERY TIME", 10, extra='letter-spacing="1.5"'))
    for i, s in enumerate(sc):
        y = ROW0 + STEP * i
        out.append(f'<line x1="28" y1="{y - 18}" x2="972" y2="{y - 18}" stroke="{ACCENT}" stroke-width="0.4" stroke-dasharray="1 5"/>')
        out.append(text(28, y + 4, s["name"], 14, weight=700))
        ok = s["result"].lower() == "pass"
        chip_fill = ACCENT if ok else RED
        out.append(f'<rect x="262" y="{y - 12}" width="62" height="22" rx="11" fill="{chip_fill}"/>')
        out.append(text(293, y + 3, "PASS" if ok else "FAIL", 11, BLACK, "middle", 700))
        if s.get("detail"):
            out.append(text(344, y + 4, s["detail"], 12))
        if timed and s.get("recovery_seconds") is not None:
            w = max(6.0, 190 * s["recovery_seconds"] / peak)
            out.append(f'<rect x="700" y="{y - 6}" width="190" height="12" rx="6" fill="{BLACK}" stroke="{ACCENT}" stroke-width="0.6"/>')
            out.append(f'<rect x="700" y="{y - 6}" width="{w:.1f}" height="12" rx="6" fill="{ACCENT}"/>')
            out.append(text(972, y + 4, f"{s['recovery_seconds']:g} s", 12, anchor="end", weight=700))
    out.append("</svg>")
    return "".join(out)


if __name__ == "__main__":
    save("assets/fraud-resilience.svg", render(load("fraud_runs.json")))
