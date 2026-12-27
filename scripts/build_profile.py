"""Builds the profile artwork in the style of sumukhshandilya.vercel.app.

    python scripts/build_profile.py        (standard library only)

Every image has a light and a dark version. Wide images also have a phone version.
Text is drawn from glyph outlines (data/glyphs.json) because images on GitHub cannot load web fonts.
"""
import math
import random

from common import load, save

GLYPHS, SIGNATURE = load("glyphs.json"), load("signature.json")
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
THEMES = {  # colours taken from the portfolio's stylesheet
    "dark": dict(bg="#2b2b33", fg="#f0f0f0", mut="#b4b4ba", line="#ffffff", lo=.2, card="#1e1e1e", co=.72, glow=.47, dim="#8b8b94"),
    "light": dict(bg="#fdfdfd", fg="#111111", mut="#5c5c5c", line="#000000", lo=.2, card="#ffffff", co=.75, glow=.13, dim="#a3a3a8"),
}
CSS_BACK = (
    ".l1{animation:l1 13s ease-in-out infinite alternate}@keyframes l1{to{transform:translate(-22%,14%)}}"
    ".l2{animation:l2 17s ease-in-out infinite alternate}@keyframes l2{to{transform:translate(26%,24%)}}"
    ".web{transform-box:fill-box;transform-origin:center;animation:web 80s linear infinite}@keyframes web{to{transform:rotate(360deg)}}"
    ".s{animation:s 4s ease-in-out infinite}@keyframes s{50%{opacity:.08}}"
)
STILL = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def svg(w, h, label, body, css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{label}">'
            f"<style>.m{{font-family:{MONO}}}{css}{STILL}</style>{body}</svg>\n")


def width(s, font, size):
    track = -20 if font == "display" else 0
    return sum(GLYPHS[font][ch][0] + track for ch in s) * size / 1000


def text(x, y, s, size, fill, font="text", anchor="start"):
    if anchor == "middle":
        x -= width(s, font, size) / 2
    track, pen, out = (-20 if font == "display" else 0), 0, ""
    for ch in s:
        adv, d = GLYPHS[font][ch]
        if d:
            out += f'<path transform="translate({pen})" d="{d}"/>'
        pen += adv + track
    return f'<g transform="translate({x:.1f} {y:.1f}) scale({size/1000:g})" fill="{fill}">{out}</g>'


def pill(c, x, y, s, size=14, h=30, solid=False, pad=13):
    w = width(s, "bold", size) + 2 * pad
    box = (f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="{h/2}" fill="{c["fg"]}"/>' if solid else
           f'<rect x="{x+.5:.1f}" y="{y+.5}" width="{w-1:.1f}" height="{h-1}" rx="{(h-1)/2}" fill="{c["card"]}" fill-opacity="{c["co"]}" stroke="{c["line"]}" stroke-opacity="{c["lo"]}"/>')
    return box + text(x + pad, y + h / 2 + size * .35, s, size, c["bg"] if solid else c["fg"], "bold"), w


def backdrop(c, w, h, web, seed=5, rx=16):
    """The portfolio's drifting spotlight, twinkling stars and slowly turning line web."""
    cx, cy, r = web
    rnd = random.Random(seed)
    b = (f'<defs><radialGradient id="g1" gradientUnits="userSpaceOnUse" cx="{w*.93:.0f}" cy="{h*.42:.0f}" r="{max(w*.5, h*.62):.0f}"><stop offset="0" stop-color="{c["fg"]}" stop-opacity="{c["glow"]}"/>'
         f'<stop offset="1" stop-color="{c["fg"]}" stop-opacity="0"/></radialGradient>'
         f'<radialGradient id="g2" gradientUnits="userSpaceOnUse" cx="{w*.16:.0f}" cy="0" r="{max(w*.42, h*.4):.0f}"><stop offset="0" stop-color="#888" stop-opacity="{c["glow"]*.8:.2f}"/>'
         f'<stop offset="1" stop-color="#888" stop-opacity="0"/></radialGradient><clipPath id="k"><rect width="{w}" height="{h}" rx="{rx}"/></clipPath></defs>'
         f'<g clip-path="url(#k)"><rect width="{w}" height="{h}" fill="{c["bg"]}"/><g class="l1"><rect x="{-w}" y="{-h}" width="{3*w}" height="{3*h}" fill="url(#g1)"/></g><g class="l2"><rect x="{-w}" y="{-h}" width="{3*w}" height="{3*h}" fill="url(#g2)"/></g>')
    for _ in range(26):
        b += f'<circle class="s" style="animation-delay:-{rnd.random()*4:.1f}s" cx="{rnd.randint(0, w)}" cy="{rnd.randint(0, h)}" r="{rnd.choice((.8, 1.1, 1.5))}" fill="{c["fg"]}" opacity=".6"/>'
    pts = [(cx + r * math.sqrt(rnd.random()) * math.cos(a), cy + r * .8 * math.sqrt(rnd.random()) * math.sin(a)) for a in (rnd.random() * 6.283 for _ in range(46))]
    lines = set()
    for i, p in enumerate(pts):
        for j in sorted(range(len(pts)), key=lambda k: math.dist(p, pts[k]))[1:4]:
            lines.add((min(i, j), max(i, j)))
    b += f'<g class="web"><g stroke="{c["fg"]}" stroke-width=".8" opacity=".2">' + "".join(
        f'<path d="M{pts[i][0]:.0f} {pts[i][1]:.0f}L{pts[j][0]:.0f} {pts[j][1]:.0f}"/>' for i, j in sorted(lines)) + "</g>"
    return b + f'<g fill="{c["fg"]}" opacity=".4">' + "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="1.6"/>' for x, y in pts) + "</g></g></g>" + (
        f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="{rx}" fill="none" stroke="{c["line"]}" stroke-opacity="{c["lo"]}"/>')


# ---------------------------------------------------------------- hero

LOOP = 19  # seconds. Everything on the laptop shares this clock, so the scenes stay in step.
SERVICES = (("api", "FastAPI, Node.js"), ("database", "PostgreSQL, MongoDB"), ("stream", "Kafka, Spark, Iceberg"))
KEYS = ("1234567890-=", "qwertyuiop[]", "asdfghjkl;'", "zxcvbnm,./")


def frames(name, *steps):
    """Keyframes written in seconds on the shared clock."""
    return (f"@keyframes {name}{{" + "".join(f"{t/LOOP*100:.2f}%{{{d}}}" for t, d in steps) + "}"
            f".{name}{{animation:{name} {LOOP}s linear infinite}}")


def show(name, start, end=LOOP, fade=.01):
    """Visible only between start and end."""
    steps = [(0, "opacity:0"), (start, "opacity:0"), (start + fade, "opacity:1")]
    if end < LOOP:
        steps += [(end, "opacity:1"), (end + .4, "opacity:0")]
    return frames(name, *steps, (LOOP, "opacity:0" if end < LOOP else "opacity:1"))


def typed(name, s, start, presses, speed=.09):
    """Reveals a command letter by letter and records when each key goes down."""
    for i, ch in enumerate(s):
        presses.setdefault(ch, []).append(start + i * speed)
    return frames(name, (0, "clip-path:inset(0 100% 0 0)"), (start, f"clip-path:inset(0 100% 0 0);animation-timing-function:steps({len(s)})"),
                  (start + len(s) * speed, "clip-path:inset(0 0 0 0)"), (LOOP, "clip-path:inset(0 0 0 0)"))


def keyboard(presses):
    """The deck in perspective. Keys light up as their letters are typed."""
    css, b = "", '<path d="M28 274H432L474 338H-14z" fill="#34343a"/><path d="M28 274H432L433.300 276H26.700z" fill="#0b0b0d"/>'
    edge = lambda y: 28 - 42 * (y - 274) / 64  # left edge of the deck at height y

    def key(u0, u1, y0, y1, ch):
        nonlocal css, b
        at = lambda u, y: f"{edge(y) + u * (460 - 2 * edge(y)):.1f} {y:.1f}"
        d = f"M{at(u0, y0)}L{at(u1, y0)}L{at(u1, y1)}L{at(u0, y1)}z"
        b += f'<path d="{d}" fill="#121215" stroke="#121215" stroke-width="1.5" stroke-linejoin="round"/>'
        if ch in presses:
            n = f"k{ord(ch)}"
            steps = [(0, "opacity:0")]
            for t in presses[ch]:
                steps += [(t - .01, "opacity:0"), (t, "opacity:1"), (t + .3, "opacity:0")]
            css += frames(n, *steps, (LOOP, "opacity:0"))
            b += f'<path class="{n}" d="{d}" fill="#fff" stroke="#fff" stroke-width="1.5" stroke-linejoin="round" opacity="0"/>'

    y = 280
    for r, row in enumerate(KEYS):
        h, pad = 7 + r * .6, .055 + r * .016
        step = (1 - 2 * pad) / len(row)
        for i, ch in enumerate(row):
            key(pad + i * step + .004, pad + (i + 1) * step - .004, y, y + h, ch)
        y += h + 2.6
    for u0, u1, ch in ((.075, .15, ""), (.16, .235, ""), (.245, .32, ""), (.33, .67, " "), (.68, .755, ""), (.765, .84, ""), (.85, .925, "")):
        key(u0, u1, y, y + 8.5, ch)
    return css, b + '<path d="M-14 338H474V341a9 9 0 0 1-9 9H-5a9 9 0 0 1-9-9z" fill="#d6d6da"/><path d="M190 338H270a6 6 0 0 1-6 5H196a6 6 0 0 1-6-5z" fill="#a2a2a9"/>'


def cluster():
    """The running system: node-2 is killed at 10.6 s, traffic moves to the others, and it returns at 15 s."""
    css = (frames("dead", (0, "opacity:1"), (10.6, "opacity:1"), (10.8, "opacity:0"), (15, "opacity:0"), (15.4, "opacity:1"), (LOOP, "opacity:1"))
           + frames("lost", (0, "opacity:0"), (10.6, "opacity:0"), (10.8, "opacity:1"), (15, "opacity:1"), (15.4, "opacity:0"), (LOOP, "opacity:0"))
           + frames("busy", (0, "opacity:0"), (10.8, "opacity:0"), (11.3, "opacity:1"), (15, "opacity:1"), (15.6, "opacity:0"), (LOOP, "opacity:0"))
           + ".flow{stroke-dasharray:0 13;animation:flow .7s linear infinite}@keyframes flow{to{stroke-dashoffset:-13}}")

    def link(d, cls="", heavy=False):
        line = f'<path class="flow" d="{d}" fill="none" stroke="#fff" stroke-width="{5.5 if heavy else 3.6}" stroke-linecap="round"/>'
        return f'<g class="{cls}"{" opacity=" + chr(34) + "0" + chr(34) if heavy else ""}>{line}</g>'

    def box(x, y, w, s, extra=""):
        return (f'<rect x="{x}" y="{y-14}" width="{w}" height="28" rx="8" fill="#26262b" stroke="#fff" stroke-opacity=".55"{extra}/>'
                f'<text class="m" x="{x+w/2}" y="{y+4.5}" font-size="12.5" fill="#fff" text-anchor="middle">{s}</text>')

    b = link("M56 132H100")
    for n, y in enumerate((82, 132, 182)):
        into, out = f"M150 132C178 132 164 {y} 194 {y}", f"M262 {y}C294 {y} 282 132 310 132"
        b += (link(into, "dead") + link(out, "dead")) if n == 1 else "".join(link(d) + link(d, "busy", True) for d in (into, out))
    b += '<circle cx="53" cy="132" r="5" fill="#fff"/>' + box(100, 132, 50, "api") + box(310, 132, 84, "database")
    b += box(194, 82, 68, "node-1") + box(194, 182, 68, "node-3") + f'<g class="dead">{box(194, 132, 68, "node-2")}</g>'
    b += ('<g class="lost" opacity="0"><rect x="194" y="118" width="68" height="28" rx="8" fill="#17171a" stroke="#8d8d95" stroke-dasharray="4 5"/>'
          '<path d="M222 126l12 12M234 126l-12 12" stroke="#fff" stroke-width="2.500" stroke-linecap="round"/></g>')
    return css, b


def laptop(x, y, scale):
    """A MacBook, 488 wide and 350 tall before scaling. It is black in both themes, like the portfolio's command bar."""
    presses, prompt = {}, lambda ty, cls="": f'<text class="m {cls}" x="54" y="{ty}" font-size="13" fill="#8d8d95" font-weight="700">~ $</text>'
    command = lambda s, ty, cls: f'<text class="m {cls}" x="86" y="{ty}" font-size="13" fill="#fff" font-weight="700">{s}</text>'
    css = (typed("t1", "whoami", .7, presses) + show("a1", 1.5) + show("a2", 2) + typed("t2", "./start backend", 2.4, presses)
           + show("a6", 5.2) + show("sa", 0, 7, .3) + show("sb", 7.5, 18.3, .5) + typed("t3", "kill node-2", 9.4, presses)
           + show("m0", 9.3, 14.5) + show("m1", 11.2, 14.5, .3) + show("m2", 15.3, 18.3, .3)
           + ".c{animation:c 1.1s steps(1) infinite}@keyframes c{50%{opacity:0}}"
           ".p{transform-box:fill-box;transform-origin:center;animation:p 2.4s ease-out infinite}@keyframes p{from{opacity:.9;transform:none}70%,to{opacity:0;transform:scale(3.4)}}")
    a = prompt(77) + command("whoami", 77, "t1")
    a += '<text class="m a1" x="54" y="104" font-size="13" fill="#e8e8ea">computer science student, backend engineer</text>'
    a += prompt(131, "a2") + command("./start backend", 131, "t2")
    for i, (s, note) in enumerate(SERVICES):
        ty = 158 + i * 27
        css += show(f"a{i+3}", 4 + i * .35)
        a += (f'<g class="a{i+3}"><circle class="p" cx="59" cy="{ty-4.5}" r="3.600" fill="none" stroke="#fff" opacity="0"/><circle cx="59" cy="{ty-4.5}" r="3.600" fill="#fff"/>'
              f'<text class="m" x="72" y="{ty}" font-size="13" fill="#fff">{s}</text><text class="m" x="152" y="{ty}" font-size="13" fill="#a9a9b2">{note}</text></g>')
    a += f'<g class="a6">{prompt(239)}<rect class="c" x="86" y="228" width="8" height="14" fill="#fff"/></g>'
    ccss, live = cluster()
    note = lambda s, cls: f'<text class="m {cls}" x="406" y="239" font-size="12.500" fill="#e8e8ea" text-anchor="end" opacity="0">{s}</text>'
    live += f'<g class="m0">{prompt(239)}{command("kill node-2", 239, "t3")}</g>' + note("still running", "m1") + note("node-2 is back", "m2")
    kcss, keys = keyboard(presses)
    b = (f'<g transform="translate({x} {y}) scale({scale})">'
         '<ellipse cx="230" cy="352" rx="250" ry="9" fill="#000" opacity=".22"/>'
         '<rect x="28" y="0" width="404" height="275" rx="15" fill="#0b0b0d" stroke="#8d8d95" stroke-width="1.500"/>'
         '<rect x="38" y="10" width="384" height="252" rx="7" fill="#17171a"/><path d="M250 10H415a7 7 0 0 1 7 7V200z" fill="#fff" opacity=".035"/>'
         '<rect x="204" y="10" width="52" height="10" rx="5" fill="#0b0b0d"/>')
    b += "".join(f'<circle cx="{56+i*16}" cy="33" r="4.600" fill="none" stroke="#8d8d95" stroke-width="1.400"/>' for i in range(3))
    b += f'<path d="M38 48H422" stroke="#fff" stroke-opacity=".12"/><g class="sa">{a}</g><g class="sb" opacity="0">{live}</g>{keys}</g>'
    return css + ccss + kcss, b


CSS_NAME = (
    ".ol{stroke-dasharray:1 1;animation:ol 1.5s ease-in-out var(--s) both}@keyframes ol{from{stroke-dashoffset:1;opacity:1}70%{stroke-dashoffset:0;opacity:1}to{stroke-dashoffset:0;opacity:0}}"
    ".fi{animation:fi .7s ease-out calc(var(--s) + .8s) backwards}@keyframes fi{from{opacity:0}}"
    ".sh{animation:sh 7s ease-in-out 3s infinite backwards}@keyframes sh{from{transform:translateX(-170px)}45%,to{transform:translateX(560px)}}"
)


def draw_name(c, x, y, size):
    """The name is drawn as an outline, fills in, then a soft band of light passes over it."""
    b, shape = "", ""
    for row, word in enumerate(("Sumukh", "Shandilya")):
        pen, base = 0, y + row * size * .985
        for i, ch in enumerate(word):
            adv, d = GLYPHS["display"][ch]
            place = f'transform="translate({x + pen * size / 1000:.1f} {base:.1f}) scale({size/1000:g})" d="{d}"'
            delay = f"--s:{(row * 3 + i) * .07:.2f}s"
            b += (f'<path class="fi" style="{delay}" {place} fill="{c["fg"]}"/>'
                  f'<path class="ol" style="{delay}" pathLength="1" {place} fill="none" stroke="{c["fg"]}" stroke-width="20" opacity="0"/>')
            shape += f"<path {place}/>"
            pen += adv - 20
    return (f'<defs><clipPath id="nm">{shape}</clipPath><linearGradient id="sg"><stop offset="0" stop-color="{c["dim"]}" stop-opacity="0"/>'
            f'<stop offset=".5" stop-color="{c["dim"]}"/><stop offset="1" stop-color="{c["dim"]}" stop-opacity="0"/></linearGradient></defs>'
            f'{b}<g clip-path="url(#nm)"><rect class="sh" x="0" y="{y-size:.0f}" width="150" height="{size*2.4:.0f}" fill="url(#sg)" transform="translate(-170)"/></g>')


LABEL = ("Sumukh Shandilya. Computer science student and backend engineer. CGPA 9.34, 550+ LeetCode problems, Research Associate. "
         "A MacBook starts a backend, loses one of its servers, and the backend keeps running.")
CHIPS = ("CGPA 9.34", "550+ LeetCode problems", "Research Associate")


def chips(c, x, y, limit, size, h):
    b, cx = "", x
    for s in CHIPS:
        if cx > x and cx + width(s, "bold", size) + 26 > limit:
            cx, y = x, y + h + 8
        p, w = pill(c, cx, y, s, size, h)
        b, cx = b + p, cx + w + 8
    return b


def hero_wide(c):
    css, mac = laptop(398, 42, .9)
    b = backdrop(c, 846, 414, (622, 190, 205)) + draw_name(c, 34, 130, 66)
    b += text(36, 239, "Computer science student", 19, c["fg"]) + text(36, 265, "and backend engineer", 19, c["fg"])
    return svg(846, 414, LABEL, b + chips(c, 36, 294, 350, 13.5, 29) + mac, CSS_BACK + CSS_NAME + css)


def hero_phone(c):
    css, mac = laptop(24, 384, .98)
    b = backdrop(c, 500, 752, (250, 570, 215)) + draw_name(c, 28, 100, 82)
    b += text(31, 230, "Computer science student", 23, c["fg"]) + text(31, 260, "and backend engineer", 23, c["fg"])
    return svg(500, 752, LABEL, b + chips(c, 31, 282, 490, 15.5, 33) + mac, CSS_BACK + CSS_NAME + css)


# ---------------------------------------------------------------- project cards (drawings fill a 416 x 124 band)

def fraud(c):
    """Payments stream past. The suspicious ones are ringed."""
    r, one = random.Random(11), ""
    for row in range(4):
        for col in range(18):
            x, y = 12 + col * 23 + r.randint(-4, 4), 24 + row * 25 + r.randint(-4, 4)
            if (row, col) in ((1, 5), (2, 12)):
                one += f'<circle cx="{x}" cy="{y}" r="6.5" fill="{c["fg"]}"/><circle class="a" cx="{x}" cy="{y}" r="14" fill="none" stroke="{c["fg"]}" stroke-width="2.5"/>'
            else:
                one += f'<circle cx="{x}" cy="{y}" r="3.2" fill="{c["dim"]}"/>'
    css = (".f{animation:f 15s linear infinite}@keyframes f{to{transform:translateX(414px)}}"
           ".a{transform-box:fill-box;transform-origin:center;animation:a 1.5s ease-in-out infinite}@keyframes a{50%{transform:scale(1.35);opacity:.25}}")
    return css, f'<g class="f">{one}<g transform="translate(-414)">{one}</g></g>'


def intern(c):
    """Students are matched to jobs, one after another."""
    ys, b = (28, 63, 98), ""
    curve = lambda i, j: f"M126 {ys[i]}C200 {ys[i]} 214 {ys[j]} 288 {ys[j]}"
    for i in range(3):
        for j in range(3):
            b += f'<path d="{curve(i, j)}" fill="none" stroke="{c["dim"]}" stroke-width="1.5" stroke-dasharray="3 6" opacity=".7"/>'
    for n, (i, j) in enumerate(((0, 1), (1, 2), (2, 0))):
        b += f'<path class="d" style="animation-delay:{n*.7}s" pathLength="1" d="{curve(i, j)}" fill="none" stroke="{c["fg"]}" stroke-width="3.5"/>'
    b += "".join(f'<circle cx="110" cy="{y-6}" r="6" fill="{c["fg"]}"/><path d="M98 {y+12}a12 11 0 0 1 24 0z" fill="{c["fg"]}"/>' for y in ys)
    for n, y in enumerate((ys[1], ys[2], ys[0])):
        b += (f'<g class="j" style="animation-delay:{n*.7}s"><rect x="288" y="{y-10}" width="30" height="21" rx="4" fill="{c["fg"]}"/>'
              f'<path d="M297 {y-10}v-5h12v5" fill="none" stroke="{c["fg"]}" stroke-width="3"/></g>')
    css = (".d{stroke-dasharray:1 1;animation:d 7s ease-in-out infinite backwards}@keyframes d{0%{stroke-dashoffset:1}14%,80%{stroke-dashoffset:0}94%,to{stroke-dashoffset:-1}}"
           ".j{transform-box:fill-box;transform-origin:center;animation:j 7s ease-in-out infinite backwards}@keyframes j{0%,11%{transform:none}16%{transform:scale(1.3)}22%,to{transform:none}}")
    return css, b


def crate(c):
    """Three containers share a machine. The one that passes its memory limit is stopped."""
    b = ""
    for n, x in enumerate((38, 158, 278)):
        b += (f'<g{" class=\"s\"" if n == 1 else ""}><rect x="{x}" y="14" width="100" height="96" rx="12" fill="{c["bg"]}" stroke="{c["fg"]}" stroke-width="3"/>'
              f'<rect class="{"abc"[n]}" x="{x+9}" y="23" width="82" height="78" rx="5" fill="{c["fg"]}"/>'
              f'<path d="M{x-8} 44h116" stroke="{c["bg"]}" stroke-width="7"/><path d="M{x-8} 44h116" stroke="{c["dim"]}" stroke-width="2.5" stroke-dasharray="6 5"/></g>')
    css = (".a,.b,.c{transform-box:fill-box;transform-origin:50% 100%}.a{transform:scaleY(.32);animation:a 4s ease-in-out infinite}.c{transform:scaleY(.5);animation:c 5s ease-in-out infinite}"
           "@keyframes a{50%{transform:scaleY(.48)}}@keyframes c{50%{transform:scaleY(.3)}}"
           ".b{transform:scaleY(.6);animation:b 6s linear infinite}@keyframes b{0%{transform:scaleY(.06);opacity:1}58%,66%{transform:scaleY(1);opacity:1}72%{transform:scaleY(1);opacity:0}73%,92%{transform:scaleY(.06);opacity:0}to{transform:scaleY(.06);opacity:1}}"
           ".s{animation:s 6s linear infinite}@keyframes s{0%,57%,67%,to{transform:none}59%,63%{transform:translateX(-4px)}61%,65%{transform:translateX(4px)}}")
    return css, b


def gig(c):
    """Rain keeps falling. The shield holds."""
    r, b = random.Random(3), ""
    for x in range(14, 440, 11):
        t = r.uniform(.8, 1.5)
        b += (f'<g transform="translate({x} {r.randint(0, 100)})"><path class="r" style="animation-duration:{t:.2f}s;animation-delay:-{r.uniform(0, 1.5):.2f}s" '
              f'd="M0 0l-4 16" stroke="{c["dim"]}" stroke-width="2.5" stroke-linecap="round"/></g>')
    b += (f'<g class="h"><path d="M208 11l42 15v32c0 29-19 47-42 55-23-8-42-26-42-55V26z" fill="{c["fg"]}" stroke="{c["bg"]}" stroke-width="8" paint-order="stroke"/>'
          f'<path class="b" d="M213 32l-22 32h17l-6 27 27-38h-18z" fill="{c["bg"]}"/></g>')
    css = (".r{animation:r 1s linear infinite}@keyframes r{from{transform:translate(29px,-116px)}to{transform:translate(-31px,124px)}}"
           ".h{transform-box:fill-box;transform-origin:center;animation:h 2.8s ease-in-out infinite}@keyframes h{50%{transform:scale(1.06)}}"
           ".b{animation:b 2.8s infinite}@keyframes b{0%,44%,52%,to{opacity:1}48%{opacity:.25}}")
    return css, b


def contain(c):
    """The infection spreads, the joining agent is ringed, and its links are cut."""
    n = [(84, 42), (128, 94), (146, 26), (208, 62), (270, 26), (288, 94), (334, 46)]
    b = ""
    for i, j in ((0, 1), (0, 2), (1, 2), (4, 6), (5, 6), (4, 5)):
        b += f'<path d="M{n[i][0]} {n[i][1]}L{n[j][0]} {n[j][1]}" stroke="{c["dim"]}" stroke-width="2"/>'
    for i, j in ((1, 3), (2, 3), (3, 4), (3, 5)):
        b += f'<path d="M{n[i][0]} {n[i][1]}L{n[j][0]} {n[j][1]}" stroke="{c["dim"]}" stroke-width="2" stroke-dasharray="3 6"/>'
        b += f'<path class="k" d="M{n[i][0]} {n[i][1]}L{n[j][0]} {n[j][1]}" stroke="{c["dim"]}" stroke-width="2" opacity="0"/>'
    for i, (x, y) in enumerate(n):
        b += f'<circle cx="{x}" cy="{y}" r="9.5" fill="{c["bg"]}" stroke="{c["fg"]}" stroke-width="2.5"/>'
        if i < 4:
            b += f'<circle class="i" style="animation-delay:{(0, .6, .6, 1.3)[i]}s" cx="{x}" cy="{y}" r="10" fill="{c["fg"]}"/>'
    css = (".i{transform-box:fill-box;transform-origin:center;animation:i 7s ease-out infinite backwards}@keyframes i{0%,4%{transform:scale(0)}10%,82%{transform:none}90%,to{transform:scale(0)}}"
           ".q{transform-box:fill-box;transform-origin:center;animation:q 7s ease-out infinite}@keyframes q{0%,30%{transform:scale(2.4);opacity:0}42%,86%{transform:none;opacity:1}94%,to{opacity:0}}"
           ".k{animation:k 7s infinite}@keyframes k{0%,38%{opacity:1}46%,90%{opacity:0}to{opacity:1}}")
    return css, b + f'<circle class="q" cx="208" cy="62" r="20" fill="none" stroke="{c["fg"]}" stroke-width="2.5"/>'


def pathsnap(c):
    """Scattered GPS points snap onto the road, then the route is drawn."""
    r = random.Random(8)
    b = "".join(f'<path d="{d}" stroke="{c["dim"]}" stroke-opacity=".28" stroke-width="11"/>' for d in ("M0 28H416", "M0 66H416", "M0 104H416", "M92 0V124", "M200 0V124", "M308 0V124"))
    b += f'<path class="w" pathLength="1" d="M30 104H92V66H200V28H308V66H388" fill="none" stroke="{c["fg"]}" stroke-width="4.5" stroke-linejoin="round" stroke-linecap="round"/>'
    pts = [(40, 104), (68, 104), (92, 84), (118, 66), (148, 66), (178, 66), (200, 44), (228, 28), (258, 28), (288, 28), (308, 48), (336, 66), (366, 66)]
    for x, y in pts:
        b += (f'<circle class="o" style="--x:{r.randint(-15, 15)}px;--y:{r.choice((-1, 1))*r.randint(9, 19)}px" cx="{x}" cy="{y}" r="4.2" fill="{c["bg"]}" stroke="{c["fg"]}" stroke-width="2"/>')
    css = (".o{animation:o 7s ease-in-out infinite}@keyframes o{0%,18%,to{transform:translate(var(--x),var(--y))}34%,86%{transform:none}}"
           ".w{stroke-dasharray:1 1;animation:w 7s ease-in-out infinite}@keyframes w{0%,30%{stroke-dashoffset:1}58%,86%{stroke-dashoffset:0}98%,to{stroke-dashoffset:-1}}")
    return css, b


def craft(c, w=416):
    """A branch leaves main, both sides move on, and a merge joins them again."""
    n = 2 if w > 500 else 1
    step, b, t = w / n, "", 0
    dot = lambda x, y, d: f'<circle class="n" style="animation-delay:{d:.1f}s" cx="{x:.0f}" cy="{y}" r="9.5" fill="{c["fg"]}" stroke="{c["bg"]}" stroke-width="4"/>'
    b += f'<path class="l" pathLength="1" d="M0 86H{w}" fill="none" stroke="{c["fg"]}" stroke-width="4"/>'
    for i in range(n):
        x, d = i * step, 2.4 * i / n
        b += (f'<path class="l" style="animation-delay:{d + .5:.1f}s" pathLength="1" d="M{x + 80:.0f} 86C{x + 112:.0f} 86 {x + 108:.0f} 34 {x + 144:.0f} 34H{x + step - 144:.0f}C{x + step - 108:.0f} 34 {x + step - 112:.0f} 86 {x + step - 80:.0f} 86" fill="none" stroke="{c["dim"]}" stroke-width="3.5"/>')
        b += dot(x + 80, 86, d + .2) + dot(x + step * .37, 34, d + .9) + dot(x + step * .5, 86, d + 1.1) + dot(x + step * .63, 34, d + 1.4)
        b += dot(x + step - 80, 86, d + 1.9) + f'<circle class="z" style="animation-delay:{d + 1.9:.1f}s" cx="{x + step - 80:.0f}" cy="86" r="18" fill="none" stroke="{c["fg"]}" stroke-width="2.5"/>'
    css = (".l{stroke-dasharray:1 1;animation:l 8s ease-in-out infinite backwards}@keyframes l{0%{stroke-dashoffset:1}28%,86%{stroke-dashoffset:0;opacity:1}94%,to{stroke-dashoffset:0;opacity:0}}"
           ".n{transform-box:fill-box;transform-origin:center;animation:n 8s ease-out infinite backwards}@keyframes n{0%{transform:scale(0)}5%{transform:scale(1.35)}9%,62%{transform:none;opacity:1}70%,to{transform:none;opacity:0}}"
           ".z{transform-box:fill-box;transform-origin:center;animation:z 8s ease-out infinite backwards}@keyframes z{0%{transform:scale(.4);opacity:0}8%,62%{transform:none;opacity:1}70%,to{opacity:0}}")
    return css, b


CARDS = [
    ("fraud", fraud, "Fraud Monitor", "Catches suspicious payments as they happen", "Spark, Kafka, Iceberg, HDFS"),
    ("interntrack", intern, "InternTrack", "Campus placements, from application to offer", "Next.js, PostgreSQL, MongoDB"),
    ("microcrate", crate, "MicroCrate", "A tiny Docker, built from raw system calls", "C, Linux kernel, cgroups"),
    ("gigkavach", gig, "GigKavach", "Income cover for gig workers in bad weather", "FastAPI, React, XGBoost"),
    ("containment", contain, "Agent Containment", "Stops one hacked AI agent infecting the rest", "Python, NetworkX, TLA+"),
    ("pathsnap", pathsnap, "PathSnap", "Turns messy GPS into the road really driven", "Python, map matching"),
    ("commitcraft", craft, "CommitCraft", "A working Git that can clone, merge and push", "C, zlib, OpenSSL, libcurl"),
]


def card(c, draw, title, line, tools, w=416):
    css, art = draw(c, w) if w != 416 else draw(c)
    b = (f'<defs><radialGradient id="g" gradientUnits="userSpaceOnUse" cx="{w-46}" cy="40" r="300"><stop offset="0" stop-color="{c["fg"]}" stop-opacity="{c["glow"]*.55:.2f}"/>'
         f'<stop offset="1" stop-color="{c["fg"]}" stop-opacity="0"/></radialGradient><clipPath id="k"><path d="M1.5 124V11a15 15 0 0 1 15-15H{w-16.5:.3f}a15 15 0 0 1 15 15V124z"/></clipPath></defs>'
         f'<rect x=".75" y=".75" width="{w-1.5}" height="242.5" rx="16" fill="{c["bg"]}"/><rect x=".75" y=".75" width="{w-1.5}" height="242.5" rx="16" fill="url(#g)" stroke="{c["line"]}" stroke-opacity="{c["lo"]}" stroke-width="1.5"/>'
         f'<g transform="translate(0 6)"><g clip-path="url(#k)">{art}</g></g>')
    b += text(20, 163, title, 25, c["fg"], "display") + text(20, 187, line, 15.5, c["mut"]) + pill(c, 19, 201, tools, 13, 27, pad=12)[0]
    return svg(w, 252, f"{title}: {line}. Built with {tools}.", b, css)


# ---------------------------------------------------------------- buttons, toolbox, sign-off

ICONS = {  # line icons from the portfolio, on a 24 x 24 grid
    "Portfolio": '<rect x="3" y="4.500" width="18" height="15" rx="3"/><path d="M3 9h18M6.500 6.800h.1M9.500 6.800h.1"/>',
    "LinkedIn": '<rect x="3" y="3" width="18" height="18" rx="4.600"/><path d="M8 11v5.500M8 7.900v.1M12 16.500V11M12 13.400a2.600 2.600 0 0 1 5.200 0v3.100"/>',
    "LeetCode": '<path d="M16.200 3.800 6.900 13.100a3 3 0 0 0 0 4.200l3.300 3.300a3 3 0 0 0 4.200 0l3.200-3.200"/><path d="M10.300 14.200H20"/>',
    "Codeforces": '<rect x="3" y="9.500" width="4.400" height="11" rx="1.400"/><rect x="9.800" y="3.500" width="4.400" height="17" rx="1.400"/><rect x="16.600" y="12.500" width="4.400" height="8" rx="1.400"/>',
}


def button(c, name):
    """A pill link with 5 px of clear space around it, so neighbours and wrapped rows never touch."""
    solid, w = name == "Portfolio", math.ceil(width(name, "bold", 16) + 60)
    ink = c["bg"] if solid else c["fg"]
    b = (f'<rect x=".75" y=".75" width="{w-1.5}" height="38.5" rx="19.25" fill="{c["fg"] if solid else c["bg"]}" stroke="{c["fg"] if solid else c["line"]}" stroke-opacity="{1 if solid else .35}" stroke-width="1.5"/>'
         f'<g transform="translate(15 10.500) scale(.8)" fill="none" stroke="{ink}" stroke-width="2.200" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</g>')
    return svg(w + 10, 50, name, f'<g transform="translate(5 5)">{b}{text(42, 25.6, name, 16, ink, "bold")}</g>')


TOOLS = [
    ("Backend", ("FastAPI", "Node.js", "Next.js", "REST APIs", "JWT", "Redis")),
    ("Data", ("PostgreSQL", "MongoDB", "pgvector", "Kafka", "Spark", "GraphFrames", "Iceberg", "HDFS")),
    ("Languages", ("Python", "C++", "C", "JavaScript", "SQL")),
    ("Tools", ("Git", "GitHub Actions", "Docker", "Azure", "GoogleTest", "scikit-learn", "XGBoost")),
]


def toolbox(c, w, phone):
    size, h, x0, y, b = (17, 36, 24, 34, "") if phone else (14.5, 32, 150, 26, "")
    for name, items in TOOLS:
        if phone:
            b += text(24, y + 16, name, 24, c["fg"], "display")
            y += 32
        else:
            b += text(28, y + 23, name, 20, c["fg"], "display")
        x = x0
        for s in items:
            pw = width(s, "bold", size) + 28
            if x + pw > w - 20:
                x, y = x0, y + h + 9
            b += f'<g class="u" style="animation-delay:-{(x * .9 + y * 2.3) % 40 / 10:.1f}s">' + pill(c, x, y, s, size, h, solid=True, pad=14)[0] + "</g>"
            x += pw + 9
        y += h + (30 if phone else 16)
    height = y + (0 if phone else 10)
    return svg(w, height, "Toolbox. " + " ".join(f"{n}: {', '.join(i)}." for n, i in TOOLS), backdrop(c, w, height, (w * .52, height * .5, 120), 9) + b,
               CSS_BACK + ".u{animation:u 4s ease-in-out infinite}@keyframes u{50%{transform:translateY(-5px)}}")


def signoff(c, w, phone):
    h, size = (330, 50) if phone else (230, 46)
    b = backdrop(c, w, h, (w * .55, h * .45, 130), 3)
    b += text(28, 28 + size, "Got a hard problem?", size, c["fg"], "display") + text(28, 30 + size * 2, "Send it over.", size, c["fg"], "display")
    x, y, bw, _ = SIGNATURE["box"]
    sw = 330 if phone else 390
    k = sw / bw
    ink, stroke = SIGNATURE["ink"], SIGNATURE["strokes"]
    b += f'<defs><clipPath id="i1"><path d="{ink[0]}"/></clipPath><clipPath id="i2"><path d="{ink[1]}"/></clipPath></defs>'
    b += (f'<g transform="translate({w-sw-24} {h-275*k-14:.0f}) scale({k:.4f}) translate({-x} {-y})" fill="none" stroke="{c["fg"]}" stroke-linecap="round" stroke-linejoin="round">'
          f'<g clip-path="url(#i1)"><path class="n n1" pathLength="1" stroke-width="26" d="{stroke[0]}"/><path class="n n2" pathLength="1" stroke-width="17" d="{stroke[1]}"/></g>'
          f'<g clip-path="url(#i2)"><path class="n n3" pathLength="1" stroke-width="26" d="{stroke[2]}"/></g><circle class="n4" cx="858.4" cy="232" r="7.6" fill="{c["fg"]}" stroke="none"/></g>')
    ease = "10s linear infinite"
    css = (f".n{{stroke-dasharray:1 1.1}}.n1{{animation:n1 {ease}}}.n2{{animation:n2 {ease}}}.n3{{animation:n3 {ease}}}.n4{{animation:n4 {ease}}}"
           "@keyframes n1{0%,3%{stroke-dashoffset:1.05;opacity:1}12%,92%{stroke-dashoffset:0;opacity:1}97%,to{stroke-dashoffset:0;opacity:0}}"
           "@keyframes n2{0%,12%{stroke-dashoffset:1.05;opacity:1}34%,92%{stroke-dashoffset:0;opacity:1}97%,to{stroke-dashoffset:0;opacity:0}}"
           "@keyframes n3{0%,37%{stroke-dashoffset:1.05;opacity:1}44%,92%{stroke-dashoffset:0;opacity:1}97%,to{stroke-dashoffset:0;opacity:0}}"
           "@keyframes n4{0%,45%{opacity:0}47%,92%{opacity:1}97%,to{opacity:0}}")
    return svg(w, h, "Got a hard problem? Send it over. Signed, Sumukh.", b, CSS_BACK + css)


if __name__ == "__main__":
    for mode, c in THEMES.items():
        for name, make in (("hero", None), ("toolbox", toolbox), ("signoff", signoff)):
            save(f"assets/{name}-{mode}.svg", make(c, 846, False) if make else hero_wide(c))
            save(f"assets/{name}-phone-{mode}.svg", make(c, 500, True) if make else hero_phone(c))
        for name in ICONS:
            save(f"assets/buttons/{name.lower()}-{mode}.svg", button(c, name))
        for key, draw, *rest in CARDS:
            save(f"assets/tiles/{key}-{mode}.svg", card(c, draw, *rest))
            if key == "commitcraft":  # the seventh card fills its own row on wide screens
                save(f"assets/tiles/{key}-wide-{mode}.svg", card(c, draw, *rest, w=846))
