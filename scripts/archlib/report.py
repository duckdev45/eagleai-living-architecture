"""Static HTML report (single self-contained file) + manifest. No JS framework, no server."""
import hashlib
import html
import json
import os

from . import guide
from . import public as P
from .model import CLASS_LABEL, LEVEL_ORDER, STATUS_FIELDS, MATURITY, VERIFICATION_LEVEL, MATURITY_ZH, VERIFICATION_LEVEL_ZH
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


NAV = [("index.html", "總覽"), ("rnd.html", "R&D 架構"), ("maturity.html", "能力成熟度"), ("glossary.html", "技術名詞"),
       ("legend.html", "圖例"), ("gaps.html", "Known Gaps"), ("components.html", "元件與證據"), ("decisions.html", "決策 ADR"),
       ("protocol.html", "更新規則")]
LEVEL_TITLE = {"L0": "L0 整體架構", "L1": "L1 子系統", "L2": "L2 功能流程", "L3": "L3 詳細執行流程",
               "CT": "現況 vs 目標", "CHANGE": "版本變更"}
PAGE_CSS = """
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:12px;margin:10px 0 4px}
a.vc{display:block;text-decoration:none;color:inherit;background:#0f172a;border:1px solid #1e293b;border-radius:14px;padding:12px 14px}
a.vc:hover{border-color:#22d3ee}a.vc b{display:block;font-size:14px;color:#f1f5f9;margin-bottom:3px}
a.vc span{display:block;color:#94a3b8;font-size:12.5px;line-height:1.5;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.nums{display:flex;gap:26px;flex-wrap:wrap;margin:12px 0 2px}.nums div{font-size:12.5px;color:#94a3b8}.nums b{display:block;font-size:26px;color:#f1f5f9;line-height:1.1}
.crumb{font-size:12.5px;color:#94a3b8;margin:14px 0 4px}.crumb a{color:#22d3ee;text-decoration:none}
.minileg{display:flex;flex-wrap:wrap;gap:6px 14px;font-size:12px;color:#94a3b8;margin:6px 0 10px;align-items:center}
.hint{color:#64748b;font-size:12px;margin:4px 0}
h2.sec{margin:30px 0 4px;font-size:16px;color:#cbd5e1}
.svgwrap svg{width:100%;height:auto}
.stk{background:#111827;border:1px solid #1e293b;border-radius:24px;padding:20px 20px 12px;margin:14px 0}
.stk>h2{text-align:center;margin:0 0 14px;font-size:20px;color:#f8fafc}
.ly{border-radius:18px;padding:12px 14px 14px;border:2px solid var(--c);background:var(--b)}
.ly>h3{margin:0 0 2px;text-align:center;font-size:16px;color:var(--c)}.ly>.cap{text-align:center;color:#94a3b8;font-size:12.5px;margin-bottom:8px}
.bx{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px;margin-top:8px}
.b{border:1.5px solid var(--c);border-radius:14px;padding:10px 12px;text-align:center;background:rgba(15,23,42,.55)}
.b.nb{border-style:dashed;opacity:.85}.b a{color:inherit;text-decoration:none}
.b b{display:block;font-size:14.5px;color:#f1f5f9}.b .s{display:block;font-size:12px;color:#94a3b8;margin-top:3px;line-height:1.45}
.b .st{display:block;font-size:11px;margin-top:6px;color:var(--c)}
.cn{width:2px;height:16px;background:#475569;margin:0 auto}
.entry{--c:#94a3b8;--b:transparent}.domain{--c:#3b82f6;--b:rgba(59,130,246,.07)}.ext{--c:#38bdf8;--b:rgba(56,189,248,.05)}
.agent{--c:#10b981;--b:rgba(16,185,129,.07)}.verify{--c:#f59e0b;--b:rgba(245,158,11,.07)}.mini{--c:#94a3b8;--b:transparent}.target{--c:#a78bfa;--b:transparent}
.ly.target{border-style:dashed}.stkn{font-size:12px;color:#64748b;text-align:center;margin:6px 0 2px}

.meter{display:flex;gap:22px;flex-wrap:wrap;margin:10px 0}.meter div{font-size:12.5px;color:#94a3b8}.meter b{display:block;font-size:24px;color:#f1f5f9;line-height:1.1}
.row3{display:grid;grid-template-columns:1fr;gap:6px}.gl{border:1px solid #1e293b;border-radius:12px;padding:9px 12px;background:#0f172a}.gl b{color:#f1f5f9;font-size:14px}.gl .s{color:#94a3b8;font-size:12.5px;margin-top:2px;line-height:1.5}
.gl .p{font-size:11px;border-radius:999px;padding:0 7px;margin-right:6px;border:1px solid #475569;color:#cbd5e1}.gl .p.blk{border-color:#f87171;color:#fca5a5}

.two{display:grid;grid-template-columns:1fr 1fr;gap:18px;margin:14px 0}@media(max-width:820px){.two{grid-template-columns:1fr}}
.pan{background:#0f172a;border:1px solid #1e293b;border-radius:20px;padding:20px 22px}
.pan.dash{border-style:dashed;border-color:#475569;background:transparent}
.pan .eyebrow{font-size:12px;letter-spacing:.08em;font-weight:700}.pan.mini .eyebrow{color:#60a5fa}.pan.cdc .eyebrow{color:#34d399}.pan.dash .eyebrow{color:#a78bfa}
.pan h2{margin:4px 0 2px;font-size:22px;color:#f8fafc}.pan .sub{color:#94a3b8;font-size:13px;margin-bottom:12px;padding-bottom:12px;border-bottom:1px solid #1e293b}
.pan h3{font-size:12px;color:#64748b;margin:16px 0 4px;font-weight:600}
.it{padding:9px 0;border-bottom:1px solid #162033}.it:last-child{border-bottom:0}
.it .t{font-size:15px;color:#f1f5f9;display:flex;align-items:center;gap:2px;flex-wrap:wrap}.it .t a{color:#f1f5f9;text-decoration:none;border-bottom:1px dotted #475569}
.it .s{font-size:12.5px;color:#94a3b8;margin:2px 0 0 16px;line-height:1.5}
.tag{font-size:10.5px;color:#94a3b8;border:1px solid #334155;border-radius:999px;padding:0 7px;margin-left:8px}
.it details{margin:4px 0 0 16px}.it details summary{font-size:12px;color:#64748b;cursor:pointer}.it details ul{margin:4px 0 0;padding-left:16px;font-size:12.5px;color:#94a3b8}.it details li{margin:2px 0}

"""
HL_JS = """<script>(function(){document.querySelectorAll('svg[data-hl]').forEach(function(svg){
var edges=[].slice.call(svg.querySelectorAll('.edge')),bdgs=[].slice.call(svg.querySelectorAll('.bdg')),cur=null;
function off(){edges.concat(bdgs).forEach(function(e){e.classList.remove('hi','lo')});cur=null}
function on(id){edges.concat(bdgs).forEach(function(e){var h=e.dataset.a===id||e.dataset.b===id;e.classList.toggle('hi',h);e.classList.toggle('lo',!h)});cur=id}
svg.querySelectorAll('.node').forEach(function(n){n.addEventListener('mouseenter',function(){on(n.id)});n.addEventListener('mouseleave',off);
n.addEventListener('click',function(ev){if(cur===n.id){off()}else{on(n.id)}})});
svg.addEventListener('click',function(ev){if(!ev.target.closest('.node'))off()})})})();</script>"""


LIFE_ZH = {"ACTIVE": "運作中", "CANDIDATE": "候選", "FROZEN": "凍結", "EXPERIMENTAL": "實驗", "PROPOSED": "提案中",
           "APPROVED": "已核准", "DEPRECATED": "已棄用", "UNKNOWN": "UNKNOWN"}
HOME_LEFT = [("agent.hermes", "L1.agent-runtime"), ("sys.qa-mr", "L1.qa-mr"), ("sys.fubao", "L1.fubao-rag"),
             ("sys.data-pipelines", None), ("sys.fr-phase0", "L1.field-report"), ("sys.mini-host", "L1.mini")]


def _home_item(A, cid, link=None, kids=True):
    c = A.comps[cid]
    cls = A.classify(cid)
    name = esc(c["name"])
    if link and link in A.views:
        name = '<a href="%s.html">%s</a>' % (esc(link), name)
    tag = '<span class="tag">%s</span>' % esc(LIFE_ZH.get(c["lifecycle_status"], c["lifecycle_status"])) if c["lifecycle_status"] != "ROLLUP" else ""
    out = '<div class="it"><div class="t">%s%s%s</div><div class="s">%s</div>' % (_dot(cls), name, tag, esc(c["summary"]))
    ch = [x for x in A.comps.values() if x.get("parent") == cid]
    if kids and ch:
        out += "<details><summary>包含 %d 項</summary><ul>%s</ul></details>" % (len(ch), "".join(
            "<li>%s%s — %s</li>" % (_dot(A.classify(x["id"])), esc(x["name"]), esc(x["summary"])) for x in ch))
    return out + "</div>"


DEP_ZH = {"DEPLOYED": "已部署", "LAB_ONLY": "僅在 Lab", "NOT_DEPLOYED": "尚未部署", "UNKNOWN": "部署 UNKNOWN"}
HOME_LINK = {"sys.fubao": "L1.fubao-rag", "sys.qa-mr": "L1.qa-mr", "sys.fr-phase0": "L1.field-report", "sys.mini-host": "L1.mini",
             "sys.field-report-product": "L1.field-report", "sys.air": "L1.agent-runtime", "agent.hermes": "L1.agent-runtime",
             "cdc.rule-assets": "L1.cdc", "cdc.skills": "L1.cdc", "cdc.evals": "L1.cdc", "cdc.runner": "L1.cdc"}


def _cdc_connected(A, cid):
    mine = {cid} | {c["id"] for c in A.comps.values() if c.get("parent") == cid}
    cdc = {c["id"] for c in A.comps.values() if c["id"].startswith("cdc.")} | {"sys.cdc"}
    return any((d["source"] in mine and d["target"] in cdc) or (d["target"] in mine and d["source"] in cdc) for d in A.deps.values())


def _stack(A, home):
    out = ['<div class="stk"><h2>%s</h2>' % esc(home["title"])]
    for i, ly in enumerate(home["layers"]):
        ids = list(ly.get("members", []))
        if ly.get("auto") == "proposed":
            ids = sorted(c["id"] for c in A.comps.values() if c["lifecycle_status"] in ("PROPOSED", "APPROVED") and c["layer"] != "external")
        boxes = []
        for cid in ids:
            c = A.comps[cid]
            nb = c["lifecycle_status"] in ("PROPOSED", "APPROVED") or c["implementation_status"] in ("NOT_STARTED",)
            st = [LIFE_ZH.get(c["lifecycle_status"], c["lifecycle_status"])]
            if c["deployment_status"] in DEP_ZH:
                st.append(DEP_ZH[c["deployment_status"]])
            if ly.get("tag_cdc"):
                st.append("已接 CDC（Lab 內）" if _cdc_connected(A, cid) else "尚未接 CDC")
            name = esc(c["name"])
            lk = HOME_LINK.get(cid)
            if lk and lk in A.views:
                name = '<a href="%s.html">%s</a>' % (esc(lk), name)
            boxes.append('<div class="b%s"><b>%s</b><span class="s">%s</span><span class="st">%s</span></div>' % (
                " nb" if nb else "", name, esc(c["summary"]), esc(" · ".join(st))))
        if i:
            out.append('<div class="cn"></div>')
        out.append('<div class="ly %s"><h3>%s</h3>%s<div class="bx">%s</div></div>' % (
            esc(ly["style"]), esc(ly["title"]), ('<div class="cap">%s</div>' % esc(ly["caption"])) if ly.get("caption") else "", "".join(boxes)))
    out.append('<div class="stkn">層與層之間的線只表示分層，不表示每個方塊互相連接；實際依賴在下方詳細圖。虛線框＝尚未做。</div></div>')
    return "".join(out)


VER_ZH = {"VERIFIED": "已驗證", "PARTIAL": "部分驗證", "UNVERIFIED": "未驗證", "UNKNOWN": "驗證 UNKNOWN", "FAILED": "驗證失敗"}


def _gl(g):
    return '<div class="gl"><b><span class="p%s">%s%s</span>%s</b><div class="s">%s</div></div>' % (
        " blk" if g["blocker"] else "", esc(g["priority"]), "・阻擋" if g["blocker"] else "", esc(g["id"] + " " + g["title"]), esc(g["description"]))


def _runner_tab(A, rn):
    scope = rn["scope"]
    comps = [A.comps[i] for i in scope]
    n = len(comps)
    cnt = lambda f, vals: sum(1 for c in comps if c[f] in vals)
    meter = ('<div class="meter"><div><b>%d</b>個元件</div><div><b>%d</b>已驗證</div><div><b>%d</b>部分驗證</div><div><b>%d</b>已部署到產品</div></div>'
             % (n, cnt("verification_status", ("VERIFIED",)), cnt("verification_status", ("PARTIAL",)),
                cnt("deployment_status", ("DEPLOYED",))))
    def box(c):
        st = [LIFE_ZH.get(c["lifecycle_status"], c["lifecycle_status"]), VER_ZH.get(c["verification_status"], c["verification_status"]), DEP_ZH.get(c["deployment_status"], "")]
        return '<div class="b"><b>%s</b><span class="s">%s</span><span class="st">%s</span></div>' % (esc(c["name"]), esc(c["summary"]), esc(" · ".join(x for x in st if x)))
    def layer(title, style, ids, cap=""):
        return '<div class="ly %s"><h3>%s</h3>%s<div class="bx">%s</div></div>' % (style, esc(title), ('<div class="cap">%s</div>' % esc(cap)) if cap else "", "".join(box(A.comps[i]) for i in ids))
    core = [i for i in scope if i.startswith("cdc.") and i not in ("cdc.js-probe", "cdc.runtime-input-interface", "cdc.fubao-consumer")]
    runner = [i for i in scope if i.startswith("air.") and i != "air.portable-package"]
    pack = [i for i in scope if i in ("air.portable-package", "cdc.runtime-input-interface", "cdc.js-probe", "cdc.fubao-consumer")]
    tgt = "".join(box(A.comps[i]).replace('class="b"', 'class="b nb"') for i in rn.get("target", []))
    gaps = sorted([g for g in A.arch["gaps"] if g.get("status", "OPEN") == "OPEN" and (set(g["components"]) & (set(scope) | set(rn.get("target", [])) | {"sys.cdc", "sys.air"}))],
                  key=lambda g: (not g["blocker"], g["priority"], g["id"]))
    stack = ('<div class="stk">' + layer("Domain Core（規則、skill、eval）", "domain", core) + '<div class="cn"></div>' +
             layer("Runner（任務執行器）", "agent", runner) + '<div class="cn"></div>' +
             layer("打包與驗證可攜性", "ext", pack, "是否真的不綁 Python／Hermes／某家公司的證明") + '<div class="cn"></div>' +
             '<div class="ly target"><h3>產品整合目標</h3><div class="bx">%s</div></div></div>' % tgt)
    intro = ('<div class="card"><h2>%s</h2><p>營建核心提供工種與規則，AIR 負責選擇工具、執行任務和留下回執。'
             '目標是讓產品可以換用其他執行環境，不必依賴 Hermes。</p>'
             '<div class="quick"><a href="#classify">試跑工種分類 →</a><a href="#contract">試跑合約檢查 →</a>'
             '<a href="#inspect">試跑現場查驗 →</a><a href="L3.air-run-lifecycle.html">執行流程圖 →</a></div>'
             '%s<p class="muted">驗證與部署分開計算。各元件的驗證範圍不同，數量無法換算成產品完成率。</p></div>'
             % (esc(rn["title"]), meter))
    proof = ''.join('<div class="gl"><b>%s</b><div class="s">%s</div></div>' %
                    (label, esc(A.comps[key].get("status_basis") or "尚無驗證說明"))
                    for key, label in (("air.runner", "執行器驗收"), ("air.runtime-input", "外部輸入檢查")))
    return (intro + '<div class="row3">%s</div>' % proof +
            '<h2 class="sec">距離產品整合還缺什麼（%d 項）</h2>'
            '<p class="muted">依阻擋與優先度列出開放缺口，尚未核定執行計畫。</p><div class="row3">%s</div>' %
            (len(gaps), "".join(_gl(g) for g in gaps)) +
            '<h2 class="sec">元件分層與整合目標</h2>' + stack)


def _wip_tab(A):
    live = [c for c in A.comps.values() if c["lifecycle_status"] in ("EXPERIMENTAL", "CANDIDATE") and c["kind"] != "subsystem"]
    groups = {}
    for c in live:
        groups.setdefault(c.get("parent") or c["id"], []).append(c)
    secs = []
    for par in sorted(groups):
        pc = A.comps[par]
        items = "".join('<div class="gl"><b>%s</b> <span class="muted">%s · %s · %s</span><div class="s">%s</div></div>' % (
            esc(c["name"]), esc(LIFE_ZH.get(c["lifecycle_status"], "")), esc(VER_ZH.get(c["verification_status"], c["verification_status"])),
            esc(DEP_ZH.get(c["deployment_status"], "")), esc(c["known_limitations"][0] if c["known_limitations"] else c["summary"])) for c in sorted(groups[par], key=lambda c: c["id"]))
        secs.append('<h3 style="font-size:14px;color:#cbd5e1;margin:18px 0 6px">%s</h3><div class="row3">%s</div>' % (esc(pc["name"]), items))
    blk = [g for g in A.arch["gaps"] if g.get("status", "OPEN") == "OPEN" and g["blocker"]]
    p0 = [g for g in A.arch["gaps"] if g.get("status", "OPEN") == "OPEN" and not g["blocker"] and g["priority"] == "P0"]
    return ('<div class="card"><b>進行中的工作與待解問題</b><p class="muted" style="margin:6px 0 0">先列出阻擋進度或最優先處理的問題，再按系統列出實驗中與候選的元件。</p></div>'
            '<h2 class="sec">阻擋進度或優先級為 P0</h2><div class="row3">%s</div><h2 class="sec">實驗中／候選（%d 項）</h2>%s') % (
        "".join(_gl(g) for g in blk + p0), len(live), "".join(secs))


def _home(A):
    left = "".join(_home_item(A, cid, lk) for cid, lk in HOME_LEFT)
    cons_view = A.views["L1.cdc"]
    groups = {g["id"]: g["members"] for g in cons_view["groups"]}
    core = groups["core"]
    ext = [m for m in groups["cons"] if not m.startswith("fubao.")]
    ext += [c["id"] for c in A.comps.values() if c["layer"] == "domain-intelligence" and not c["id"].startswith(("cdc.", "sys.cdc")) and c["id"] not in ext]
    order_core = ["cdc.skills", "cdc.rule-assets", "cdc.evals", "cdc.runner", "cdc.js-probe"]
    core = [x for x in order_core if x in core] + [x for x in core if x not in order_core]
    right = ('<h3>已拆分出來的核心（營建 skill、規則、驗證）</h3>' + "".join(_home_item(A, x, kids=False) for x in core) +
             '<h3>延伸：誰在用它、往哪接</h3>' + "".join(_home_item(A, x, kids=False) for x in ext))
    tgt = [c for c in A.comps.values() if c["lifecycle_status"] in ("PROPOSED", "APPROVED") and c["layer"] != "external"]
    tgt_html = "".join(_home_item(A, c["id"], kids=False) for c in sorted(tgt, key=lambda c: c["id"]))
    sysc = A.comps["sys.cdc"]
    html = ('<div class="two"><div class="pan mini"><div class="eyebrow">INTERNAL R&amp;D</div><h2>Mac mini 現在在做什麼</h2>'
            '<div class="sub">內部研發與實驗環境；實線圓點＝實際運作中</div>%s</div>'
            '<div class="pan cdc"><div class="eyebrow">DOMAIN SKILLS</div><h2>Construction Domain Core</h2>'
            '<div class="sub">%s（全部仍是候選，尚無核准的真實規則）</div>%s</div></div>'
            '<div class="pan dash"><div class="eyebrow">NOT BUILT YET</div><h2 style="font-size:17px">尚未做（目標・提案中）</h2>'
            '<div class="sub">這些還不存在，只是提案</div>%s</div>') % (left, esc(sysc["summary"]), right, tgt_html)
    return html


def _page(meta, title, body, active=None, extra_head=""):
    nav = "".join('<a href="%s"%s>%s</a>' % (h, ' style="border-color:#22d3ee;color:#22d3ee"' if h == active else "", esc(t)) for h, t in NAV)
    head = ('<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            '<meta name="robots" content="noindex,nofollow"><title>%s</title><style>%s%s</style></head><body>'
            % (esc(title + " · " + meta["title"]), CSS, PAGE_CSS + (guide.STYLE if active == "index.html" else "")))
    if active != "index.html":
        body = ('<nav>%s</nav><header><h1>%s</h1><div class="meta">Architecture <b>v%s</b> · 更新 <b>%s</b> · Evidence cutoff <b>%s</b></div></header>'
                '<main>%s</main>' % (nav, esc(title), esc(meta["architecture_version"]),
                                     esc(meta["last_updated"]), esc(meta["evidence_cutoff"]), body))
    return head + body + HL_JS + '</body></html>'


def _minileg():
    items = [("live-verified", "運作＋已驗證"), ("live-unverified", "運作／驗證不完整"), ("lab-verified", "Lab 內驗證"),
             ("built-unverified", "未驗證"), ("unknown", "UNKNOWN"), ("proposed", "目標（虛線）")]
    return '<div class="minileg">%s<span>實線＝現行 · 虛線＝尚未實作 · <a href="legend.html" style="color:#22d3ee">完整圖例</a></span></div>' % "".join(
        "<span>%s%s</span>" % (_dot(k), esc(t)) for k, t in items)


def build_report(A, state_delta, change_res, adrs, root):
    """Returns (pages{filename: html}, per_view_svgs{vid: svg}, manifest). Standalone SVGs are full; page SVGs are compact."""
    meta = A.arch["meta"]
    svgs, pages, manifest_views = {}, {}, {}
    link_file = lambda vid: "svg/%s.svg" % vid
    link_page = lambda vid: "%s.html" % vid
    by_level = {}
    for vid, v in A.views.items():
        by_level.setdefault(v["level"], []).append(vid)
    for vid, v in A.views.items():
        chipc = {"CURRENT": "cur", "TARGET": "tgt", "CHANGE": "chg"}[v["state"]]
        spec = v.get("edges") or {}
        badges = "all" if (v["type"] == "flow" or spec.get("sequence")) else "hover"
        if v["type"] == "compare":
            body = _compare_html(A, v)
            manifest_views[vid] = hashlib.sha256(body.encode("utf-8")).hexdigest()
            diagram = body
            extra = ""
        else:
            override = change_res if v["type"] == "change" else None
            res = override or A.resolve_view(vid)
            ctx_full = {"meta": meta, "commits": commits_for(A, res), "link_fn": link_file, "uid": vid.replace(".", "-")}
            svgs[vid] = render_svg(res, ctx_full)
            manifest_views[vid] = hashlib.sha256(svgs[vid].encode("utf-8")).hexdigest()
            ctx_c = {"meta": meta, "commits": [], "link_fn": link_page, "uid": vid.replace(".", "-"), "compact": True, "badges": badges}
            inline = render_svg(res, ctx_c)
            hint = ("<div class='hint'>點（或滑過）方塊：只亮出與它相連的線。有「展開」的子系統方塊可點進下一層。手機可左右滑動。</div>"
                    if badges == "hover" else "<div class='hint'>編號＝步驟／依賴順序，對應下方表格。手機可左右滑動。</div>")
            diagram = hint + '<div class="svgwrap">%s</div>' % inline
            extra = _edge_table(res) + (_comp_cards(A, res) if v["type"] != "change" else _change_table(state_delta))
        notes = ("<ul class=tight>%s</ul>" % "".join("<li>%s</li>" % esc(x) for x in v.get("notes", []))) if v.get("notes") else ""
        crumb = '<div class="crumb"><a href="index.html">總覽</a> / %s</div>' % esc(LEVEL_TITLE[v["level"]])
        head = '<span class="chip %s">%s</span><span class="chip">%s</span><span class="muted">%s</span>' % (chipc, esc(v["state"]), esc(v["level"]), esc(v["summary"]))
        body_html = crumb + '<div class="card">%s</div>' % head + _minileg() + diagram + ('<div class="card">%s</div>' % notes if notes else "") + extra
        pages["%s.html" % vid] = _page(meta, v["title"], body_html)
    # ---- landing --------------------------------------------------------------------
    open_gaps = [g for g in A.arch["gaps"] if g.get("status", "OPEN") == "OPEN"]
    unk = sum(1 for c in A.comps.values() if "UNKNOWN" in [c[f] for f in STATUS_FIELDS])
    nums = ('<div class="nums"><div><b>%d</b>元件</div><div><b>%d</b>依賴</div><div><b>%d</b>待解缺口（%d 個阻擋）</div><div><b>%d</b>缺證據（UNKNOWN）</div></div>') % (
        len(A.comps), len(A.deps), len(open_gaps), sum(1 for g in open_gaps if g["blocker"]), unk)
    l0 = A.resolve_view("L0.current")
    l0svg = render_svg(l0, {"meta": meta, "commits": [], "link_fn": link_page, "uid": "home", "compact": True, "badges": "hover"})
    cards = []
    for lv in LEVEL_ORDER:
        vids = [x for x in by_level.get(lv, []) if not (lv == "L0" and x == "L0.current")]
        if not vids:
            continue
        cs = "".join('<a class="vc" href="%s.html"><b>%s</b><span>%s</span></a>' % (esc(x), esc(A.views[x]["title"]), esc(A.views[x]["summary"])) for x in vids)
        cards.append('<h2 class="sec">%s</h2><div class="cards">%s</div>' % (esc(LEVEL_TITLE[lv]), cs))
    more = ('<h2 class="sec">其他</h2><div class="cards">%s</div>') % "".join(
        '<a class="vc" href="%s"><b>%s</b><span>%s</span></a>' % (h, esc(t), esc(d)) for h, t, d in (
            ("rnd.html", "R&D Architecture", "研發模組、共用底層能力與相互關係；成熟度與驗證等級分開標示"),
            ("maturity.html", "Capability Maturity", "每個研發模組與共用能力的成熟度、驗證等級與判定規則"),
            ("glossary.html", "Technology Glossary", "研發模組、共用能力、方法與狀態名詞的中英對照索引"),
            ("gaps.html", "Known Gaps", "已登記的缺口與狀態為 UNKNOWN 的元件"),
            ("components.html", "元件與證據", "全部元件的四種狀態、路徑、commit，以及證據出處"),
            ("decisions.html", "決策 ADR", "架構決策與核准狀態"),
            ("legend.html", "圖例", "顏色、線型、圓點的意思"),
            ("protocol.html", "更新規則", "每次工作結束時怎麼同步這份架構")))
    hm = A.views_doc["home"]
    tab_now = (nums + '<div class="quick"><a href="L1.agent-runtime.html">Agent Harness 架構 →</a>'
               '<a href="L1.mini.html">Mac mini 服務 →</a><a href="CT.current-vs-target.html">現況與目標 →</a>'
               '<a href="CHG.latest.html">版本變更 →</a></div>' + _stack(A, hm) +
               '<details class="card"><summary style="cursor:pointer">展開：Mac mini 各系統細項、營建核心與延伸清單</summary>%s</details>' % _home(A) +
               '<details class="card"><summary style="cursor:pointer">所有詳細架構圖（L0／L1／L2／L3，有線條與編號）</summary>%s%s%s</details>' % (
                   _minileg(), '<div class="hint">點（或滑過）方塊：只亮出與它相連的線。</div><div class="svgwrap">%s</div>' % l0svg, "".join(cards) + more))
    def label(mapping, field):
        return lambda c: esc(mapping.get(c[field], c[field]))

    usage = guide.guide(A, label({**DEP_ZH, "LAB_ONLY": "僅供試跑"}, "deployment_status"),
                        label({**VER_ZH, "UNVERIFIED": "缺少測試紀錄"}, "verification_status"),
                        label(LIFE_ZH, "lifecycle_status"))
    home = guide.landing(A, NAV, [("guide", "使用指南", usage), ("runner", "營建 Runner", _runner_tab(A, hm["runner"])),
                                 ("wip", "待解問題", _wip_tab(A)), ("now", "架構總覽", tab_now)])
    pages["index.html"] = _page(meta, "Agent Harness 進度與使用指南", home, "index.html")
    # ---- reference pages --------------------------------------------------------------
    pages["legend.html"] = _page(meta, "圖例", _legend_html(), "legend.html")
    pages["gaps.html"] = _page(meta, "Known Gaps", _gaps_html(A), "gaps.html")
    pages["components.html"] = _page(meta, "元件與證據", _register_html(A) + _deps_html(A) + _evidence_html(A), "components.html")
    pages["decisions.html"] = _page(meta, "決策 ADR", _adr_html(adrs), "decisions.html")
    pages["protocol.html"] = _page(meta, "更新規則", _protocol_html(), "protocol.html")
    pages["rnd.html"] = _page(meta, "R&D Architecture — 研發模組與共用底層能力", _rnd_html(A, link_page), "rnd.html")
    pages["maturity.html"] = _page(meta, "Capability Maturity — 能力成熟度與驗證等級", _maturity_html(A), "maturity.html")
    pages["glossary.html"] = _page(meta, "Technology Glossary — 技術名詞索引", _glossary_html(A), "glossary.html")
    for name, text in list(pages.items()) + [("svg/%s.svg" % k, v) for k, v in svgs.items()]:
        if P.find_local_paths(text):  # fail closed: a published page never carries a local location
            raise RuntimeError("generated %s contains a local filesystem path" % name)
    manifest = {"architecture_version": meta["architecture_version"], "last_updated": meta["last_updated"],
                "evidence_cutoff": meta["evidence_cutoff"], "views": manifest_views,
                "pages": {k: hashlib.sha256(v.encode("utf-8")).hexdigest() for k, v in sorted(pages.items())},
                "counts": {"components": len(A.comps), "dependencies": len(A.deps), "evidence": len(A.ev)}}
    return pages, svgs, manifest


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
            '<li><b>After</b>：依實際程式與執行證據寫 patch（不直接編輯 architecture.json）→ <span class="mono">arch.py apply --base &lt;hash&gt; --patch &lt;檔&gt;</span>（驗證＋重生成＋Delta，有結構變更才升版）。</li>'
            '<li>沒有架構變化 → 只回報 <b>ARCHITECTURE_UNCHANGED</b>；同步失敗 → <b>ARCHITECTURE_SYNC_FAILED</b>，不得假裝已同步。</li>'
            '<li><b>研發輪次結案</b>：檢查 R&amp;D Catalog（成熟度、驗證等級、凍結版本、上下游、名詞）是否需要更新；需要就走同一套 patch 流程。'
            '任務指示說不發 Architecture 或要等核可時，只產生並驗證 patch，回報 <b>ARCHITECTURE_SYNC_PENDING_APPROVAL</b>，不自行發布。</li>'
            '<li>公開內容不放本機路徑：位置寫 <span class="mono">LOCAL_ONLY</span>，實際路徑只存在本機的 <span class="mono">.local-refs.json</span>。</li></ol></div></section>')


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


def _deps_html(A):
    rows = []
    for did, d in sorted(A.deps.items()):
        s, t = A.comps[d["source"]], A.comps[d["target"]]
        arrow = {"SOURCE_TO_TARGET": "→", "TARGET_TO_SOURCE": "←", "BIDIRECTIONAL": "↔"}[d["direction"]]
        rows.append("<tr><td class=mono>%s</td><td>%s %s %s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (
            esc(did), esc(s["name"]), arrow, esc(t["name"]), esc(d["flow"]), esc(d["type"] + " · " + d["access"]),
            esc(d["trust_boundary"]), esc(d["status"] + ("（虛線）" if d["status"] != "CURRENT" else ""))))
    return ('<section id="deps"><h2>全部依賴（%d）</h2><div class="card"><p class="muted">圖上只畫主要關係；這裡是完整清單。箭頭＝資料或指令流向。</p><div class="tw"><table><tr><th>ID</th><th>來源 ↔ 目標</th><th>流向內容</th><th>類型 · R/W</th><th>信任邊界</th><th>狀態</th></tr>%s</table></div></div></section>') % (len(rows), "".join(rows))


def _evidence_html(A):
    rows = "".join("<tr><td class=mono>%s</td><td>%s</td><td>%s</td><td class=mono>%s</td><td>%s</td><td>%s</td></tr>" % (
        esc(e["id"]), esc(e["kind"]), esc(e["title"]), esc(e["ref"]), esc(e["date"] + " " + e["basis"]), esc(e["underlying_access"])) for e in A.arch["evidence"])
    return ('<section id="evidence"><h2>證據清單</h2><div class="card"><p class="muted">只列出處與日期，不含內容。LOCAL_ONLY＝原始資料只留在 Mac mini，不外傳。</p><div class="tw"><table><tr><th>ID</th><th>類型</th><th>標題</th><th>位置</th><th>日期／依據</th><th>原始資料</th></tr>%s</table></div></div></section>') % rows


# ---------------------------------------------------------------- R&D catalog pages ----
CAT_ZH = {"LAB": "整合實驗室", "MODULE": "研發模組", "SHARED_CAPABILITY": "共用底層能力（規劃）"}
TERM_ZH = {"CAPABILITY": "能力", "METHOD": "方法", "STATUS": "狀態", "METRIC": "指標", "CONTRACT": "契約", "MODULE": "模組"}
MAT_DEF = (("PLANNED", "規劃中：只有任務書或設計，沒有程式。"),
           ("IN_PROGRESS", "研發中：輪次進行中，結果未凍結。"),
           ("PROTOTYPE", "原型：程式存在、可在本機重現；凍結的研發原型停在這一級，不代表上線。"),
           ("DEPLOYED", "已部署：在預定環境實際運作，且有部署證據。"))
VER_DEF = (("NOT_VERIFIED", "未驗證：沒有可重現的驗收結果，或只有程式測試、沒有能力層級的驗證基準。"),
           ("SYNTHETIC_VERIFIED", "合成資料驗證：以合成資料（必要時加公開資料集）跑過凍結的自動化驗收；沒有人逐項確認輸出。"),
           ("HUMAN_VERIFIED", "人工驗證：具名的人逐項確認過輸出，並有紀錄（HUMAN_DECISION 證據）。"),
           ("PRODUCTION_VERIFIED", "正式環境驗證：已部署，並在正式環境以實際事件驗證。"))
CAT_RULES = ("凍結（FROZEN）的研發原型不得標為 DEPLOYED 或 PRODUCTION_VERIFIED。",
             "提案中（PROPOSED／APPROVED）的能力只能標 PLANNED 或 IN_PROGRESS。",
             "PLANNED 不得有實作；PROTOTYPE 必須有實作且未部署。",
             "SYNTHETIC_VERIFIED 以上需要測試證據；HUMAN_VERIFIED 需要人工確認紀錄；PRODUCTION_VERIFIED 需要部署且驗證完成。",
             "成熟度與驗證等級分開記錄，不合併成一個分數；驗證等級要列出所依據的證據（verified_by）。",
             "共用能力的等級以實作它的模組中最低的一個為上限；規劃中的承接模組另列「規劃納入」，不算實作。",
             "以上規則由 arch.py validate 檢查，違反就無法同步。")


def _badge(text, kind):
    col = {"mat": "#60a5fa", "ver": "#34d399", "life": "#94a3b8", "plan": "#a78bfa"}[kind]
    return '<span class="chip" style="border-color:%s;color:%s">%s</span>' % (col, col, esc(text))


def _upstream_downstream(A, cid):
    """upstream = what this item uses or reads; downstream = what uses it or receives its output."""
    produce = ("writes", "produces", "exports", "notifies", "triggers", "deploys")
    up, down = [], []
    for d in A.deps.values():
        if cid not in (d["source"], d["target"]):
            continue
        other = d["target"] if d["source"] == cid else d["source"]
        src_is_upstream = d["type"] in produce
        if (d["source"] == cid) == src_is_upstream:
            down.append((other, d))
        else:
            up.append((other, d))
    return up, down


def _rel_list(A, items):
    if not items:
        return '<span class="muted">—</span>'
    out = []
    for other, d in sorted(items, key=lambda x: x[0]):
        c = A.comps[other]
        name = ('<a href="#%s" style="color:#e2e8f0">%s</a>' % (esc(other), esc(c["name"]))) if c.get("catalog") else esc(c["name"])
        st = "" if d["status"] == "CURRENT" else '<span class="tag">%s</span>' % ("規劃" if d["status"] == "PROPOSED" else "已核准")
        out.append("<li>%s%s — <span class=\"muted\">%s</span></li>" % (name, st, esc(d["flow"])))
    return '<ul class="tight">%s</ul>' % "".join(out)


def _rnd_card(A, cid):
    c = A.comps[cid]
    cat = c["catalog"]
    up, down = _upstream_downstream(A, cid)
    rounds = "".join("<li>%s：%s%s%s</li>" % (esc(r["round"]), esc(r["status"]), (" · tag <span class=mono>%s</span>" % esc(r["tag"])) if r.get("tag") else "",
                                              (" · <span class=mono>%s</span>" % esc(r["commit"][:7])) if r.get("commit") else "") for r in cat.get("rounds", []))
    terms = "、".join('<a href="glossary.html#%s" style="color:#22d3ee">%s</a>' % (esc(t), esc(A.terms[t]["zh"])) for t in cat.get("terms", []) if t in A.terms)
    badges = (_badge(MATURITY_ZH[cat["maturity"]] + " " + cat["maturity"], "plan" if cat["maturity"] in ("PLANNED", "IN_PROGRESS") else "mat") +
              _badge(VERIFICATION_LEVEL_ZH[cat["verification_level"]] + " " + cat["verification_level"], "ver") +
              _badge(LIFE_ZH.get(c["lifecycle_status"], c["lifecycle_status"]), "life"))
    return ('<div class="card" id="%s"><div style="display:flex;flex-wrap:wrap;gap:8px;align-items:baseline"><b style="font-size:16px;color:#f8fafc">%s（%s）</b>'
            '<span style="color:#cbd5e1">%s</span></div><div style="margin:6px 0">%s</div>'
            '<p style="margin:4px 0">%s</p>%s'
            '<div class="two" style="margin:8px 0"><div><h3>上游（它使用或讀取的）</h3>%s</div><div><h3>下游（使用它或接收產出的）</h3>%s</div></div>'
            '<h3>驗證依據</h3><p class="muted" style="margin:2px 0">%s</p>%s%s%s</div>') % (
        esc(cid), esc(cat["name_en"]), esc(cat["abbr"]), esc(cat["name_zh"]), badges, esc(cat["scope"]),
        ('<p class="muted" style="margin:2px 0">不負責：%s</p>' % esc(cat["out_of_scope"])) if cat.get("out_of_scope") else "",
        _rel_list(A, up), _rel_list(A, down), esc(cat["basis"]),
        ('<h3>研發輪次</h3><ul class="tight">%s</ul>' % rounds) if rounds else "",
        ('<h3>已知限制</h3><ul class="tight">%s</ul>' % "".join("<li>%s</li>" % esc(x) for x in c["known_limitations"][:4])) if c["known_limitations"] else "",
        ('<p class="muted" style="margin:8px 0 0">相關名詞：%s</p>' % terms) if terms else "")


def _rnd_html(A, link_page):
    from .render import render_svg
    ids = A.catalog
    vid = next((v for v in A.views if v.startswith("L1.rnd")), None)
    diagram = ""
    if vid:
        res = A.resolve_view(vid)
        svg = render_svg(res, {"meta": A.arch["meta"], "commits": [], "link_fn": link_page, "uid": "rnd", "compact": True, "badges": "hover"})
        diagram = ('<h2 class="sec">關聯圖</h2>%s<div class="hint">實線＝已發生的關係（有證據）；虛線＝規劃中。點方塊只亮出相連的線。'
                   '<a href="%s.html" style="color:#22d3ee">完整視圖與依賴表 →</a></div><div class="svgwrap">%s</div>') % (_minileg(), esc(vid), svg)
    counts = {}
    for cid in ids:
        k = A.comps[cid]["catalog"]["maturity"]
        counts[k] = counts.get(k, 0) + 1
    nums = '<div class="nums">%s</div>' % "".join('<div><b>%d</b>%s</div>' % (counts.get(m, 0), esc(MATURITY_ZH[m])) for m in MATURITY)
    secs = []
    for cat in ("LAB", "MODULE", "SHARED_CAPABILITY"):
        members = sorted((x for x in ids if A.comps[x]["catalog"]["category"] == cat), key=lambda x: A.comps[x]["catalog"]["name_en"].lower())
        if members:
            secs.append('<h2 class="sec">%s（%d）</h2>%s' % (esc(CAT_ZH[cat]), len(members), "".join(_rnd_card(A, x) for x in members)))
    intro = ('<div class="card"><p style="margin:0 0 6px">這一頁整理 2026-12-17 起的研發模組、整合實驗室與規劃中的共用底層能力，'
             '以及它們之間的關係。既有正式環境架構不在這裡改動，請看<a href="index.html" style="color:#22d3ee">總覽</a>。</p>'
             '<p class="muted" style="margin:0">每個項目分開標示兩件事：<b>成熟度</b>（做到哪裡）與<b>驗證等級</b>（用什麼證明）。'
             '研發原型都只在本機、只用合成或離線資料執行；「凍結」表示該輪結果不再修改，不代表上線。'
             '定義見 <a href="maturity.html" style="color:#22d3ee">能力成熟度</a>，名詞見 <a href="glossary.html" style="color:#22d3ee">技術名詞</a>。</p>%s</div>') % nums
    return intro + diagram + "".join(secs)


def _maturity_html(A):
    defs = ('<div class="two"><div class="card"><h3>成熟度（做到哪裡）</h3><div class="tw"><table>%s</table></div></div>'
            '<div class="card"><h3>驗證等級（用什麼證明）</h3><div class="tw"><table>%s</table></div></div></div>') % (
        "".join("<tr><td class=mono>%s</td><td>%s</td></tr>" % (esc(k), esc(v)) for k, v in MAT_DEF),
        "".join("<tr><td class=mono>%s</td><td>%s</td></tr>" % (esc(k), esc(v)) for k, v in VER_DEF))
    rules = '<div class="card"><h3>判定規則</h3><ul class="tight">%s</ul></div>' % "".join("<li>%s</li>" % esc(r) for r in CAT_RULES)

    def row(name, link, m, v, life, kind):
        cells = "".join('<td style="text-align:center">%s</td>' % ("●" if m == x else "") for x in MATURITY)
        return '<tr><td>%s</td><td>%s</td>%s<td>%s</td><td>%s</td></tr>' % (
            ('<a href="%s" style="color:#e2e8f0">%s</a>' % (link, esc(name))), esc(kind), cells, esc(VERIFICATION_LEVEL_ZH[v] + " " + v), esc(life))
    rows = []
    for cid in sorted(A.catalog, key=lambda x: (MATURITY.index(A.comps[x]["catalog"]["maturity"]) * -1, A.comps[x]["catalog"]["name_en"].lower())):
        c = A.comps[cid]
        cat = c["catalog"]
        rows.append(row("%s（%s）" % (cat["name_en"], cat["abbr"]), "rnd.html#" + cid, cat["maturity"], cat["verification_level"],
                        LIFE_ZH.get(c["lifecycle_status"], c["lifecycle_status"]), CAT_ZH[cat["category"]]))
    caps = sorted((t for t in A.terms.values() if t["category"] == "CAPABILITY"), key=lambda t: (MATURITY.index(t["maturity"]) * -1, t["term"].lower()))
    def impl(t):
        parts = []
        if t.get("components"):
            parts.append("已實作於 " + "、".join(A.comps[c]["name"] for c in t["components"] if c in A.comps))
        if t.get("planned_in"):
            parts.append("規劃納入 " + "、".join(A.comps[c]["name"] for c in t["planned_in"] if c in A.comps))
        return "；".join(parts)
    crow = [row("%s｜%s" % (t["term"], t["zh"]), "glossary.html#" + t["id"], t["maturity"], t["verification_level"], impl(t), "共用能力")
            for t in caps]
    head = "<tr><th>項目</th><th>類別</th>%s<th>驗證等級</th><th>生命週期／實作</th></tr>" % "".join("<th>%s</th>" % esc(MATURITY_ZH[m]) for m in MATURITY)
    return (defs + rules + '<h2 class="sec">研發模組（%d）</h2><div class="card"><div class="tw"><table>%s%s</table></div></div>'
            '<h2 class="sec">共用能力（%d）</h2><div class="card"><p class="muted" style="margin:0 0 6px">能力的等級以已實作它的模組中最低的一個為上限；「規劃納入」的模組尚未實作，不計入。</p>'
            '<div class="tw"><table>%s%s</table></div></div>') % (len(rows), head, "".join(rows), len(crow), head, "".join(crow))


def _glossary_html(A):
    entries = []
    for cid in A.catalog:
        c = A.comps[cid]
        cat = c["catalog"]
        entries.append({"id": cid, "term": cat["name_en"], "abbr": cat["abbr"], "zh": cat["name_zh"], "category": "MODULE",
                        "definition": cat["scope"], "link": "rnd.html#" + cid, "components": [], "related": cat.get("terms", []),
                        "maturity": cat["maturity"], "verification_level": cat["verification_level"]})
    for t in A.terms.values():
        entries.append(dict(t, link=None))
    entries.sort(key=lambda e: e["term"].lower())
    letters = sorted(set(e["term"][0].upper() for e in entries))
    idx = " ".join('<a href="#L-%s" style="color:#22d3ee;margin-right:6px">%s</a>' % (esc(l), esc(l)) for l in letters)
    by_cat = {}
    for e in entries:
        by_cat[e["category"]] = by_cat.get(e["category"], 0) + 1
    cats = "　".join("%s %d" % (esc(TERM_ZH[k]), v) for k, v in sorted(by_cat.items()))
    out, cur = [], None
    for e in entries:
        l = e["term"][0].upper()
        if l != cur:
            out.append('<h2 class="sec" id="L-%s">%s</h2>' % (esc(l), esc(l)))
            cur = l
        rel = []
        for cid in e.get("components", []):
            if cid in A.comps:
                c = A.comps[cid]
                rel.append('<a href="rnd.html#%s" style="color:#22d3ee">%s</a>' % (esc(cid), esc(c["name"])) if c.get("catalog") else esc(c["name"]))
        plan = []
        for cid in e.get("planned_in", []):
            if cid in A.comps:
                plan.append('<a href="rnd.html#%s" style="color:#a78bfa">%s</a>' % (esc(cid), esc(A.comps[cid]["name"])))
        if plan:
            rel.append("規劃納入 " + "、".join(plan))
        for t in e.get("related", []):
            if t in A.terms:
                rel.append('<a href="#%s" style="color:#22d3ee">%s</a>' % (esc(t), esc(A.terms[t]["term"])))
        lvl = ""
        if e.get("maturity"):
            lvl = _badge(MATURITY_ZH[e["maturity"]] + " " + e["maturity"], "plan" if e["maturity"] in ("PLANNED", "IN_PROGRESS") else "mat") + \
                  _badge(VERIFICATION_LEVEL_ZH[e["verification_level"]] + " " + e["verification_level"], "ver")
        title = esc(e["term"]) + ("（%s）" % esc(e["abbr"]) if e.get("abbr") else "")
        if e.get("link"):
            title = '<a href="%s" style="color:#f8fafc">%s</a>' % (e["link"], title)
        out.append('<div class="gl" id="%s"><b>%s</b> <span style="color:#cbd5e1">%s</span> <span class="tag">%s</span> %s'
                   '<div class="s">%s</div>%s</div>' % (
                       esc(e["id"]), title, esc(e["zh"]), esc(TERM_ZH[e["category"]]), lvl, esc(e["definition"]),
                       ('<div class="s">相關：%s</div>' % "、".join(rel)) if rel else ""))
    return ('<div class="card"><p style="margin:0 0 6px">研發模組、共用能力、方法、狀態與指標的中英對照。共 %d 條（%s）。</p>'
            '<div>%s</div></div><div class="row3">%s</div>') % (len(entries), cats, idx, "".join(out))
