"""Builds assets/containment.svg: an animated walk-through of structural containment.

Everything shown is computed, not drawn by hand: reachability, SCCs and the minimum
feedback vertex set come from NetworkX on the illustrative topology below.

    runtime trust graph -> R(a_c) -> SCCs of G[R] -> min feedback vertex set -> revoke
"""
import itertools
import math

import networkx as nx

from common import *

T = 18.0
DY = 22
NODES = {  # id: (x, y, label)
    "ac": (90, 250, "a_c"),
    "n1": (210, 140, "a1"), "n2": (210, 250, "a2"), "n3": (210, 360, "a3"),
    "n4": (335, 105, "a4"), "n5": (335, 215, "a5"), "n6": (335, 325, "a6"),
    "n7": (465, 360, "a7"), "n8": (465, 205, "a8"),
    "n9": (575, 285, "a9"), "n10": (590, 375, "a10"),
    "x1": (455, 75, "a11"), "x2": (590, 75, "a12"),
}
EDGES = [  # u -> v : u can influence v
    ("ac", "n1"), ("ac", "n2"), ("ac", "n3"),
    ("n1", "n4"), ("n4", "n5"), ("n5", "n1"),
    ("n2", "n5"), ("n2", "n6"), ("n6", "n2"), ("n3", "n6"),
    ("n5", "n8"), ("n8", "n9"), ("n9", "n8"),
    ("n6", "n7"), ("n7", "n10"), ("n9", "n10"),
    ("x2", "x1"), ("x1", "n4"),
]
SRC = "ac"
RAD = 15


def analyse():
    G = nx.DiGraph(EDGES)
    R = {SRC} | nx.descendants(G, SRC)
    GR = G.subgraph(R).copy()
    depth = nx.single_source_shortest_path_length(G, SRC)
    sccs = [c for c in nx.strongly_connected_components(GR) if len(c) > 1]
    best = None
    for k in range(0, len(R) + 1):
        cands = []
        for S in itertools.combinations(sorted(R), k):
            H = GR.copy()
            H.remove_nodes_from(S)
            if nx.is_directed_acyclic_graph(H):
                cands.append(S)
        if cands:  # tie-break: revoke the best-connected agents
            best = max(cands, key=lambda S: sum(GR.degree(n) for n in S))
            break
    return G, R, GR, depth, sccs, set(best)


def edge_geom(u, v, curved):
    x0, y0, _ = NODES[u]
    x1, y1, _ = NODES[v]
    y0 += DY
    y1 += DY
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    nx_, ny_ = -uy, ux
    k = 26 if curved else 0
    cx, cy = (x0 + x1) / 2 + nx_ * k, (y0 + y1) / 2 + ny_ * k
    # start/end on the node boundaries, along the tangent at each end
    t0x, t0y = (cx - x0), (cy - y0)
    n0 = math.hypot(t0x, t0y) or 1
    sx, sy = x0 + t0x / n0 * (RAD + 1), y0 + t0y / n0 * (RAD + 1)
    t1x, t1y = (x1 - cx), (y1 - cy)
    n1 = math.hypot(t1x, t1y) or 1
    ex, ey = x1 - t1x / n1 * (RAD + 3), y1 - t1y / n1 * (RAD + 3)
    # arrowhead (tip at ex,ey)
    hx, hy = t1x / n1, t1y / n1
    bx, by = ex - hx * 9, ey - hy * 9
    px, py = -hy * 4.5, hx * 4.5
    head_pts = f"{ex:.1f},{ey:.1f} {bx + px:.1f},{by + py:.1f} {bx - px:.1f},{by - py:.1f}"
    return f"M {sx:.1f} {sy:.1f} Q {cx:.1f} {cy:.1f} {bx:.1f} {by:.1f}", head_pts


def build():
    G, R, GR, depth, sccs, fvs = analyse()
    scc_nodes = set().union(*sccs) if sccs else set()
    node_scc = {n: i for i, c in enumerate(sccs) for n in c}

    # ---- timeline (seconds) -------------------------------------------------
    t_comp, t_scc, t_fvs, t_rev = 1.5, 7.0, 9.5, 12.0
    t_reset, t_end_reset = 16.4, 17.3
    infect = {SRC: t_comp + 0.2}
    for n in R - {SRC}:
        infect[n] = 3.0 + 0.9 * (depth[n] - 1)

    out = [head(1000, 450, "Animation: a compromised agent, the cycles it can reach, and the feedback vertex set that is revoked to contain it")]
    out.append(stars(1000, 450, 45, seed=11))
    out.append(text(28, 36, "CONTAINMENT", 11, extra='letter-spacing="3"'))
    out.append(text(28, 62, "Cut the cycles, contain the compromise", 18, weight=700))

    # ---- edges ----------------------------------------------------------------
    pairs = set(EDGES)
    for u, v in EDGES:
        path_d, head_pts = edge_geom(u, v, (v, u) in pairs)
        in_r = u in R and v in R
        incident = u in fvs or v in fvs
        same_scc = u in node_scc and v in node_scc and node_scc[u] == node_scc[v]
        ev_s, ev_f, ev_o = [], [], []
        if in_r:
            ev_s.append((infect[u] + 0.25, RED))
            ev_f.append((infect[u] + 0.25, RED))
            if same_scc:
                ev_s.append((t_scc, ACCENT)); ev_f.append((t_scc, ACCENT))
            if incident:
                ev_o.append((t_rev, 0.1))
            else:
                ev_s.append((t_rev, ACCENT)); ev_f.append((t_rev, ACCENT))
        ev_s.append((t_reset, GREY)); ev_f.append((t_reset, GREY)); ev_o.append((t_reset, 1))
        # keep resets from colliding with earlier events
        def build_pts(init, events, reset_val):
            pts = step(init, events[:-1] if events and events[-1][0] == t_reset else events)
            last_v = pts[-1][1]
            pts += [(t_reset, last_v), (t_end_reset, reset_val)]
            return pts
        sp = build_pts(GREY, ev_s, GREY)
        fp = build_pts(GREY, ev_f, GREY)
        op = build_pts(1, ev_o, 1)
        out.append(
            f'<g opacity="1">{kf("opacity", op, T)}'
            f'<path d="{path_d}" fill="none" stroke="{GREY}" stroke-width="1.5">{kf("stroke", sp, T)}</path>'
            f'<polygon points="{head_pts}" fill="{GREY}">{kf("fill", fp, T)}</polygon></g>'
        )

    # ---- nodes ----------------------------------------------------------------
    for nid, (x, y, lab) in NODES.items():
        y += DY
        in_r = nid in R
        is_fvs = nid in fvs
        ev_stroke, ev_fill, ev_label, ev_op = [], [], [], []
        init_stroke, init_fill, init_label = WHITE, BLACK, WHITE
        if nid == SRC:
            ev_stroke.append((t_comp, RED)); ev_fill.append((t_comp, RED)); ev_label.append((t_comp, BLACK))
        elif in_r:
            ev_stroke.append((infect[nid], RED)); ev_fill.append((infect[nid], "#2B0A0A"))
        if is_fvs:
            ev_stroke.append((t_fvs, ACCENT)); ev_fill.append((t_fvs, ACCENT)); ev_label.append((t_fvs, BLACK))
            ev_op.append((t_rev, 0.15))
        elif in_r:
            ev_stroke.append((t_rev, ACCENT)); ev_fill.append((t_rev, BLACK))
            if nid == SRC:
                ev_label.append((t_rev, WHITE))

        def seq(init, events):
            pts = step(init, events)
            pts += [(t_reset, pts[-1][1]), (t_end_reset, init)]
            return pts

        out.append(
            f'<g opacity="1">{kf("opacity", seq(1, ev_op), T)}'
            f'<circle cx="{x}" cy="{y}" r="{RAD}" fill="{init_fill}" stroke="{init_stroke}" stroke-width="2">'
            f'{kf("fill", seq(init_fill, ev_fill), T)}{kf("stroke", seq(init_stroke, ev_stroke), T)}</circle>'
            f'<text x="{x}" y="{y + 3.5}" font-size="10" fill="{init_label}" text-anchor="middle" font-weight="700">'
            f'{esc(lab)}{kf("fill", seq(init_label, ev_label), T)}</text></g>'
        )
        # SCC halo
        if nid in scc_nodes:
            ring_pts = [(0, 0), (t_scc, 0), (t_scc + 0.4, 1), (t_rev, 1), (t_rev + 0.4, 0), (T, 0)]
            out.append(
                f'<circle cx="{x}" cy="{y}" r="{RAD + 8}" fill="none" stroke="{ACCENT}" stroke-width="1.5" stroke-dasharray="3 4" opacity="0">'
                f'{kf("opacity", ring_pts, T)}</circle>'
            )
    # compromise shockwave on a_c
    ax, ay, _ = NODES[SRC]
    ay += DY
    out.append(
        f'<circle cx="{ax}" cy="{ay}" r="{RAD}" fill="none" stroke="{RED}" stroke-width="2" opacity="0">'
        f'{kf("r", [(0, RAD), (t_comp, RAD), (t_comp + 1.3, RAD + 26), (T, RAD + 26)], T)}'
        f'{kf("opacity", [(0, 0), (t_comp - 0.01, 0), (t_comp, 0.9), (t_comp + 1.3, 0), (T, 0)], T)}</circle>'
    )
    # FVS pulse
    for nid in fvs:
        x, y, _ = NODES[nid]
        y += DY
        out.append(
            f'<circle cx="{x}" cy="{y}" r="{RAD}" fill="none" stroke="{ACCENT}" stroke-width="2" opacity="0">'
            f'{kf("r", [(0, RAD), (t_fvs, RAD), (t_fvs + 1.2, RAD + 20), (T, RAD + 20)], T)}'
            f'{kf("opacity", [(0, 0), (t_fvs - 0.01, 0), (t_fvs, 0.9), (t_fvs + 1.2, 0), (T, 0)], T)}</circle>'
        )

    # ---- step list (right) -----------------------------------------------------
    k = len(fvs)
    steps = [
        ("01", "runtime trust graph G", 0.0, t_comp),
        ("02", "agent a_c is compromised", t_comp, 3.0),
        ("03", f"reach: R(a_c) = {len(R)} agents", 3.0, t_scc),
        ("04", f"cycles: {len(sccs)} SCCs in G[R]", t_scc, t_fvs),
        ("05", f"min feedback vertex set: {k}", t_fvs, t_rev),
        ("06", f"revoke {k}: G[R] is acyclic", t_rev, t_reset),
    ]
    px = 690
    for i, (num, label, a, b) in enumerate(steps):
        y = 118 + 38 * i
        pts = [(0, 0.3 if a > 0 else 1), (max(a - 0.01, 0), 0.3 if a > 0 else 1)]
        if a > 0:
            pts += [(a + 0.3, 1)]
        pts += [(b, 1), (b + 0.3, 0.7), (t_reset, 0.7), (t_end_reset, 0.3 if a > 0 else 1), (T, 0.3 if a > 0 else 1)]
        out.append(f'<g opacity="{0.3 if a > 0 else 1}">{kf("opacity", pts, T)}'
                   f'{text(px, y, num, 12, ACCENT, weight=700)}{text(px + 30, y, label, 13)}</g>')
        dot_pts = [(0, 1 if a == 0 else 0), (max(a - 0.01, 0), 1 if a == 0 else 0), (a + 0.3, 1), (b, 1), (b + 0.3, 0), (t_reset, 0), (t_end_reset, 1 if a == 0 else 0), (T, 1 if a == 0 else 0)]
        out.append(f'<circle cx="{px - 14}" cy="{y - 4}" r="3.5" fill="{ACCENT}" opacity="0">{kf("opacity", dot_pts, T)}</circle>')

    out.append(f'<line x1="{px - 20}" y1="{118 + 38 * 6 - 8}" x2="972" y2="{118 + 38 * 6 - 8}" stroke="{ACCENT}" stroke-width="0.6" stroke-dasharray="1 4"/>')
    out.append(text(px, 118 + 38 * 6 + 20, "min revocation budget", 11, extra='letter-spacing="1.5"'))
    out.append(text(px, 118 + 38 * 6 + 46, f"τ_FVS( G[R(a_c)] ) = {k}", 20, ACCENT, weight=700))
    out.append(text(28, 438, f"Illustrative {len(NODES)}-agent topology, computed with NetworkX (scripts/build_containment.py). u → v means u can influence v.", 10.5))
    out.append("</svg>")
    svg = "".join(out)
    info = {"R": sorted(R), "sccs": [sorted(c) for c in sccs], "fvs": sorted(fvs), "depth_max": max(depth.values())}
    return svg, info


if __name__ == "__main__":
    svg, info = build()
    print(info)
    save("assets/containment.svg", svg)
