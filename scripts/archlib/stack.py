"""Layered HTML diagram (view type "stack"): full-width bands, optional cross-cutting rails.

views.json only says which components stand behind a box. Every status word and colour is derived here from
architecture.json. An item with `components: []` has nothing behind it and is always drawn as not built.
"""
import re

from .model import MATURITY_ZH, VERIFICATION_LEVEL_ZH
from .render import esc

DEP = {"DEPLOYED": "已部署", "MIXED": "部分部署", "LAB_ONLY": "僅在 Lab", "NOT_DEPLOYED": "尚未部署", "UNKNOWN": "部署狀態未確認"}
VER = {"VERIFIED": "已驗證", "PARTIAL": "部分驗證", "UNVERIFIED": "未驗證", "UNKNOWN": "驗證未確認", "FAILED": "驗證失敗"}
ORDER = ("live", "lab", "ext", "unknown", "plan")
TONE_ZH = {"live": "已部署", "lab": "研發原型／Lab", "ext": "既有外部系統", "unknown": "狀態未確認", "plan": "尚未做"}


def items(view):
    """Every box of a stack view, bands first."""
    return [i for b in view.get("bands", []) + view.get("rails", []) for i in b.get("items", [])]


def component_ids(view):
    out = list(view.get("subject", []))
    for b in view.get("bands", []) + view.get("rails", []):
        out += b.get("components", [])
    return out + [c for i in items(view) for c in i.get("components", [])]


def status(A, cid):
    """(tone, words) of one component."""
    c, e = A.comps[cid], A.eff(cid)
    cat = c.get("catalog")
    if cat:
        if cat["maturity"] in ("PLANNED", "IN_PROGRESS"):
            return "plan", MATURITY_ZH[cat["maturity"]]
        return ("live" if cat["maturity"] == "DEPLOYED" else "lab",
                "%s・%s" % (MATURITY_ZH[cat["maturity"]], VERIFICATION_LEVEL_ZH[cat["verification_level"]]))
    dep, ver = e["deployment_status"], e["verification_status"]
    if e["implementation_status"] == "NOT_APPLICABLE" and dep == "NOT_APPLICABLE":
        return "ext", "既有系統"
    if e["implementation_status"] == "NOT_STARTED":
        return "plan", "尚未實作"
    if dep == ver == "UNKNOWN":
        return "unknown", "狀態未確認"
    tone = {"DEPLOYED": "live", "MIXED": "live", "UNKNOWN": "unknown"}.get(dep, "lab")
    return tone, "・".join(x for x in (DEP.get(dep), VER.get(ver)) if x)


def summary(A, ids):
    """One tone and one status line for a box; the least advanced component decides the tone."""
    if not ids:
        return "plan", "尚未建立"
    st = [status(A, i) for i in ids]
    words = list(dict.fromkeys(w for _, w in st))
    return max((t for t, _ in st), key=ORDER.index), "／".join(words)


def _box(A, item):
    tone, words = summary(A, item["components"]) if "components" in item else ("none", "")
    name = esc(item["label"])
    if item.get("href"):
        name = '<a href="%s">%s</a>' % (esc(item["href"]), name)
    return '<div class="sx-i t-%s"><b>%s</b>%s%s</div>' % (
        tone, name, '<span>%s</span>' % esc(item["note"]) if item.get("note") else "",
        '<em>%s</em>' % esc(words) if words else "")


def _band(A, b):
    tone, words = summary(A, b["components"]) if "components" in b else ("", "")
    head = '<h3>%s%s%s</h3>' % (esc(b["title"]), '<i class="sx-b">%s</i>' % esc(b["badge"]) if b.get("badge") else "",
                               '<em class="t-%s">%s</em>' % (tone, esc(words)) if words else "")
    return '<div class="sx-l c-%s">%s%s%s%s</div>' % (
        esc(b["style"]), head, '<p>%s</p>' % esc(b["caption"]) if b.get("caption") else "",
        '<div class="sx-g">%s</div>' % "".join(_box(A, i) for i in b["items"]) if b.get("items") else "",
        '<ul>%s</ul>' % "".join("<li>%s</li>" % esc(x) for x in b["points"]) if b.get("points") else "")


def html(A, view):
    """Bands top to bottom. `arrows: false` = a list of groups, not a flow; a band with style "gap" is not part of the flow either."""
    out = []
    for n, b in enumerate(view["bands"]):
        if n:
            out.append('<div class="sx-s"></div>' if not view.get("arrows", True) or b["style"] == "gap" else '<div class="sx-a" aria-hidden="true">↓</div>')
        out.append(_band(A, b))
    rails = "".join(_band(A, b) for b in view.get("rails", []))
    body = '<div class="sx-m">%s</div>' % "".join(out)
    if rails:
        body = '<div class="sx-w">%s<aside><p class="sx-r">%s</p>%s</aside></div>' % (body, esc(view.get("rails_title", "跨層")), rails)
    seen = {summary(A, i["components"])[0] for i in items(view) if "components" in i}
    legend = "".join('<span class="t-%s">%s</span>' % (t, TONE_ZH[t]) for t in ORDER if t in seen)
    subj = view.get("subject")
    state = '<div class="sx-k">%s%s</div>' % ("目前狀態：%s　" % esc(summary(A, subj)[1]) if subj else "", legend)
    return '<div class="sx">%s%s</div>' % (state, body)


def _notes(view):
    return '<ul class="sx-n">%s</ul>' % "".join("<li>%s</li>" % esc(x) for x in view["notes"]) if view.get("notes") else ""


def front(A):
    """The front page: one tab per `tab` name, in the order the views are listed. Without JavaScript every tab shows."""
    tabs = {}
    for v in A.views.values():
        if v.get("tab"):
            tabs.setdefault(v["tab"], []).append(v)
    key = {t: re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-") for t in tabs}
    bar = "".join('<a role="tab" id="tab-%s" aria-controls="%s" href="#%s">%s</a>' % (key[t], key[t], key[t], esc(t)) for t in tabs)
    panels = "".join('<div role="tabpanel" id="%s" aria-labelledby="tab-%s">%s</div>' % (key[t], key[t], "".join(
        '<section class="sx-c" id="%s"><h2>%s</h2><p>%s</p>%s%s<a href="%s.html">元件、版本與限制 →</a></section>' % (
            esc(v["id"].replace(".", "-")), esc(v["title"]), esc(v["summary"]), html(A, v), _notes(v), esc(v["id"]))
        for v in views)) for t, views in tabs.items())
    return '<div class="tabs" role="tablist">%s</div>%s%s' % (bar, panels, SCRIPT)


SCRIPT = """<script>(function(){
const tabs=[...document.querySelectorAll('[role=tab]')],id=t=>t.getAttribute('aria-controls');
function show(){
  const h=location.hash.slice(1),cur=tabs.find(t=>id(t)===h)||tabs[0];
  tabs.forEach(t=>{const on=t===cur;t.setAttribute('aria-selected',on);t.tabIndex=on?0:-1;document.getElementById(id(t)).hidden=!on});
}
tabs.forEach((t,i)=>{
  t.addEventListener('click',e=>{e.preventDefault();history.replaceState(null,'','#'+id(t));show()});
  t.addEventListener('keydown',e=>{
    const d={ArrowRight:1,ArrowLeft:-1}[e.key];
    if(d){e.preventDefault();const n=tabs[(i+d+tabs.length)%tabs.length];n.focus();n.click()}
    else if(e.key===' '){e.preventDefault();t.click()}
  });
});
addEventListener('hashchange',show);show();
})();</script>"""

STYLE = """
.tabs{display:flex;gap:28px;border-bottom:1px solid #29384e}.tabs a{padding:12px 4px;font-size:18px;font-weight:600;color:#a8b7cd;text-decoration:none;border-bottom:3px solid transparent}
.tabs a[aria-selected=true]{color:#5eead4;border-color:currentColor}
.sx-c{margin:28px 0 44px}.sx-c>h2{font-size:25px;margin:0;color:#f8fafc}.sx-c>p{color:#a8b7cd;margin:4px 0 12px}
.sx-n{color:#a8b7cd;font-size:13px;margin:12px 0;padding-left:20px}
.sx{--live:#34d399;--lab:#60a5fa;--ext:#94a3b8;--unknown:#fbbf24;--plan:#a78bfa}
.sx .t-live{--t:var(--live)}.sx .t-lab{--t:var(--lab)}.sx .t-ext{--t:var(--ext)}.sx .t-unknown{--t:var(--unknown)}.sx .t-plan{--t:var(--plan)}
.sx-k{display:flex;flex-wrap:wrap;gap:4px 16px;font-size:13px;color:#cbd5e1;margin:0 0 10px}
.sx-k span:before{content:"";display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:6px;border:1.5px solid var(--t)}
.sx-k .t-plan:before{border-style:dashed}
.sx-w{display:grid;grid-template-columns:minmax(0,1fr) 270px;gap:22px}.sx-m{min-width:0}
.sx-l{border:1px solid #2b3b54;border-radius:14px;padding:13px 16px;background:#101b2d}
.sx-l h3{display:flex;flex-wrap:wrap;align-items:center;gap:4px 10px;margin:0;font-size:16px;color:#f1f5f9}
.sx-l p{margin:2px 0 0;font-size:13px;color:#a8b7cd}
.sx em{font-style:normal;font-size:11.5px;color:var(--t)}.sx-l h3 em{font-weight:500}
.sx-b{font:600 11.5px/1 system-ui;color:#6ee7b7;background:#14392f;border-radius:999px;padding:5px 9px;margin-left:auto}
.sx-g{display:grid;grid-template-columns:repeat(auto-fit,minmax(118px,1fr));gap:8px;margin-top:10px}
.sx-i{border:1px solid #33445f;border-radius:10px;padding:8px 6px;text-align:center;background:#16233a;min-width:0}
.sx-i.t-live,.sx-i.t-lab,.sx-i.t-unknown{border-color:var(--t)}.sx-i.t-plan{border:1px dashed var(--t);background:none}
.sx-i b,.sx-i span,.sx-i em{display:block}.sx-i b{font-size:14px;color:#f1f5f9}.sx-i b a{color:inherit;border-bottom:1px dotted #64748b}
.sx-i span{font-size:12px;line-height:1.45;color:#a8b7cd}.sx-i em{margin-top:3px}
.sx-l ul{margin:6px 0 0;padding-left:20px;font-size:14px;color:#d3deec}
.sx-a{text-align:center;color:#7f93ae;line-height:24px}.sx-s{height:12px}
.c-blue{background:#13294a;border-color:#31568c}.c-green{background:#0f3029;border-color:#2c7a64}
.c-hero{background:#0e3a30;border:2px solid #34d399}.c-hero h3{font-size:20px}.c-loop{background:#0d1f22;border:1.5px solid #34d399}
.c-dark{background:#0b1322}.c-human{background:#33291a;border-color:#a47a35}.c-human h3{color:#fcd9a0}
.c-gap{background:none;border:1px dashed #6d5fa0}.c-gap h3{color:#c4b5fd}
.sx aside .sx-l{margin-bottom:14px}.sx aside .sx-g{grid-template-columns:1fr}.sx-r{margin:0 0 8px;font-size:13px;font-weight:600;color:#a8b7cd}
@media(max-width:900px){.sx-w{grid-template-columns:minmax(0,1fr)}}
@media(max-width:480px){.sx-l{padding:11px}.sx-g{grid-template-columns:repeat(2,minmax(0,1fr))}.sx-c>h2{font-size:21px}}
"""
