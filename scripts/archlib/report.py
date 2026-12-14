"""Static HTML report (single self-contained file) + manifest. No JS framework, no server."""
import hashlib
import html
import json
import os

from .model import CLASS_LABEL, LEVEL_ORDER, STATUS_FIELDS
from .render import COLORS, DASHED_CLASSES, render_svg, esc

CSS = """
:root{color-scheme:dark}*{box-sizing:border-box}
body{margin:0;background:#0b1020;color:#e2e8f0;font:14px/1.6 'PingFang TC','Noto Sans TC','Microsoft JhengHei',system-ui,sans-serif}
header{padding:22px 20px 12px;border-bottom:1px solid #1e293b}
h1{margin:0 0 4px;font-size:22px}h2{font-size:18px;margin:0 0 6px}h3{font-size:14px;margin:14px 0 4px;color:#cbd5e1}
.meta{color:#94a3b8;font-size:12.5px}.meta b{color:#e2e8f0}
nav{position:sticky;top:0;z-index:5;background:#0b1020ee;border-bottom:1px solid #1e293b;padding:8px 20px;display:flex;gap:6px;flex-wrap:wrap}
nav a{color:#cbd5e1;text-decoration:none;border:1px solid #334155;border-radius:999px;padding:2px 11px;font-size:12.5px}
nav a:hover{border-color:#22d3ee;color:#22d3ee}
main{max-width:1500px;margin:0 auto;padding:6px 20px 60px}
section{margin:26px 0;padding-top:6px}
.card{background:#0f172a;border:1px solid #1e293b;border-radius:14px;padding:14px 16px;margin:10px 0}
.svgwrap{overflow-x:auto;border:1px solid #1e293b;border-radius:14px;background:#0b1020}
.svgwrap svg{display:block;min-width:980px;max-width:none;height:auto}
.chip{display:inline-block;border:1px solid #334155;border-radius:999px;padding:0 9px;font-size:12px;margin-right:6px}
.chip.cur{border-color:#22d3ee;color:#22d3ee}.chip.tgt{border:1px dashed #e879f9;color:#e879f9}.chip.chg{border-color:#fbbf24;color:#fbbf24}
table{border-collapse:collapse;width:100%;font-size:12.5px}th,td{border-bottom:1px solid #1e293b;padding:5px 8px;text-align:left;vertical-align:top}
th{color:#94a3b8;font-weight:600;position:sticky;top:0;background:#0f172a}
.tw{overflow-x:auto}.mono{font-family:ui-monospace,Menlo,monospace;font-size:12px}
.dot{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:6px;vertical-align:middle}
.k-bad{color:#fb7185}.k-warn{color:#fbbf24}.k-ok{color:#34d399}.muted{color:#94a3b8}
details>summary{cursor:pointer;color:#cbd5e1;margin:6px 0}
ul.tight{margin:4px 0 4px 18px;padding:0}
@media(max-width:700px){main{padding:6px 10px}header{padding:14px 10px}nav{padding:6px 10px}table{font-size:12px}}
"""


def commits_for(A, res):
    seen, out = set(), []
    for n in sorted(res["nodes"].values(), key=lambda n: n["order"]):
        c = A.comps.get(n["comp"])
        if not c or not c["commit"][0:1].isalnum() or c["commit"] in ("UNKNOWN", "NOT_VERSIONED", "NOT_APPLICABLE"):
            continue
        name = c["repository"].split(" (")[0]
        key = (name, c["commit"])
        if key not in seen:
            seen.add(key)
            out.append("%s@%s" % (name, c["commit"][:7]))
    return sorted(out)


def build_view_svg(A, vid, link_fn, uid, override_res=None):
    res = override_res or A.resolve_view(vid)
    ctx = {"meta": A.arch["meta"], "commits": commits_for(A, res), "link_fn": link_fn, "uid": uid}
    return render_svg(res, ctx), res


def _dot(cls):
    s, f = COLORS[cls]
    st = "border:1.5px %s %s;background:%s" % ("dashed" if cls in DASHED_CLASSES else "solid", s, "rgba(100,116,139,.4)" if f.startswith("url") else f)
    return '<span class="dot" style="%s"></span>' % st


def _edge_table(res):
    if not res["edges"]:
        return ""
    nodes = res["nodes"]
    rows = []
    for e in res["edges"]:
        a, b = nodes[e["src"]], nodes[e["dst"]]
        rows.append("<tr><td>%d</td><td>%s %s %s</td><td>%s</td><td>%s</td><td>%s</td><td class=mono>%s</td><td>%s</td></tr>" % (
            e["n"], esc(a["label"]), "↔" if e["both"] else "→", esc(b["label"]), esc(e["label"]), esc(e["type"]),
            esc(e["access"] or "–"), esc(e["boundary"] or ""), esc(e["status"] + (" ⚠跨界" if e["crossing"] else ""))))
    return ('<details><summary>依賴／步驟表（%d）</summary><div class="tw"><table><tr><th>#</th><th>來源 → 目標</th><th>流向內容</th><th>類型</th><th>R/W</th><th>信任邊界</th><th>狀態</th></tr>%s</table></div></details>'
            % (len(rows), "".join(rows)))


def _comp_cards(A, res):
    if not res["nodes"]:
        return ""
    rows = []
    for n in sorted(res["nodes"].values(), key=lambda n: n["order"]):
        c = A.comps[n["comp"]]
        rows.append("<tr><td>%s%s<br><span class='mono muted'>%s</span></td><td>%s</td><td>%s / %s / %s / %s</td><td class=mono>%s</td></tr>" % (
            _dot(n["cls"]), esc(c["name"]), esc(c["id"]), esc(c["responsibility"]), esc(n["impl"]), esc(n["ver"]), esc(n["dep"]), esc(n["life"]), esc(c["commit"])))
    return ('<details><summary>本圖元件（%d）— 職責與四種狀態（實作 / 驗證 / 部署 / 生命週期）</summary><div class="tw"><table><tr><th>元件</th><th>職責</th><th>I / V / D / L</th><th>commit</th></tr>%s</table></div></details>'
            % (len(rows), "".join(rows)))


def build_report(A, state_delta, change_res, adrs, root):
    """Returns (index_html, per_view_svgs{vid:svg}, manifest dict)."""
    meta = A.arch["meta"]
    svgs, sections, toc = {}, [], []
    link_file = lambda vid: "svg/%s.svg" % vid
    link_anchor = lambda vid: "#v-%s" % vid.replace(".", "-")
    levels = {}
    for vid, v in A.views.items():
        levels.setdefault(v["level"], []).append(vid)
    manifest_views = {}
    titles = {"L0": "L0 — Overall System Architecture", "L1": "L1 — Subsystem Architecture", "L2": "L2 — Feature Architecture",
              "L3": "L3 — Detailed Execution Flow", "CT": "Current vs Target", "CHANGE": "Change View"}
    for lv in LEVEL_ORDER:
        vids = levels.get(lv, [])
        if not vids:
            continue
        sections.append('<h2 id="lv-%s" style="margin-top:34px;border-top:1px solid #1e293b;padding-top:18px">%s</h2>' % (lv, esc(titles[lv])))
        toc.append('<a href="#lv-%s">%s</a>' % (lv, esc({"L0": "L0 Overall", "L1": "L1 Subsystem", "L2": "L2 Feature", "L3": "L3 Flow", "CT": "Current vs Target", "CHANGE": "Change"}[lv])))
        for vid in vids:
            v = A.views[vid]
            slug = vid.replace(".", "-")
            chipc = {"CURRENT": "cur", "TARGET": "tgt", "CHANGE": "chg"}[v["state"]]
            body = ""
            if v["type"] == "compare":
                body = _compare_html(A, v)
                svgs_for_manifest = body
                manifest_views[vid] = hashlib.sha256(body.encode("utf-8")).hexdigest()
            else:
                override = change_res if v["type"] == "change" else None
                standalone, res = build_view_svg(A, vid, link_file, slug, override)
                inline, _ = build_view_svg(A, vid, link_anchor, slug, override)
                svgs[vid] = standalone
                manifest_views[vid] = hashlib.sha256(standalone.encode("utf-8")).hexdigest()
                body = '<div class="svgwrap">%s</div>%s%s' % (inline, _edge_table(res), _comp_cards(A, res) if v["type"] != "change" else _change_table(state_delta))
            sections.append('<section id="v-%s"><div class="card"><span class="chip %s">%s</span><span class="chip">%s</span><b>%s</b> <span class="muted mono">%s</span><p class="muted" style="margin:6px 0">%s</p>%s%s</div></section>' % (
                slug, chipc, esc(v["state"]), esc(v["level"]), esc(v["title"]), esc(vid), esc(v["summary"]),
                body, ("<ul class=tight>%s</ul>" % "".join("<li>%s</li>" % esc(x) for x in v.get("notes", []))) if v.get("notes") else ""))
    head = ('<header><h1>%s</h1><div class="meta">Architecture <b>v%s</b> · Last updated <b>%s</b> · Evidence cutoff <b>%s</b> · Owner <b>%s</b> · '
            '元件 <b>%d</b> · 依賴 <b>%d</b> · 證據 <b>%d</b></div>'
            '<div class="meta">%s</div></header>') % (
        esc(meta["title"]), esc(meta["architecture_version"]), esc(meta["last_updated"]), esc(meta["evidence_cutoff"]), esc(meta["owner"]),
        len(A.comps), len(A.deps), len(A.ev), esc(meta.get("description", "")))
    nav = ('<nav><a href="#summary">摘要</a><a href="#legend">圖例</a>%s<a href="#gaps">Known Gaps</a><a href="#protocol">更新規則</a>'
           '<a href="#adrs">ADR</a><a href="#register">元件清冊</a><a href="#evidence">證據</a></nav>') % "".join(toc)
    main = [_summary_html(A), _legend_html(), "".join(sections), _gaps_html(A), _protocol_html(), _adr_html(adrs), _register_html(A), _evidence_html(A)]
    page = ('<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow">'
            '<title>%s</title><style>%s</style></head><body>%s%s<main>%s</main></body></html>') % (
        esc(meta["title"]), CSS, head, nav, "\n".join(main))
    manifest = {"architecture_version": meta["architecture_version"], "last_updated": meta["last_updated"],
                "evidence_cutoff": meta["evidence_cutoff"], "views": manifest_views,
                "index_sha256": hashlib.sha256(page.encode("utf-8")).hexdigest(),
                "counts": {"components": len(A.comps), "dependencies": len(A.deps), "evidence": len(A.ev)}}
    return page, svgs, manifest


def _compare_html(A, v):
    tv = A.views[v["compare"]["target_view"]]
    cv = A.views[v["compare"]["current_view"]]
    t = A.resolve_view(tv["id"])
    c = A.resolve_view(cv["id"])
    cur_nodes = set(n["comp"] for n in c["nodes"].values())
    cur_edges = set(d for e in c["edges"] for d in e["deps"])
    rows = []
    for n in sorted(t["nodes"].values(), key=lambda n: n["order"]):
        comp = A.comps[n["comp"]]
        if n["comp"] not in cur_nodes or comp["lifecycle_status"] in ("PROPOSED", "APPROVED"):
            rows.append("<tr><td>%s%s<br><span class='mono muted'>%s</span></td><td>%s</td><td>%s</td><td>%s</td></tr>" % (
                _dot(n["cls"]), esc(comp["name"]), esc(comp["id"]), esc(comp["lifecycle_status"]), esc(comp["responsibility"]),
                esc("；".join(comp["known_limitations"][:2]))))
    drows = []
    for e in t["edges"]:
        if e["status"] != "CURRENT" or not set(e["deps"]) <= cur_edges:
            if e["status"] != "CURRENT":
                a, b = t["nodes"][e["src"]], t["nodes"][e["dst"]]
                drows.append("<tr><td>%s → %s</td><td>%s</td><td>%s</td></tr>" % (esc(a["label"]), esc(b["label"]), esc(e["status"]), esc(e["label"])))
    return ('<p>目標視圖：<a href="#v-%s" style="color:#22d3ee">%s</a>｜現況視圖：<a href="#v-%s" style="color:#22d3ee">%s</a>。現況圖不含任何未實作項目；目標圖以虛線標示（藍＝已核准、紫＝提案）。</p>'
            '<h3>只存在於目標的元件（%d）</h3><div class="tw"><table><tr><th>元件</th><th>生命週期</th><th>職責</th><th>限制／未決</th></tr>%s</table></div>'
            '<h3>只存在於目標的依賴（%d）</h3><div class="tw"><table><tr><th>來源 → 目標</th><th>狀態</th><th>內容</th></tr>%s</table></div>') % (
        esc(tv["id"].replace(".", "-")), esc(tv["title"]), esc(cv["id"].replace(".", "-")), esc(cv["title"]), len(rows), "".join(rows) or "<tr><td colspan=4>無</td></tr>",
        len(drows), "".join(drows) or "<tr><td colspan=3>無</td></tr>")


def _change_table(d):
    if d is None:
        return '<p class="muted">Baseline：尚無前一版。</p>'
    if not d["structural"]:
        return '<p class="k-ok">ARCHITECTURE_UNCHANGED（與 v%s 相比沒有結構性變更）</p>' % esc(d["from"])
    from .delta import format_delta
    return "<pre class='mono' style='white-space:pre-wrap'>%s</pre>" % esc(format_delta(d))


def _summary_html(A):
    counts = {}
    for cid in A.comps:
        counts[A.classify(cid)] = counts.get(A.classify(cid), 0) + 1
    items = "".join('<span style="margin-right:16px">%s%s <b>%d</b></span>' % (_dot(k), esc(CLASS_LABEL[k]), counts[k]) for k in CLASS_LABEL if k in counts)
    unk = sum(1 for c in A.comps.values() if "UNKNOWN" in [c[f] for f in STATUS_FIELDS])
    return ('<section id="summary"><h2>摘要</h2><div class="card">%s<p class="muted">Implementation / Verification / Deployment / Lifecycle 分開記錄；'
            '顏色由四個狀態推導，不是手填。含 UNKNOWN 欄位的元件：<b>%d</b>。程式存在 ≠ 已驗證；POC 通過 ≠ 已部署。</p></div></section>') % (items, unk)


def _legend_html():
    rows = [("live-verified", "已部署（實際運作）且驗證狀態為 VERIFIED"), ("live-unverified", "已部署，但驗證 PARTIAL／UNVERIFIED"),
            ("lab-verified", "未部署或僅 Lab；驗證 VERIFIED／PARTIAL（有測試證據）"), ("built-unverified", "有實作，無測試證據"),
            ("unknown", "缺少證據，不推測"), ("external", "外部系統／不適用，不評我方狀態"), ("failed", "驗證失敗"),
            ("approved", "目標架構・已核准（需有 APPROVED 的 ADR），尚未實作，虛線"), ("proposed", "目標架構・提案中，尚未實作，虛線")]
    li = "".join("<tr><td>%s</td><td>%s</td><td>%s</td></tr>" % (_dot(k), esc(CLASS_LABEL[k]), esc(t)) for k, t in rows)
    return ('<section id="legend"><h2>Architecture Legend</h2><div class="card"><div class="tw"><table><tr><th></th><th>狀態類別</th><th>意義</th></tr>%s</table></div>'
            '<ul class="tight"><li>節點下方三個圓點：I 實作、V 驗證、D 部署（實心＝完成；半實心＝部分／僅 Lab；空心＝沒有；? ＝UNKNOWN；– ＝不適用）；右下角小字＝生命週期（EXP 實驗／CAND 候選／ACTIVE／FROZEN 凍結／DEPR 淘汰／PROP 提案／APPR 已核准）。</li>'
            '<li>線：實線＝現行依賴；虛線＝尚未實作（藍＝已核准、紫＝提案）；粗線＝跨信任邊界；箭頭＝資料或指令流向；圓圈編號對應圖下方表格。</li>'
            '<li>流程圖（L3）的步驟顏色取自負責元件；「閘門／人工核准／失敗處理」是步驟類型標籤；紅線＝失敗路徑、天藍線＝人工核准路徑。</li>'
            '<li>子系統節點（有「展開」連結）是下層元件的彙總：狀態由現行子元件推導，提案中的子元件不計入。點擊可跳到下一層視圖。</li></ul></div></section>') % li


def _gaps_html(A):
    rows = []
    for g in A.arch["gaps"]:
        rows.append("<tr><td class=mono>%s</td><td>%s</td><td>%s</td><td>%s</td><td class=mono>%s</td></tr>" % (
            esc(g["id"]), esc(g["priority"] + (" · 阻擋" if g["blocker"] else "")), esc(g["title"]), esc(g["description"]), esc(", ".join(g["components"]))))
    unk = []
    for cid, c in sorted(A.comps.items()):
        u = [f.replace("_status", "") for f in STATUS_FIELDS if c[f] == "UNKNOWN"]
        if u:
            unk.append("<tr><td class=mono>%s</td><td>%s</td><td>%s</td></tr>" % (esc(cid), esc(", ".join(u)), esc("；".join(c["known_limitations"]))))
    nov = [cid for cid, c in sorted(A.comps.items()) if c["commit"] == "NOT_VERSIONED"]
    return ('<section id="gaps"><h2>Known Gaps</h2><div class="card"><h3>登記的缺口（%d）</h3><div class="tw"><table><tr><th>ID</th><th>優先</th><th>標題</th><th>說明</th><th>元件</th></tr>%s</table></div>'
            '<h3>狀態為 UNKNOWN 的元件（%d）— 缺證據，不推測</h3><div class="tw"><table><tr><th>元件</th><th>未知欄位</th><th>說明</th></tr>%s</table></div>'
            '<h3>沒有版本控制的元件（%d）</h3><p class="mono">%s</p></div></section>') % (
        len(rows), "".join(rows), len(unk), "".join(unk) or "<tr><td colspan=3>無</td></tr>", len(nov), esc(", ".join(nov) or "無"))


def _protocol_html():
    return ('<section id="protocol"><h2>Update Protocol</h2><div class="card"><p>正本：<span class="mono">ARCHITECTURE.md</span>（各 Agent 全域規範只引用它）。</p>'
            '<ol><li><b>Before</b>：讀相關元件與依賴，記下 <span class="mono">arch.py hash</span>；只動本輪會影響的子系統。</li>'
            '<li><b>During</b>：記錄新增／移除元件、依賴、資料流、信任邊界、職責、執行環境、驗收狀態、Candidate／Frozen／Deprecated 的變化。</li>'
            '<li><b>After</b>：依實際程式與執行證據改 architecture.json／views.json → 必要時新增 ADR → <span class="mono">arch.py sync</span>（驗證＋重生成＋Delta）→ 有結構變更才 <span class="mono">arch.py release</span>。</li>'
            '<li>沒有架構變化 → 只回報 <b>ARCHITECTURE_UNCHANGED</b>；同步失敗 → <b>ARCHITECTURE_SYNC_FAILED</b>，不得假裝已同步。</li></ol></div></section>')


def _adr_html(adrs):
    rows = "".join("<tr><td class=mono>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (
        esc(a["id"]), esc(a["title"]), esc(a["status"]), esc(a["date"]), esc(a["approver"] or "—")) for a in adrs)
    return ('<section id="adrs"><h2>Architecture Decision Records</h2><div class="card"><div class="tw"><table><tr><th>ID</th><th>決定</th><th>狀態</th><th>日期</th><th>核准者</th></tr>%s</table></div>'
            '<p class="muted">APPROVED＝有人核准；RECORDED＝把既有文件中的決定記下來，核准無法獨立驗證；PROPOSED＝提案。目標元件要標「已核准」必須指向 APPROVED 的 ADR。</p></div></section>') % rows


def _register_html(A):
    rows = []
    for cid, c in sorted(A.comps.items(), key=lambda kv: (A.layers[kv[1]["layer"]]["order"], kv[0])):
        e = A.eff(cid)
        rows.append("<tr><td>%s%s<br><span class='mono muted'>%s</span></td><td>%s</td><td>%s</td><td>%s / %s / %s / %s</td><td class=mono>%s<br>%s</td><td>%s</td><td>%s</td><td class=mono>%s</td></tr>" % (
            _dot(A.classify(cid)), esc(c["name"]), esc(cid), esc(A.layers[c["layer"]]["name"]), esc(c["execution_environment"]),
            esc(e["implementation_status"]), esc(e["verification_status"]), esc(e["deployment_status"]), esc(e["lifecycle_status"]),
            esc(c["source_path"]), esc(c["commit"]), esc(c["owner"] or "—"), esc("；".join(c["known_limitations"])),
            esc(c["last_verified"] or "—") + " " + esc(c["last_verified_basis"])))
    return ('<section id="register"><h2>元件清冊</h2><div class="card"><div class="tw"><table><tr><th>元件</th><th>層</th><th>環境</th><th>I / V / D / L</th><th>路徑 / commit</th><th>Owner</th><th>已知限制</th><th>最後查證</th></tr>%s</table></div></div></section>') % "".join(rows)


def _evidence_html(A):
    rows = "".join("<tr><td class=mono>%s</td><td>%s</td><td>%s</td><td class=mono>%s</td><td>%s</td><td>%s</td></tr>" % (
        esc(e["id"]), esc(e["kind"]), esc(e["title"]), esc(e["ref"]), esc(e["date"] + " " + e["basis"]), esc(e["underlying_access"])) for e in A.arch["evidence"])
    return ('<section id="evidence"><h2>證據清單</h2><div class="card"><p class="muted">只列出處與日期，不含內容。LOCAL_ONLY＝原始資料只留在 Mac mini，不外傳。</p><div class="tw"><table><tr><th>ID</th><th>類型</th><th>標題</th><th>位置</th><th>日期／依據</th><th>原始資料</th></tr>%s</table></div></div></section>') % rows
