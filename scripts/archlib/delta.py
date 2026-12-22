"""Architecture delta, snapshots, changelog and release (version bump) logic."""
import copy
import datetime
import glob
import json
import os
import re

from .model import Arch, load_json, dump_json, parse_adrs, ROOT, STATUS_FIELDS

STRUCT_COMP = ["name", "layer", "kind", "parent", "responsibility", "repository", "source_path",
               "execution_environment", "implementation_status", "verification_status",
               "deployment_status", "lifecycle_status", "owner", "approved_by",
               "catalog.maturity", "catalog.verification_level",  # R&D catalog ladders: a transition is a structural change
               "catalog.category", "catalog.abbr", "catalog.scope", "catalog.out_of_scope", "catalog.basis", "catalog.rounds",
               "catalog.verified_by"]  # scope / out_of_scope = responsibility; basis + verified_by = what the level rests on
MINOR_COMP = ["commit", "branch", "last_verified", "last_verified_basis", "evidence", "summary", "description",
              "known_limitations", "status_basis", "tags", "execution_note", "catalog"]
STRUCT_DEP = ["source", "target", "type", "flow_kind", "flow", "direction", "access", "trust_boundary",
              "status", "approved_by"]
MINOR_DEP = ["evidence", "note"]


# ---------------------------------------------------------------- snapshots ----
def _ver_key(v):
    return tuple(int(x) for x in v.split("."))


def snapshot_path(root, ver):
    return os.path.join(root, "history", "snapshots", "architecture@%s.json" % ver)


def list_snapshots(root):
    out = []
    for p in glob.glob(os.path.join(root, "history", "snapshots", "architecture@*.json")):
        m = re.search(r"@([0-9]+\.[0-9]+\.[0-9]+)\.json$", p)
        if m:
            out.append(m.group(1))
    return sorted(out, key=_ver_key)


def load_snapshot(root, ver):
    d = load_json(snapshot_path(root, ver))
    return {"arch": d["architecture"], "views": d["views"], "adr_ids": d["adr_ids"], "version": ver,
            "adr_status": d.get("adr_status"), "adr_initial_status": d.get("adr_initial_status")}  # None: written before ADR status tracking


def current_state(root):
    arch = load_json(os.path.join(root, "architecture.json"))
    views = load_json(os.path.join(root, "views.json"))
    adrs = parse_adrs(root)
    return {"arch": arch, "views": views, "adr_ids": [a["id"] for a in adrs],
            "version": arch["meta"]["architecture_version"], "adr_status": {a["id"]: a["status"] for a in adrs},
            # status before the first set_decision: what a snapshot written before status tracking must have seen
            # (Status history only exists since set_decision, so every entry postdates such a snapshot)
            "adr_initial_status": {a["id"]: (a["history"][0]["from"] if a["history"] else a["status"]) for a in adrs}}


def write_snapshot(root, state):
    dump_json({"snapshot_of": state["version"], "architecture": state["arch"], "views": state["views"],
               "adr_ids": state["adr_ids"], "adr_status": state["adr_status"],
               "adr_initial_status": state["adr_initial_status"]}, snapshot_path(root, state["version"]))


# --------------------------------------------------------------------- diff ----
def _get(obj, f):
    if "." in f:
        head, tail = f.split(".", 1)
        return (obj.get(head) or {}).get(tail)
    return obj.get(f)


def _fields(old, new, names):
    out = {}
    for f in names:
        a, b = _get(old, f), _get(new, f)
        if a != b:
            out[f] = (a, b)
    return out


def diff(old, new):
    """old/new: state dicts (arch, views, adr_ids). Pure function."""
    oc = {c["id"]: c for c in old["arch"]["components"]}
    nc = {c["id"]: c for c in new["arch"]["components"]}
    od = {d["id"]: d for d in old["arch"]["dependencies"]}
    nd = {d["id"]: d for d in new["arch"]["dependencies"]}
    r = {"from": old["version"], "to": new["version"], "added_components": sorted(set(nc) - set(oc)),
         "removed_components": sorted(set(oc) - set(nc)), "changed_components": [], "status_transitions": [],
         "refreshed_components": [], "added_dependencies": sorted(set(nd) - set(od)),
         "removed_dependencies": sorted(set(od) - set(nd)), "changed_dependencies": [],
         "trust_boundary_changes": [], "new_adrs": sorted(set(new["adr_ids"]) - set(old["adr_ids"])),
         "gaps_opened": [], "gaps_closed": [], "open_blockers": [], "view_definition_changes": []}
    for cid in sorted(set(oc) & set(nc)):
        s = _fields(oc[cid], nc[cid], STRUCT_COMP)
        m = _fields(oc[cid], nc[cid], MINOR_COMP)
        if s:
            r["changed_components"].append({"id": cid, "fields": s})
            for f in STATUS_FIELDS:
                if f in s:
                    r["status_transitions"].append({"id": cid, "field": f, "from": s[f][0], "to": s[f][1]})
        if m and not s:
            r["refreshed_components"].append({"id": cid, "fields": sorted(m)})
        elif m:
            r["refreshed_components"].append({"id": cid, "fields": sorted(m)})
    for did in sorted(set(od) & set(nd)):
        s = _fields(od[did], nd[did], STRUCT_DEP)
        if s:
            r["changed_dependencies"].append({"id": did, "fields": s})
            if "trust_boundary" in s:
                r["trust_boundary_changes"].append({"id": did, "from": s["trust_boundary"][0], "to": s["trust_boundary"][1]})
    og = {g["id"]: g for g in old["arch"]["gaps"]}
    ng = {g["id"]: g for g in new["arch"]["gaps"]}
    r["gaps_opened"] = sorted(g for g in ng if g not in og and ng[g].get("status", "OPEN") == "OPEN")
    r["gaps_closed"] = sorted(g for g in og if (g not in ng or ng[g].get("status") == "CLOSED") and og[g].get("status", "OPEN") == "OPEN")
    r["open_blockers"] = sorted(g["id"] for g in new["arch"]["gaps"] if g["blocker"] and g.get("status", "OPEN") == "OPEN")
    ov = {v["id"]: v for v in old["views"]["views"]}
    nv = {v["id"]: v for v in new["views"]["views"]}
    r["view_definition_changes"] = sorted(k for k in set(ov) | set(nv) if ov.get(k) != nv.get(k))
    o_st = old.get("adr_status") if old.get("adr_status") is not None else new.get("adr_initial_status")
    n_st = new.get("adr_status")
    r["changed_adrs"] = [{"id": a, "from": o_st[a], "to": n_st[a]} for a in sorted(set(o_st or {}) & set(n_st or {}))
                         if o_st[a] != n_st[a]] if o_st is not None and n_st is not None else []
    ot = {t["id"]: t for t in old["arch"].get("glossary", [])}
    nt = {t["id"]: t for t in new["arch"].get("glossary", [])}
    r["glossary_added"] = sorted(set(nt) - set(ot))
    r["glossary_removed"] = sorted(set(ot) - set(nt))
    r["glossary_changed"] = sorted(k for k in set(nt) & set(ot) if nt[k] != ot[k])
    # a capability's claimed level is a catalog ladder too: its transition is structural
    r["glossary_level_changes"] = ["%s %s: %s -> %s" % (k, f, ot[k].get(f), nt[k].get(f)) for k in sorted(set(nt) & set(ot))
                                   for f in ("maturity", "verification_level", "components", "planned_in") if ot[k].get(f) != nt[k].get(f)]
    r["glossary_level_changes"] += ["%s added: %s / %s" % (k, nt[k]["maturity"], nt[k]["verification_level"])
                                    for k in r["glossary_added"] if nt[k].get("category") == "CAPABILITY" and nt[k].get("maturity")]
    oc_, nc_ = old["arch"]["meta"].get("evidence_cutoff"), new["arch"]["meta"].get("evidence_cutoff")
    if oc_ != nc_:  # meta-only: shown in the delta, never structural (no new version by itself)
        r["evidence_cutoff"] = [oc_, nc_]
    r["structural"] = bool(r["added_components"] or r["removed_components"] or r["changed_components"]
                           or r["added_dependencies"] or r["removed_dependencies"] or r["changed_dependencies"]
                           or r["new_adrs"] or r["changed_adrs"] or r["glossary_removed"] or r["glossary_level_changes"])
    # affected views = views that touch any changed component (new tree, or old tree for removed ones)
    changed = set(r["added_components"]) | set(x["id"] for x in r["changed_components"])
    for did in set(r["added_dependencies"]) | set(x["id"] for x in r["changed_dependencies"]):
        d = nd[did]
        changed.update((d["source"], d["target"]))
    for did in r["removed_dependencies"]:
        changed.update((od[did]["source"], od[did]["target"]))
    r["affected_views"] = sorted(set(_views_touching(new, changed)) | set(_views_touching(old, set(r["removed_components"]) | changed))
                                 | set(r["view_definition_changes"]))
    return r


def _views_touching(state, comp_ids):
    try:
        A = Arch(state["arch"], state["views"], adrs=[], root=ROOT)
        out = []
        for vid, v in A.views.items():
            if v["type"] in ("change", "compare"):
                continue
            t = A.resolve_view(vid)["touched"]
            if t & set(comp_ids):
                out.append(vid)
        return out
    except KeyError:
        return []


def format_delta(d, brief=False):
    if not d["structural"]:
        extra = ""
        if d["refreshed_components"] or d["gaps_opened"] or d["gaps_closed"] or d.get("glossary_added") or d.get("glossary_changed"):
            extra = "  (non-structural refresh: %d component(s) evidence/commit/notes; gaps +%d/-%d; glossary +%d/~%d)" % (
                len(d["refreshed_components"]), len(d["gaps_opened"]), len(d["gaps_closed"]),
                len(d.get("glossary_added", [])), len(d.get("glossary_changed", [])))
        if d.get("evidence_cutoff"):
            extra += "  (evidence_cutoff %s -> %s)" % tuple(d["evidence_cutoff"])
        return "ARCHITECTURE_UNCHANGED" + extra
    L = ["ARCHITECTURE DELTA  v%s -> v%s" % (d["from"], d["to"])]
    if d.get("evidence_cutoff"):
        L.append("Evidence cutoff: %s -> %s" % tuple(d["evidence_cutoff"]))

    def sec(title, items):
        if items:
            L.append("%s (%d):" % (title, len(items)))
            L.extend("  - " + x for x in items)
    sec("Added components", d["added_components"])
    sec("Removed components", d["removed_components"])
    ch = []
    for c in d["changed_components"]:
        ch.append("%s: %s" % (c["id"], "; ".join("%s %s -> %s" % (k, v[0], v[1]) for k, v in c["fields"].items() if k not in STATUS_FIELDS and k != "responsibility")
                                or "status/responsibility only"))
    sec("Changed components", ch if not brief else [c["id"] for c in d["changed_components"]])
    sec("Status transitions", ["%s  %s: %s -> %s" % (t["id"], t["field"].replace("_status", ""), t["from"], t["to"]) for t in d["status_transitions"]])
    sec("Added dependencies", d["added_dependencies"])
    sec("Removed dependencies", d["removed_dependencies"])
    sec("Changed dependencies", ["%s: %s" % (c["id"], "; ".join("%s %s -> %s" % (k, v[0], v[1]) for k, v in c["fields"].items())) for c in d["changed_dependencies"]])
    sec("Trust boundary changes", ["%s: %s -> %s" % (t["id"], t["from"], t["to"]) for t in d["trust_boundary_changes"]])
    sec("Glossary terms added", d.get("glossary_added", []))
    sec("Glossary terms removed", d.get("glossary_removed", []))
    sec("Glossary capability changes", d.get("glossary_level_changes", []))
    sec("Glossary terms changed", d.get("glossary_changed", []))
    sec("New architecture decisions", d["new_adrs"])
    sec("Changed architecture decisions", ["%s: %s -> %s" % (x["id"], x["from"], x["to"]) for x in d.get("changed_adrs", [])])
    sec("Unresolved blockers", d["open_blockers"])
    sec("Affected views", d["affected_views"])
    return "\n".join(L)


# -------------------------------------------------------------- change view ----
def change_view_res(new_arch_obj, old_state, d):
    """Build a render-ready 'res' (no edges) for the CHANGE view from a delta."""
    view = {"id": "CHG.latest", "level": "CHANGE", "title": "Change View — 本次修改前後差異", "state": "CHANGE",
            "type": "change", "summary": ""}
    if old_state is None:
        view["summary"] = "Baseline：第一版，沒有前一版可比較。之後每次有結構性變更，這張圖會列出新增／異動／移除。"
        node = {"key": "baseline", "comp": "baseline", "label": "Baseline v%s" % new_arch_obj.arch["meta"]["architecture_version"],
                "summary": "沒有前一版；無差異可顯示", "cls": "external", "impl": "NOT_APPLICABLE", "ver": "NOT_APPLICABLE",
                "dep": "NOT_APPLICABLE", "life": "ACTIVE", "kind": "decision-gate", "step_kind": None, "col": 0,
                "order": 0, "group": "baseline", "link": None, "badge": None}
        return {"view": view, "groups": [{"id": "baseline", "title": "Baseline", "nodes": [node]}], "edges": [], "nodes": {}, "touched": set()}
    A = new_arch_obj
    view["summary"] = "v%s → v%s：新增 %d、異動 %d、移除 %d 個元件；依賴 +%d／−%d／異動 %d。" % (
        d["from"], d["to"], len(d["added_components"]), len(d["changed_components"]), len(d["removed_components"]),
        len(d["added_dependencies"]), len(d["removed_dependencies"]), len(d["changed_dependencies"]))
    oc = {c["id"]: c for c in old_state["arch"]["components"]}
    order = [0]

    def mk(cid, badge, summary, cls=None, src=None):
        c = (src or A.comps)[cid]
        e = A.eff(cid) if cid in A.comps and src is None else {k: c[k] for k in STATUS_FIELDS}
        n = {"key": cid, "comp": cid, "label": c["name"], "summary": summary, "cls": cls or A.classify(cid),
             "impl": e["implementation_status"], "ver": e["verification_status"], "dep": e["deployment_status"],
             "life": e["lifecycle_status"], "kind": c["kind"], "step_kind": None, "col": 0, "order": order[0],
             "group": "", "link": None, "badge": badge}
        order[0] += 1
        return n

    def place(nodes):
        for i, n in enumerate(nodes):
            n["col"] = i % 5
        rows = []
        for i in range(0, len(nodes), 5):
            rows.append(nodes[i:i + 5])
        return rows
    groups = []
    for title, key, nodes in (
            ("新增 Added", "added", [mk(c, "+", A.comps[c]["summary"]) for c in d["added_components"]]),
            ("異動 Changed", "changed", [mk(x["id"], "~", "; ".join("%s: %s→%s" % (k.replace("_status", "")[:4], v[0], v[1]) for k, v in x["fields"].items())) for x in d["changed_components"]]),
            ("移除 Removed", "removed", [mk(c, "-", oc[c]["summary"], cls="removed", src=oc) for c in d["removed_components"]])):
        for ri, row in enumerate(place(nodes)):
            groups.append({"id": "%s-%d" % (key, ri), "title": title if ri == 0 else title + "（續）", "nodes": row})
    return {"view": view, "groups": groups, "edges": [], "nodes": {}, "touched": set()}


# ------------------------------------------------------------------ release ----
def bump_version(ver, kind):
    a, b, c = _ver_key(ver)
    if kind == "major":
        return "%d.0.0" % (a + 1)
    if kind == "patch":
        return "%d.%d.%d" % (a, b, c + 1)
    return "%d.%d.0" % (a, b + 1)


def prepend_changelog(root, entry):
    p = os.path.join(root, "history", "CHANGELOG.md")
    head = "# Architecture changelog\n\n每個版本只在有結構性變更時產生（見 ARCHITECTURE.md §更新規則）。最新在最上面。\n\n"
    body = ""
    if os.path.isfile(p):
        with open(p, "r", encoding="utf-8") as f:
            txt = f.read()
        body = txt.split("\n\n", 2)[2] if txt.startswith("# Architecture changelog") and txt.count("\n\n") >= 2 else txt
    with open(p, "w", encoding="utf-8") as f:
        f.write(head + entry.rstrip() + "\n\n" + body.lstrip("\n"))


def release(root, bump="minor", note="", baseline=False, today=None, quiet=False):
    """Returns (exit_code, text). Writes architecture.json version, snapshot, delta, changelog."""
    from .validate import validate_all
    errs, _ = validate_all(root)
    if errs:
        return 1, "release blocked — validation errors:\n  " + "\n  ".join(errs[:20])
    today = today or datetime.date.today().isoformat()
    new = current_state(root)
    snaps = list_snapshots(root)
    if baseline:
        if snaps:
            return 1, "baseline requested but snapshots already exist: %s" % ", ".join(snaps)
        new["arch"]["meta"]["last_updated"] = today
        dump_json(new["arch"], os.path.join(root, "architecture.json"))
        write_snapshot(root, new)
        prepend_changelog(root, "## v%s — %s — BASELINE\n\n%s\n\n- 元件 %d、依賴 %d、證據 %d、ADR %d。" % (
            new["version"], today, note or "Architecture Baseline。", len(new["arch"]["components"]),
            len(new["arch"]["dependencies"]), len(new["arch"]["evidence"]), len(new["adr_ids"])))
        return 0, "BASELINE v%s written (%d components, %d dependencies)" % (new["version"], len(new["arch"]["components"]), len(new["arch"]["dependencies"]))
    if not snaps:
        return 1, "no baseline snapshot yet — run: arch.py release --baseline"
    old = load_snapshot(root, snaps[-1])
    d = diff(old, new)
    if not d["structural"]:
        return 0, format_delta(d)
    ver = bump_version(snaps[-1], bump)
    new["version"] = ver
    new["arch"]["meta"]["architecture_version"] = ver
    new["arch"]["meta"]["last_updated"] = today
    d = diff(old, new)
    dump_json(new["arch"], os.path.join(root, "architecture.json"))
    write_snapshot(root, new)
    dump_json(d, os.path.join(root, "history", "deltas", "delta@%s.json" % ver))
    text = format_delta(d)
    with open(os.path.join(root, "history", "deltas", "delta@%s.md" % ver), "w", encoding="utf-8") as f:
        f.write("# Delta v%s → v%s\n\n```\n%s\n```\n" % (d["from"], ver, text))
    prepend_changelog(root, "## v%s — %s\n\n%s\n\n```\n%s\n```" % (ver, today, note or "（無備註）", text))
    return 0, text
