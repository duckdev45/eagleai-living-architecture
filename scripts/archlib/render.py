"""SVG renderer: deterministic layered layout + orthogonal edge routing.

All colours come from the component's DERIVED class (model.classify), never from view data.
Output must be byte-stable for identical input (no timestamps, no randomness).
"""
import html
import math

NW, NH = 212, 88
PITCH = 272
GAP = PITCH - NW
MARGIN, GPX, GTOP, GBOT = 24, 40, 40, 22
HEADER = 104
MIN_W = 980

COLORS = {
    "live-verified": ("#34d399", "rgba(6,78,59,0.45)"),
    "live-unverified": ("#fbbf24", "rgba(120,53,15,0.40)"),
    "lab-verified": ("#22d3ee", "rgba(8,51,68,0.50)"),
    "built-unverified": ("#a78bfa", "rgba(76,29,149,0.38)"),
    "unknown": ("#94a3b8", "url(#hatch)"),
    "external": ("#64748b", "rgba(30,41,59,0.55)"),
    "failed": ("#fb7185", "rgba(136,19,55,0.45)"),
    "approved": ("#60a5fa", "rgba(30,58,138,0.25)"),
    "proposed": ("#e879f9", "rgba(112,26,117,0.18)"),
    "removed": ("#fb7185", "rgba(136,19,55,0.20)"),
}
DASHED_CLASSES = ("approved", "proposed", "removed")
LIFE_TAG = {"EXPERIMENTAL": "EXP", "CANDIDATE": "CAND", "ACTIVE": "ACTIVE", "FROZEN": "FROZEN",
            "DEPRECATED": "DEPR", "PROPOSED": "PROP", "APPROVED": "APPR", "REMOVED": "REMOVED", "UNKNOWN": "?"}
STEP_LABEL = {"tool": "工具", "gate": "閘門", "human": "人工核准", "failure": "失敗處理",
              "state": "狀態", "data": "資料", "event": "事件"}
PIP_I = {"IMPLEMENTED": "full", "PARTIAL": "half", "NOT_STARTED": "none", "UNKNOWN": "unk", "NOT_APPLICABLE": "na"}
PIP_V = {"VERIFIED": "full", "PARTIAL": "half", "UNVERIFIED": "none", "FAILED": "fail", "UNKNOWN": "unk", "NOT_APPLICABLE": "na"}
PIP_D = {"DEPLOYED": "full", "LAB_ONLY": "half", "MIXED": "half", "NOT_DEPLOYED": "none", "UNKNOWN": "unk", "NOT_APPLICABLE": "na"}
FONT = "'PingFang TC','Noto Sans TC','Microsoft JhengHei','Helvetica Neue',Arial,sans-serif"

CSS = """
.bg{fill:#0b1020}.grp{fill:rgba(30,41,59,0.30);stroke:#334155;stroke-width:1}
.gt{fill:#cbd5e1;font-size:12px;font-weight:600}.gtbg{fill:#0b1020}
.nm{fill:#f1f5f9;font-size:13.5px;font-weight:700}.sm{fill:#a8b3c7;font-size:10.5px}
.pl{fill:#94a3b8;font-size:8.5px}.tag{fill:#cbd5e1;font-size:8.5px;font-weight:700}
.h1{fill:#f8fafc;font-size:23px;font-weight:700}.h2{fill:#94a3b8;font-size:12px}.h3{fill:#64748b;font-size:11px}
.chip{font-size:11px;font-weight:700}.lg{fill:#94a3b8;font-size:10.5px}.el{fill:#cbd5e1;font-size:11px}
.bd{fill:#0b1020;stroke:#e2e8f0;stroke-width:1.2}.bn{fill:#e2e8f0;font-size:10px;font-weight:700}
.ln{fill:none}
.edge{transition:opacity .15s}
svg[data-hl] .edge{opacity:.4}svg[data-hl] .edge.hi{opacity:1;stroke-width:3}svg[data-hl] .edge.lo{opacity:.07}
svg[data-hl] .node{cursor:pointer}svg[data-hl="hover"] .bdg{display:none}svg[data-hl="hover"] .bdg.hi{display:inline}
"""


# Display-only aliases for stable IDs that carry an internal label. The model keeps the ID (records are never renamed);
# pages show the alias. DOM ids / link anchors are derived separately or pass through here on both sides, so links hold.
PUBLIC_ALIAS = (("infra.nas218", "infra.nas"), ("EV-NATT-1214", "EV-PM-1214"))


def display_text(s):
    """Apply the public name before line wrapping, keeping model IDs and source paths intact."""
    s = str(s).replace("福寶 RAG（Fu-bot）", "fubot RAG").replace("福寶", "fubot")
    for a, b in PUBLIC_ALIAS:
        s = s.replace(a, b)
    return s


def esc(s):
    return html.escape(display_text(s), quote=True)


def _tw(ch):
    return 1.0 if ord(ch) > 0x2E7F else 0.55


def text_width(s, size):
    return math.fsum(_tw(c) for c in s) * size  # fsum: identical on every Python (3.12+ changed float sum)


def wrap(text, max_px, size, max_lines):
    """Greedy wrap: CJK break anywhere, latin on spaces; hard-truncate with an ellipsis."""
    tokens, cur = [], ""
    for ch in display_text(text):
        if ord(ch) > 0x2E7F or ch == " ":
            if cur:
                tokens.append(cur)
                cur = ""
            tokens.append(ch)
        else:
            cur += ch
    if cur:
        tokens.append(cur)
    lines, line = [], ""
    for t in tokens:
        if text_width(line + t, size) <= max_px or not line:
            line += t
        else:
            lines.append(line.rstrip())
            line = t.lstrip()
    if line.strip():
        lines.append(line.rstrip())
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        last = lines[-1]
        while last and text_width(last + "…", size) > max_px:
            last = last[:-1]
        lines[-1] = last + "…"
    out = []
    for ln in lines:  # a single over-long token: hard cut
        if text_width(ln, size) > max_px:
            while ln and text_width(ln + "…", size) > max_px:
                ln = ln[:-1]
            ln += "…"
        out.append(ln)
    return out


def _pip(cx, cy, state, letter, color):
    r = 4.6
    s = ['<circle cx="%.1f" cy="%.1f" r="%s" fill="none" stroke="%s" stroke-width="1.2"/>' % (cx, cy, r, color)]
    if state == "full":
        s.append('<circle cx="%.1f" cy="%.1f" r="%s" fill="%s"/>' % (cx, cy, r, color))
    elif state == "half":
        s.append('<path d="M%.1f %.1f A%s %s 0 0 1 %.1f %.1f Z" fill="%s"/>' % (cx, cy - r, r, r, cx, cy + r, color))
    elif state == "unk":
        s.append('<text x="%.1f" y="%.1f" text-anchor="middle" font-size="8" fill="%s" font-weight="700">?</text>' % (cx, cy + 2.8, color))
    elif state == "fail":
        s.append('<path d="M%.1f %.1f l5.2 5.2 M%.1f %.1f l-5.2 5.2" stroke="#fb7185" stroke-width="1.6" transform="translate(-2.6,-2.6)"/>' % (cx, cy, cx, cy))
    elif state == "na":
        s.append('<path d="M%.1f %.1f h5" stroke="%s" stroke-width="1.2" transform="translate(-2.5,0)"/>' % (cx, cy, color))
    s.append('<text class="pl" x="%.1f" y="%.1f">%s</text>' % (cx + 7.5, cy + 3, letter))
    return "".join(s)


def _rounded(points, r=6):
    """Polyline -> SVG path with rounded corners."""
    pts = []
    for p in points:  # drop duplicate consecutive points
        if not pts or (abs(pts[-1][0] - p[0]) > 0.01 or abs(pts[-1][1] - p[1]) > 0.01):
            pts.append(p)
    if len(pts) < 2:
        return ""
    d = "M%.1f %.1f" % pts[0]
    for i in range(1, len(pts) - 1):
        (x0, y0), (x1, y1), (x2, y2) = pts[i - 1], pts[i], pts[i + 1]
        l1 = abs(x1 - x0) + abs(y1 - y0)
        l2 = abs(x2 - x1) + abs(y2 - y1)
        rr = min(r, l1 / 2.0, l2 / 2.0)
        ax = x1 - (x1 - x0) / l1 * rr if l1 else x1
        ay = y1 - (y1 - y0) / l1 * rr if l1 else y1
        bx = x1 + (x2 - x1) / l2 * rr if l2 else x1
        by = y1 + (y2 - y1) / l2 * rr if l2 else y1
        d += " L%.1f %.1f Q%.1f %.1f %.1f %.1f" % (ax, ay, x1, y1, bx, by)
    d += " L%.1f %.1f" % pts[-1]
    return d


def layout(res, header=HEADER):
    """Compute node boxes, gutters and routed edge polylines. Returns a dict."""
    groups = [g for g in res["groups"] if g["nodes"]]
    R = len(groups)
    cols = max([n["col"] for g in groups for n in g["nodes"]] + [2]) + 1
    width = max(MIN_W, 2 * MARGIN + 2 * GPX + (cols - 1) * PITCH + NW)
    colx = lambda c: MARGIN + GPX + c * PITCH
    chx = lambda i: (colx(i) + NW + GAP / 2.0) if i >= 0 else colx(0) - GAP / 2.0
    row_of, pos = {}, {}
    for ri, g in enumerate(groups):
        for n in g["nodes"]:
            row_of[n["key"]] = ri
    edges = [e for e in res["edges"] if e["src"] in row_of and e["dst"] in row_of]
    nodes = {n["key"]: n for g in groups for n in g["nodes"]}

    # ---- pass 1: route plan + ports ------------------------------------------------
    plans, ports = [], {}
    for i, e in enumerate(edges):
        a, b = nodes[e["src"]], nodes[e["dst"]]
        ra, rb, ca, cb = row_of[a["key"]], row_of[b["key"]], a["col"], b["col"]
        p = {"i": i, "ra": ra, "rb": rb, "ca": ca, "cb": cb}
        if ra == rb and abs(ca - cb) == 1:
            p["type"] = "side"
            p["sa"], p["sb"] = ("R", "L") if cb > ca else ("L", "R")
        elif ra == rb:
            p["type"], p["sa"], p["sb"] = "far", "B", "B"
            p["g1"] = p["g2"] = ra + 1
        elif ra < rb:
            p["type"], p["sa"], p["sb"] = "down", "B", "T"
            p["g1"], p["g2"] = ra + 1, rb
        else:
            p["type"], p["sa"], p["sb"] = "up", "T", "B"
            p["g1"], p["g2"] = ra, rb + 1
        if p["type"] in ("down", "up") and abs(ra - rb) > 1:
            p["ch"] = (cb - 1) if cb >= ca else cb
        plans.append(p)
        ports.setdefault((a["key"], p["sa"]), []).append((i, "a", colx(cb), rb))
        ports.setdefault((b["key"], p["sb"]), []).append((i, "b", colx(ca), ra))
    port_pos = {}
    for (key, side), lst in ports.items():
        n = nodes[key]
        if side in ("T", "B"):
            lst.sort(key=lambda t: (t[2], t[0]))
        else:
            lst.sort(key=lambda t: (t[3], t[0]))
        k = len(lst)
        for j, t in enumerate(lst):
            port_pos[(t[0], t[1])] = (j + 1.0) / (k + 1.0)

    def port_xy(i, role, node, side, tops):
        f = port_pos[(i, role)]
        x0 = colx(node["col"])
        y0 = tops[row_of[node["key"]]] + GTOP
        if side == "T":
            return (x0 + NW * f, y0)
        if side == "B":
            return (x0 + NW * f, y0 + NH)
        if side == "L":
            return (x0, y0 + NH * f)
        return (x0 + NW, y0 + NH * f)

    # ---- lanes per gutter -----------------------------------------------------------
    # horizontal segments need x extents -> use provisional geometry with dummy tops
    dummy_tops = [0] * R
    segs = {}  # gutter -> list[(x1,x2,i,seg)]
    for p in plans:
        a, b = nodes[edges[p["i"]]["src"]], nodes[edges[p["i"]]["dst"]]
        if p["type"] == "side":
            continue
        xa = port_xy(p["i"], "a", a, p["sa"], dummy_tops)[0]
        xb = port_xy(p["i"], "b", b, p["sb"], dummy_tops)[0]
        if "ch" in p:
            xc = chx(p["ch"])
            segs.setdefault(p["g1"], []).append((min(xa, xc), max(xa, xc), p["i"], 1))
            segs.setdefault(p["g2"], []).append((min(xb, xc), max(xb, xc), p["i"], 2))
        else:
            segs.setdefault(p["g1"], []).append((min(xa, xb), max(xa, xb), p["i"], 1))
    lane, nlanes = {}, {}
    for g, lst in segs.items():
        lst.sort(key=lambda t: (t[0], t[1], t[2]))
        ends = []
        for x1, x2, i, sg in lst:
            for li, en in enumerate(ends):
                if en < x1 - 8:
                    ends[li] = x2
                    lane[(i, sg)] = li
                    break
            else:
                ends.append(x2)
                lane[(i, sg)] = len(ends) - 1
        nlanes[g] = len(ends)
    gh = []
    for g in range(R + 1):
        n = nlanes.get(g, 0)
        gh.append(0 if g == 0 else (26 if n == 0 else 30 + 12 * n))
    GH = GTOP + NH + GBOT
    tops, y = [], header + 8
    bottoms = []
    for ri in range(R):
        y += gh[ri]
        tops.append(y)
        y += GH
        bottoms.append(y)
    y += gh[R]
    body_bottom = y
    gut_top = lambda g: (header + 8 if g == 0 else bottoms[g - 1])

    # ---- pass 2: coordinates ---------------------------------------------------------
    used_ch = {}
    routes = []
    for p in plans:
        i = p["i"]
        a, b = nodes[edges[i]["src"]], nodes[edges[i]["dst"]]
        pa = port_xy(i, "a", a, p["sa"], tops)
        pb = port_xy(i, "b", b, p["sb"], tops)
        if p["type"] == "side":
            ym = (pa[1] + pb[1]) / 2.0
            pts = [pa, (pa[0], pa[1]), (pb[0], pb[1])] if abs(pa[1] - pb[1]) < 0.5 else [pa, ((pa[0] + pb[0]) / 2.0, pa[1]), ((pa[0] + pb[0]) / 2.0, pb[1]), pb]
            badge = ((pa[0] + pb[0]) / 2.0, pa[1] - 0.0 if abs(pa[1] - pb[1]) < 0.5 else pa[1])
        elif "ch" in p:
            k = used_ch.get(p["ch"], 0)
            used_ch[p["ch"]] = k + 1
            xc = chx(p["ch"]) + ((k % 5) - 2) * 5
            y1 = gut_top(p["g1"]) + 14 + lane[(i, 1)] * 12
            y2 = gut_top(p["g2"]) + 14 + lane[(i, 2)] * 12
            pts = [pa, (pa[0], y1), (xc, y1), (xc, y2), (pb[0], y2), pb]
            badge = None
        else:
            y1 = gut_top(p["g1"]) + 14 + lane[(i, 1)] * 12
            pts = [pa, (pa[0], y1), (pb[0], y1), pb]
            badge = None
        if badge is None:
            dy = 12 if p["sa"] == "B" else -12
            badge = (pa[0], pa[1] + dy)
        routes.append({"pts": pts, "badge": badge})
    return {"groups": groups, "nodes": nodes, "edges": edges, "routes": routes, "tops": tops,
            "bottoms": bottoms, "width": width, "body_bottom": body_bottom, "colx": colx}


def nid(uid, key):
    return "%s-n-%s" % (uid, esc(key.replace(":", "-").replace(".", "-")))


def _node_svg(n, x, y, uid, link_href):
    stroke, fill = COLORS[n["cls"]]
    dashed = n["cls"] in DASHED_CLASSES
    tip = "%s\n%s\nimplementation=%s  verification=%s  deployment=%s  lifecycle=%s" % (
        n["comp"], n["label"], n["impl"], n["ver"], n["dep"], n["life"])
    s = ['<g class="node" id="%s">' % nid(uid, n["key"]), "<title>%s</title>" % esc(tip)]
    if link_href:
        s.append('<a href="%s">' % esc(link_href))
    opacity = ' opacity="0.6"' if n["life"] == "DEPRECATED" else ""
    s.append('<g%s>' % opacity)
    s.append('<rect x="%d" y="%d" width="%d" height="%d" rx="12" fill="#0f172a"/>' % (x, y, NW, NH))
    s.append('<rect x="%d" y="%d" width="%d" height="%d" rx="12" fill="%s" stroke="%s" stroke-width="%s"%s/>' % (
        x, y, NW, NH, fill, stroke, "1.6", ' stroke-dasharray="7 5"' if dashed else ""))
    name = wrap(n["label"], NW - 24, 13.5, 1)[0]
    s.append('<text class="nm" x="%d" y="%d">%s</text>' % (x + 12, y + 22, esc(name)))
    for k, ln in enumerate(wrap(n["summary"], NW - 24, 10.5, 2)):
        s.append('<text class="sm" x="%d" y="%d">%s</text>' % (x + 12, y + 39 + k * 13, esc(ln)))
    py = y + NH - 13
    s.append(_pip(x + 17, py, PIP_I.get(n["impl"], "unk"), "I", stroke))
    s.append(_pip(x + 52, py, PIP_V.get(n["ver"], "unk"), "V", stroke))
    s.append(_pip(x + 87, py, PIP_D.get(n["dep"], "unk"), "D", stroke))
    tag = STEP_LABEL.get(n["step_kind"]) if n.get("step_kind") else LIFE_TAG.get(n["life"], n["life"])
    if tag:
        s.append('<text class="tag" x="%d" y="%d" text-anchor="end">%s</text>' % (x + NW - 11, py + 3, esc(tag)))
    s.append("</g>")
    if n.get("badge"):
        col = {"+": "#34d399", "~": "#fbbf24", "-": "#fb7185"}.get(n["badge"], "#e2e8f0")
        s.append('<circle cx="%d" cy="%d" r="10" fill="#0b1020" stroke="%s" stroke-width="1.6"/>'
                 '<text x="%d" y="%d" text-anchor="middle" font-size="14" font-weight="700" fill="%s">%s</text>' % (
                     x + NW - 4, y + 4, col, x + NW - 4, y + 9, col, esc({"-": "−"}.get(n["badge"], n["badge"]))))
    if link_href:
        s.append("</a>")
    s.append("</g>")
    return "".join(s)


def _edge_style(e):
    if e["ekind"] == "failure":
        color = "#fb7185"
    elif e["ekind"] == "approval":
        color = "#38bdf8"
    elif e["status"] == "APPROVED":
        color = "#60a5fa"
    elif e["status"] == "PROPOSED":
        color = "#e879f9"
    else:
        color = "#94a3b8"
    dashed = e["status"] != "CURRENT"
    mid = {"#fb7185": "f", "#38bdf8": "a", "#60a5fa": "p", "#e879f9": "q", "#94a3b8": "c"}[color]
    return color, dashed, mid


def render_svg(res, ctx):
    """ctx: meta, commits[str], link_fn(view_id)->href|None, uid, title_extra"""
    v = res["view"]
    compact = bool(ctx.get("compact"))
    L = layout(res, 16 if compact else HEADER)
    W = L["width"]
    uid = ctx["uid"]
    hl = ctx.get("badges", "all")
    present = []
    for g in L["groups"]:
        for n in g["nodes"]:
            if n["cls"] not in present:
                present.append(n["cls"])
    ed = L["edges"]
    H = "@@H@@"
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d @@H@@" width="%d" height="@@H@@" font-family="%s" role="img" aria-label="%s"%s>' % (
        W, W, FONT, esc(v["title"]), (' data-hl="%s"' % hl) if compact else "")]
    out.append("<style>%s</style>" % CSS)
    out.append('<defs><pattern id="hatch" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
               '<rect width="7" height="7" fill="rgba(51,65,85,0.35)"/><line x1="0" y1="0" x2="0" y2="7" stroke="#475569" stroke-width="2"/></pattern>')
    for key, col in (("c", "#94a3b8"), ("p", "#60a5fa"), ("q", "#e879f9"), ("f", "#fb7185"), ("a", "#38bdf8")):
        out.append('<marker id="%s-ah-%s" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
                   '<path d="M0 0 L10 5 L0 10 z" fill="%s"/></marker>' % (uid, key, col))
    out.append("</defs>")
    out.append('<rect class="bg" width="%d" height="@@H@@"/>' % W)
    # header
    state = v["state"]
    chip_col = {"CURRENT": "#22d3ee", "TARGET": "#e879f9", "CHANGE": "#fbbf24"}[state]
    if not compact:
        out.append('<text class="h1" x="%d" y="40">%s</text>' % (MARGIN, esc(v["title"])))
        for k, ln in enumerate(wrap(v["summary"], W - 2 * MARGIN - 220, 12, 2)):
            out.append('<text class="h2" x="%d" y="%d">%s</text>' % (MARGIN, 60 + k * 16, esc(ln)))
        m = ctx["meta"]
        out.append('<text class="h3" x="%d" y="94">Architecture v%s · Last updated %s · Evidence cutoff %s</text>' % (
            MARGIN, esc(m["architecture_version"]), esc(m["last_updated"]), esc(m["evidence_cutoff"])))
        cx = W - MARGIN
        for label, col, dash in ((state + (" STATE" if state != "CHANGE" else " VIEW"), chip_col, state == "TARGET"), (v["level"], "#94a3b8", False)):
            w = text_width(label, 11) + 22
            cx -= w
            out.append('<rect x="%.1f" y="22" width="%.1f" height="22" rx="11" fill="none" stroke="%s" stroke-width="1.4"%s/>'
                       '<text class="chip" x="%.1f" y="37" text-anchor="middle" fill="%s">%s</text>' % (
                           cx, w, col, ' stroke-dasharray="5 3"' if dash else "", cx + w / 2.0, col, esc(label)))
            cx -= 8
    # groups
    for ri, g in enumerate(L["groups"]):
        top = L["tops"][ri]
        out.append('<rect class="grp" x="%d" y="%d" width="%d" height="%d" rx="14"/>' % (MARGIN, top, W - 2 * MARGIN, GTOP + NH + GBOT))
    # edges
    for e, r in zip(L["edges"], L["routes"]):
        color, dashed, mk = _edge_style(e)
        sw = 2.6 if e["crossing"] else 1.6
        d = _rounded(r["pts"])
        ms = ' marker-start="url(#%s-ah-%s)"' % (uid, mk) if e["both"] else ""
        out.append('<path class="ln edge" data-a="%s" data-b="%s" d="%s" stroke="%s" stroke-width="%s"%s marker-end="url(#%s-ah-%s)"%s opacity="0.95"/>' % (
            nid(uid, e["src"]), nid(uid, e["dst"]), d, color, sw, ' stroke-dasharray="6 4"' if dashed else "", uid, mk, ms))
    # nodes
    for ri, g in enumerate(L["groups"]):
        top = L["tops"][ri]
        for n in g["nodes"]:
            href = ctx["link_fn"](n["link"]) if n.get("link") else None
            out.append(_node_svg(n, L["colx"](n["col"]), top + GTOP, uid, href))
    # group titles on top (mask edge lines)
    for ri, g in enumerate(L["groups"]):
        top = L["tops"][ri]
        w = text_width(g["title"], 12) + 16
        out.append('<rect class="gtbg" x="%d" y="%d" width="%.1f" height="20" rx="8"/><text class="gt" x="%d" y="%d">%s</text>' % (
            MARGIN + 12, top + 8, w, MARGIN + 20, top + 22, esc(g["title"])))
    # badges
    for e, r in zip(L["edges"], L["routes"]):
        bx, by = r["badge"]
        out.append('<g class="bdg" data-a="%s" data-b="%s"><circle class="bd" cx="%.1f" cy="%.1f" r="8"/><text class="bn" x="%.1f" y="%.1f" text-anchor="middle">%d</text></g>' % (
            nid(uid, e["src"]), nid(uid, e["dst"]), bx, by, bx, by + 3.5, e["n"]))
    # footer (standalone SVG only)
    final_h = L["body_bottom"] + 8
    if not compact:
        y = L["body_bottom"] + 6
        out.append('<text class="h3" x="%d" y="%d">狀態圖例（顏色＝由資料推導的元件狀態）</text>' % (MARGIN, y + 8))
        y += 18
        lx = MARGIN
        ly = y
        from .model import CLASS_LABEL
        for cls in present:
            stroke, fill = COLORS[cls]
            label = CLASS_LABEL[cls]
            w = 34 + text_width(label, 10.5)
            if lx + w > W - MARGIN:
                lx, ly = MARGIN, ly + 20
            out.append('<rect x="%d" y="%d" width="22" height="13" rx="4" fill="%s" stroke="%s" stroke-width="1.4"%s/><text class="lg" x="%d" y="%d">%s</text>' % (
                lx, ly, fill, stroke, ' stroke-dasharray="4 3"' if cls in DASHED_CLASSES else "", lx + 28, ly + 11, esc(label)))
            lx += w + 14
        ly += 20
        items = [("—", "實線＝現行依賴", "#94a3b8", False), ("- -", "虛線＝尚未實作（目標：藍＝已核准／紫＝提案）", "#e879f9", True),
                 ("━", "粗線＝跨信任邊界", "#94a3b8", False), ("●◐○", "I 實作 · V 驗證 · D 部署（實心＝完成／半＝部分或僅 Lab／空心＝無）", "#94a3b8", False)]
        lx = MARGIN
        for sym, label, col, dash in items:
            w = 30 + text_width(label, 10.5)
            if lx + w > W - MARGIN:
                lx, ly = MARGIN, ly + 18
            out.append('<text class="lg" x="%d" y="%d" fill="%s" style="fill:%s">%s</text><text class="lg" x="%d" y="%d">%s</text>' % (
                lx, ly + 11, col, col, esc(sym), lx + 30, ly + 11, esc(label)))
            lx += w + 16
        ly += 26
        if ed:
            out.append('<text class="h3" x="%d" y="%d">依賴／步驟（編號對應圖上圓圈；箭頭＝資料或指令流向）</text>' % (MARGIN, ly + 4))
            ly += 14
            half = (len(ed) + 1) // 2 if len(ed) > 6 else len(ed)
            colw = (W - 2 * MARGIN) / (2.0 if len(ed) > 6 else 1.0)
            for k, e in enumerate(ed):
                a, b = L["nodes"][e["src"]], L["nodes"][e["dst"]]
                cxk, cyk = (k // half), (k % half)
                lab = "%d  %s %s %s ｜%s" % (e["n"], a["label"], "↔" if e["both"] else "→", b["label"], e["label"])
                lab = wrap(lab, colw - 16, 11, 1)[0]
                out.append('<text class="el" x="%.1f" y="%d">%s</text>' % (MARGIN + cxk * colw, ly + cyk * 15 + 11, esc(lab)))
            ly += half * 15 + 10
        # commits + provenance
        commits = ctx["commits"]
        cl = wrap("Repo commits：" + (" · ".join(commits) if commits else "（本圖元件無已版控 commit）"), W - 2 * MARGIN, 10.5, 2)
        for k, ln in enumerate(cl):
            out.append('<text class="h3" x="%d" y="%d">%s</text>' % (MARGIN, ly + 12 + k * 14, esc(ln)))
        out.append('<text class="h3" x="%d" y="%d">由 architecture.json + views.json 自動生成，請勿手改。證據與限制見 ARCHITECTURE.md。</text>' % (MARGIN, ly + 12 + len(cl) * 14 + 4))
        final_h = ly + 12 + len(cl) * 14 + 22
    out.append("</svg>")
    return "\n".join(out).replace("@@H@@", str(final_h))
