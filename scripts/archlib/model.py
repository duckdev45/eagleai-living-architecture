"""Load, index and resolve the architecture data. Pure functions; no I/O except loading files."""
import glob
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

NON_CURRENT_LIFE = ("PROPOSED", "APPROVED", "REMOVED")
LEVEL_ORDER = ["L0", "L1", "L2", "L3", "CT", "CHANGE"]
STATUS_FIELDS = ("implementation_status", "verification_status", "deployment_status", "lifecycle_status")
# R&D catalog: two separate ladders (never merged into one score). Order = how far the item has come.
MATURITY = ("PLANNED", "IN_PROGRESS", "PROTOTYPE", "DEPLOYED")
VERIFICATION_LEVEL = ("NOT_VERIFIED", "SYNTHETIC_VERIFIED", "HUMAN_VERIFIED", "PRODUCTION_VERIFIED")
MATURITY_ZH = {"PLANNED": "規劃中", "IN_PROGRESS": "研發中", "PROTOTYPE": "原型", "DEPLOYED": "已部署"}
VERIFICATION_LEVEL_ZH = {"NOT_VERIFIED": "未驗證", "SYNTHETIC_VERIFIED": "合成資料驗證", "HUMAN_VERIFIED": "人工驗證",
                         "PRODUCTION_VERIFIED": "正式環境驗證"}

# component presentation classes (derived from the four status fields — never stored)
CLASS_LABEL = {
    "live-verified": "運作中＋已驗證",
    "live-unverified": "運作中／驗證不完整",
    "lab-verified": "Lab 內已（部分）驗證",
    "built-unverified": "已建置／未驗證",
    "unknown": "UNKNOWN（缺證據）",
    "external": "外部系統（不評狀態）",
    "failed": "驗證失敗",
    "approved": "目標・已核准（未實作）",
    "proposed": "目標・提案中（未實作）",
    "removed": "已移除",
}


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def dump_json(obj, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")


STATUS_HISTORY = "## Status history"
# '- YYYY-MM-DD OLD → NEW：note' lines written by the set_decision patch op
HISTORY_LINE = re.compile(r"^- (\d{4}-\d{2}-\d{2}) (\S+) → (\S+)：(.*)$")


def parse_adrs(root):
    """ADR files: first line '# ADR-NNNN: title', then '- Key: value' bullets; optional '## Status history' section."""
    out = []
    for p in sorted(glob.glob(os.path.join(root, "decisions", "ADR-*.md"))):
        with open(p, "r", encoding="utf-8") as f:
            lines = f.read().splitlines()
        m = re.match(r"^# (ADR-[0-9]{4}): (.+)$", lines[0]) if lines else None
        adr = {"id": m.group(1) if m else None, "title": m.group(2) if m else None,
               "file": os.path.relpath(p, root), "status": None, "date": None,
               "approver": None, "approval-source": None, "evidence": [], "affects": [], "history": []}
        for ln in lines[1:30]:
            mm = re.match(r"^- (Status|Date|Approver|Approval-Source|Evidence|Affects):(?: (.*))?$", ln)
            if not mm:
                continue
            k, v = mm.group(1).lower(), (mm.group(2) or "").strip()
            if k in ("evidence", "affects"):
                adr[k] = [x.strip() for x in v.split(",") if x.strip()]
            else:
                adr[k] = v or None
        if STATUS_HISTORY in lines:
            for ln in lines[lines.index(STATUS_HISTORY) + 1:]:
                if ln.startswith("## "):
                    break
                hm = HISTORY_LINE.match(ln)
                if hm:
                    adr["history"].append({"date": hm.group(1), "from": hm.group(2), "to": hm.group(3), "note": hm.group(4)})
        out.append(adr)
    return out


class Arch(object):
    def __init__(self, arch, views, adrs=None, root=ROOT):
        self.root = root
        self.arch = arch
        self.views_doc = views
        self.adrs = adrs if adrs is not None else parse_adrs(root)
        self.comps = {c["id"]: c for c in arch.get("components", [])}
        self.deps = {d["id"]: d for d in arch.get("dependencies", [])}
        self.ev = {e["id"]: e for e in arch.get("evidence", [])}
        self.tb = {t["id"]: t for t in arch.get("trust_boundaries", [])}
        self.layers = {l["id"]: l for l in arch.get("layers", [])}
        self.terms = {t["id"]: t for t in arch.get("glossary", [])}
        self.catalog = [c["id"] for c in arch.get("components", []) if c.get("catalog")]
        self.views = {v["id"]: v for v in views.get("views", [])}
        self.children = {}
        for c in arch.get("components", []):
            p = c.get("parent")
            if p:
                self.children.setdefault(p, []).append(c["id"])
        self._eff = {}

    @classmethod
    def load(cls, root=ROOT):
        return cls(load_json(os.path.join(root, "architecture.json")),
                   load_json(os.path.join(root, "views.json")), root=root)

    # ---- hierarchy -------------------------------------------------------------
    def ancestors(self, cid):
        out, seen = [], set()
        cur = self.comps.get(cid, {}).get("parent")
        while cur and cur not in seen:
            out.append(cur)
            seen.add(cur)
            cur = self.comps.get(cur, {}).get("parent")
        return out

    def descendants(self, cid):
        out = []
        for k in self.children.get(cid, []):
            out.append(k)
            out += self.descendants(k)
        return out

    # ---- effective status (ROLLUP resolved from current-state children) ----------
    def eff(self, cid):
        if cid in self._eff:
            return self._eff[cid]
        c = self.comps[cid]
        e = {k: c[k] for k in STATUS_FIELDS}
        e["kind"] = c["kind"]
        if "ROLLUP" in (e["implementation_status"], e["verification_status"], e["deployment_status"]):
            kids = [self.eff(k) for k in self.children.get(cid, [])
                    if self.comps[k]["lifecycle_status"] not in NON_CURRENT_LIFE]
            for field, kind in (("implementation_status", "impl"), ("verification_status", "ver"),
                                ("deployment_status", "dep")):
                if e[field] != "ROLLUP":
                    continue
                vals = [k[field] for k in kids if k[field] != "NOT_APPLICABLE"]
                e[field] = _rollup(kind, vals)
        self._eff[cid] = e
        return e

    def classify(self, cid):
        e = self.eff(cid)
        life, impl, ver, dep = (e["lifecycle_status"], e["implementation_status"],
                                e["verification_status"], e["deployment_status"])
        if life == "PROPOSED":
            return "proposed"
        if life == "APPROVED" and impl == "NOT_STARTED":
            return "approved"
        if life == "REMOVED":
            return "removed"
        if ver == "FAILED":
            return "failed"
        if impl == "NOT_APPLICABLE" and dep == "NOT_APPLICABLE":
            return "external"
        if impl == "UNKNOWN" or life == "UNKNOWN":
            return "unknown"
        if dep in ("DEPLOYED", "MIXED"):
            return "live-verified" if (ver == "VERIFIED" and dep == "DEPLOYED") else "live-unverified"
        if ver in ("VERIFIED", "PARTIAL"):
            return "lab-verified"
        return "built-unverified"

    def is_current_comp(self, cid):
        return self.comps[cid]["lifecycle_status"] not in NON_CURRENT_LIFE

    # ---- view resolution ----------------------------------------------------------
    def resolve_view(self, vid):
        v = self.views[vid]
        if v["type"] in ("change", "compare"):
            return {"view": v, "groups": [], "edges": [], "nodes": {}, "touched": set()}
        if v["type"] == "stack":
            return self._resolve_stack(v)
        groups, nodes, order = [], {}, 0
        for g in v.get("groups", []):
            gn, nxt = [], 0
            for m in g["members"]:
                if isinstance(m, str):
                    m = {"id": m}
                if "step" in m:
                    key, cid = "s:" + m["step"], m["component"]
                    label, summary = m["label"], m.get("summary", "")
                    skind = m.get("kind", "tool")
                else:
                    key = cid = m["id"]
                    c = self.comps[cid]
                    label, summary, skind = c["name"], c["summary"], None
                col = m.get("col", nxt)
                nxt = col + 1
                e = self.eff(cid)
                node = {"key": key, "comp": cid, "label": label, "summary": summary, "cls": self.classify(cid),
                        "impl": e["implementation_status"], "ver": e["verification_status"],
                        "dep": e["deployment_status"], "life": e["lifecycle_status"],
                        "kind": self.comps[cid]["kind"], "step_kind": skind, "col": col, "order": order,
                        "group": g["id"], "link": v.get("links", {}).get(cid), "badge": None}
                order += 1
                gn.append(node)
                nodes[key] = node
            groups.append({"id": g["id"], "title": g["title"], "nodes": gn})
        edges = self._resolve_edges(v, nodes)
        touched = set()
        for n in nodes.values():
            touched.add(n["comp"])
            touched.update(self.descendants(n["comp"]))
        return {"view": v, "groups": groups, "edges": edges, "nodes": nodes, "touched": touched}

    def _resolve_stack(self, v):
        """No lines, but the same node records, so the component table, commits and affected views work as elsewhere."""
        from .stack import component_ids
        nodes, touched = {}, set()
        for cid in component_ids(v):
            if cid in nodes:
                continue
            e, c = self.eff(cid), self.comps[cid]
            nodes[cid] = {"key": cid, "comp": cid, "label": c["name"], "summary": c["summary"], "cls": self.classify(cid),
                          "impl": e["implementation_status"], "ver": e["verification_status"], "dep": e["deployment_status"],
                          "life": e["lifecycle_status"], "order": len(nodes)}
            touched.add(cid)
            touched.update(self.descendants(cid))
        return {"view": v, "groups": [], "edges": [], "nodes": nodes, "touched": touched}

    def _resolve_edges(self, v, nodes):
        by_comp = {}
        for k, n in nodes.items():
            if not k.startswith("s:"):
                by_comp[n["comp"]] = k
        edges = []
        # explicit transitions (flow views)
        for t in v.get("transitions", []):
            a = t["from"] if t["from"].startswith("s:") else ("s:" + t["from"] if "s:" + t["from"] in nodes else t["from"])
            b = t["to"] if t["to"].startswith("s:") else ("s:" + t["to"] if "s:" + t["to"] in nodes else t["to"])
            if a not in nodes and a in by_comp:
                a = by_comp[a]
            if b not in nodes and b in by_comp:
                b = by_comp[b]
            st = t.get("status")
            if not st:
                cur = self.is_current_comp(nodes[a]["comp"]) and self.is_current_comp(nodes[b]["comp"]) if a in nodes and b in nodes else True
                st = "CURRENT" if cur else "PROPOSED"
            edges.append({"src": a, "dst": b, "both": False, "status": st, "label": t["label"], "access": "",
                          "type": "step", "boundary": None, "crossing": False, "deps": [],
                          "ekind": t.get("kind", "normal"), "flow": t["label"], "evidence": t.get("evidence", [])})
        # dependency-based edges
        spec = v.get("edges") or {}
        mode = spec.get("mode", "auto")
        if mode == "explicit":
            ids = spec.get("sequence") or spec.get("deps") or []
        else:
            ids = [d for d in self.deps]
        excl = set(spec.get("exclude", []))
        visible = {}

        def vis(cid):
            if cid in visible:
                return visible[cid]
            cur, res = cid, None
            chain = [cid] + self.ancestors(cid)
            for x in chain:
                if x in by_comp:
                    res = by_comp[x]
                    break
            visible[cid] = res
            return res

        agg, agg_order = {}, []
        for did in ids:
            if did in excl or did not in self.deps:
                continue
            d = self.deps[did]
            if v["state"] == "CURRENT" and mode == "auto" and d["status"] != "CURRENT":
                continue
            s, t = vis(d["source"]), vis(d["target"])
            if not s or not t or s == t:
                continue
            if d["direction"] == "SOURCE_TO_TARGET":
                heads = [(s, t)]
            elif d["direction"] == "TARGET_TO_SOURCE":
                heads = [(t, s)]
            else:
                heads = [(s, t), (t, s)]
            key = tuple(sorted((s, t)))
            if key not in agg:
                agg[key] = {"heads": set(), "deps": []}
                agg_order.append(key)
            agg[key]["heads"].update(heads)
            agg[key]["deps"].append(did)
        rank = {"CURRENT": 0, "APPROVED": 1, "PROPOSED": 2}
        for key in agg_order:
            g = agg[key]
            ds = [self.deps[x] for x in g["deps"]]
            both = len(g["heads"]) == 2
            tail, head = (key[0], key[1]) if both else sorted(g["heads"])[0]
            st = min((d["status"] for d in ds), key=lambda s: rank[s])
            crossing = [d["trust_boundary"] for d in ds if self.tb.get(d["trust_boundary"], {}).get("crossing")]
            acc = sorted(set(a for d in ds for a in ([d["access"]] if d["access"] != "NONE" else [])))
            lab = ds[0]["flow"] if len(ds) == 1 else "×%d：%s" % (len(ds), ds[0]["flow"])
            edges.append({"src": tail, "dst": head, "both": both, "status": st, "label": lab,
                          "access": "/".join(_acc_short(a) for a in acc), "type": ds[0]["type"] if len(ds) == 1 else "multiple",
                          "boundary": crossing[0] if crossing else ds[0]["trust_boundary"], "crossing": bool(crossing),
                          "deps": g["deps"], "ekind": "normal", "flow": lab,
                          "evidence": sorted(set(e for d in ds for e in d["evidence"]))})
        if mode == "explicit" and spec.get("sequence"):
            pos = {}
            for i, did in enumerate(spec["sequence"]):
                pos[did] = i
            edges.sort(key=lambda e: min([pos.get(x, 10 ** 6) for x in e["deps"]] or [10 ** 6]))
        elif not v.get("transitions"):
            edges.sort(key=lambda e: (nodes[e["src"]]["order"], nodes[e["dst"]]["order"]))
        for i, e in enumerate(edges):
            e["n"] = i + 1
        return edges

    def view_touched(self, vid):
        return self.resolve_view(vid)["touched"]


def _acc_short(a):
    return {"READ": "R", "WRITE": "W", "READ_WRITE": "RW", "EXECUTE": "X"}.get(a, a)


def _rollup(kind, vals):
    if not vals:
        return "UNKNOWN"
    s = set(vals)
    if kind == "ver" and "FAILED" in s:
        return "FAILED"
    if len(s) == 1:
        return vals[0]
    if kind == "dep":
        return "MIXED"
    return "PARTIAL"
