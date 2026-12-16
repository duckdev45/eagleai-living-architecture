"""Validation: JSON Schema + cross-reference + status-consistency + leak scan.

Returns (errors, warnings). Errors block `build` / `release`.
"""
import datetime
import json
import os
import re

from . import jsonschema_lite as js
from .model import Arch, NON_CURRENT_LIFE, load_json, ROOT
from .render import NW, text_width

LEAK_PATTERNS = [
    ("openai/anthropic-style key", r"\bsk-[A-Za-z0-9_\-]{20,}"),
    ("github token", r"\bgh[pousr]_[A-Za-z0-9]{30,}"),
    ("github fine-grained token", r"\bgithub_pat_[A-Za-z0-9_]{20,}"),
    ("gitlab token", r"\bglpat-[A-Za-z0-9_\-]{15,}"),
    ("slack token", r"\bxox[abprs]-[A-Za-z0-9\-]{10,}"),
    ("aws access key", r"\bAKIA[0-9A-Z]{16}\b"),
    ("private key block", r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    ("credential assignment", r"(?i)\b(password|passwd|secret|token|api[_-]?key)\b\s*[:=]\s*[\"']?[A-Za-z0-9_\-/+=]{8,}"),
    ("email address", r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}"),
    ("private IPv4", r"\b(?:10\.\d{1,3}|192\.168|172\.(?:1[6-9]|2\d|3[01]))\.\d{1,3}\.\d{1,3}\b"),
    ("slack-style id", r"\b(?=[A-Z0-9]*\d)[CUWGF][A-Z0-9]{9,10}\b"),
    ("wrong company name (must be 福懋)", "富茂"),
]
# APPROVED ADRs dated on/after this day (or moved to APPROVED by set_decision) must name a HUMAN_DECISION approval source;
# older APPROVED ADRs without one only warn.
APPROVAL_SOURCE_REQUIRED_FROM = "2026-12-17"
SCAN_EXT = (".json", ".jsonl", ".md", ".html", ".svg", ".py", ".sh", ".txt")
SCAN_SKIP_DIRS = {".git", "__pycache__", "dist"}
# files that legitimately talk about the patterns themselves
SCAN_SELF_EXEMPT = {os.path.join("scripts", "archlib", "validate.py")}


def local_denylist():
    """Extra deny terms live OUTSIDE the repo (they are themselves restricted words)."""
    p = os.environ.get("ARCH_DENYLIST") or os.path.expanduser("~/.config/architecture/denylist.txt")
    if not os.path.isfile(p):
        return [], None
    with open(p, "r", encoding="utf-8") as f:
        return [x.strip() for x in f if x.strip() and not x.startswith("#")], p


def leak_scan(root, files=None):
    """Scan text files for secrets / restricted terms. Reports file + pattern name only, never the match."""
    findings = []
    terms, _ = local_denylist()
    paths = []
    if files is None:
        for dp, dns, fns in os.walk(root):
            dns[:] = [d for d in dns if d not in SCAN_SKIP_DIRS]
            for fn in fns:
                if fn.endswith(SCAN_EXT):
                    paths.append(os.path.join(dp, fn))
    else:
        paths = list(files)
    for p in sorted(paths):
        rel = os.path.relpath(p, root)
        if rel in SCAN_SELF_EXEMPT:
            continue
        try:
            with open(p, "r", encoding="utf-8") as f:
                text = f.read()
        except (UnicodeDecodeError, OSError):
            continue
        findings += scan_text(rel, text, terms)
    return findings


def scan_text(rel, text, terms=None):
    """Leak rules for one file's content (also used on git objects by publish-check)."""
    if terms is None:
        terms, _ = local_denylist()
    out = []
    for name, pat in LEAK_PATTERNS:
        if re.search(pat, text):
            out.append("%s: matches '%s'" % (rel, name))
    for t in terms:
        if t in text:
            out.append("%s: contains a local-denylist term" % rel)
    return out


def _days(a, b):
    f = "%Y-%m-%d"
    return (datetime.datetime.strptime(a, f) - datetime.datetime.strptime(b, f)).days


def validate_all(root=ROOT, scan=True):
    errs, warns = [], []
    try:
        arch = load_json(os.path.join(root, "architecture.json"))
        views = load_json(os.path.join(root, "views.json"))
        s_arch = load_json(os.path.join(root, "schemas", "architecture.schema.json"))
        s_views = load_json(os.path.join(root, "schemas", "views.schema.json"))
    except (OSError, ValueError) as e:
        return ["cannot load data files: %s" % e], []
    try:
        errs += ["architecture.json " + e for e in js.validate(arch, s_arch)]
        errs += ["views.json " + e for e in js.validate(views, s_views)]
    except js.SchemaError as e:
        return ["schema problem: %s" % e], []
    if errs:
        return errs, warns  # structural problems: stop before cross-checks
    A = Arch(arch, views, root=root)
    meta = arch["meta"]

    def dup(items, what):
        seen = set()
        for i in items:
            if i in seen:
                errs.append("duplicate %s id %s" % (what, i))
            seen.add(i)

    dup([c["id"] for c in arch["components"]], "component")
    dup([d["id"] for d in arch["dependencies"]], "dependency")
    dup([e["id"] for e in arch["evidence"]], "evidence")
    dup([g["id"] for g in arch["gaps"]], "gap")
    dup([t["id"] for t in arch["trust_boundaries"]], "trust boundary")
    dup([v["id"] for v in views["views"]], "view")
    dup([a["id"] for a in A.adrs], "ADR")

    adr_by_id = {a["id"]: a for a in A.adrs}
    for a in A.adrs:
        if not a["id"] or a["status"] not in ("PROPOSED", "APPROVED", "RECORDED", "SUPERSEDED") or not a["date"]:
            errs.append("ADR file %s: bad header (need '# ADR-NNNN: title', Status, Date)" % a["file"])
        for e in a["evidence"]:
            if e not in A.ev:
                errs.append("%s: unknown evidence %s" % (a["id"], e))
        for c in a["affects"]:
            if c not in A.comps:
                errs.append("%s: affects unknown component %s" % (a["id"], c))
        if a["status"] == "APPROVED" and not a["approver"]:
            errs.append("%s: APPROVED needs an Approver" % a["id"])
        if a["status"] == "APPROVED":
            src = re.findall(r"[A-Za-z0-9._:-]+", a.get("approval-source") or "")
            if not any(A.ev.get(x, {}).get("kind") == "HUMAN_DECISION" for x in src):
                enforced = (a["date"] or "") >= APPROVAL_SOURCE_REQUIRED_FROM or any(h["to"] == "APPROVED" for h in a["history"])
                (errs if enforced else warns).append(
                    "%s: APPROVED needs '- Approval-Source:' naming HUMAN_DECISION evidence in architecture.json" % a["id"])

    # ---- evidence ----
    for e in arch["evidence"]:
        if e["date"] > meta["evidence_cutoff"]:
            errs.append("%s: dated after evidence_cutoff %s" % (e["id"], meta["evidence_cutoff"]))
        if e["kind"] == "ADR":
            ref = os.path.join(root, e["ref"])
            if not os.path.isfile(ref):
                errs.append("%s: ADR file %s missing" % (e["id"], e["ref"]))
        if e["kind"] == "REPO_COMMIT" and e.get("commit", "UNKNOWN") in ("UNKNOWN", "NOT_VERSIONED", "NOT_APPLICABLE"):
            errs.append("%s: REPO_COMMIT evidence needs a real commit" % e["id"])
        if e["underlying_access"] == "SHAREABLE" and e["ref"].startswith("~/"):
            warns.append("%s: ref is a local path but marked SHAREABLE" % e["id"])
    used_ev = set()

    # ---- components ----
    layers = set(A.layers)
    for c in arch["components"]:
        cid = c["id"]
        if text_width(c["name"], 13.5) > NW - 24:
            errs.append("%s: name %r too wide for a diagram node (shorten it)" % (cid, c["name"]))
        if c["layer"] not in layers:
            errs.append("%s: unknown layer %s" % (cid, c["layer"]))
        p = c.get("parent")
        if p:
            if p not in A.comps:
                errs.append("%s: parent %s not found" % (cid, p))
            elif cid in A.ancestors(cid):
                errs.append("%s: parent cycle" % cid)
        for e in c["evidence"]:
            used_ev.add(e)
            if e not in A.ev:
                errs.append("%s: unknown evidence %s" % (cid, e))
        impl, ver, dep, life = (c["implementation_status"], c["verification_status"],
                                c["deployment_status"], c["lifecycle_status"])
        kinds = set(A.ev[e]["kind"] for e in c["evidence"] if e in A.ev)
        for f, val in (("implementation_status", impl), ("verification_status", ver), ("deployment_status", dep)):
            if val == "ROLLUP":
                if c["kind"] != "subsystem" or not A.children.get(cid):
                    errs.append("%s: ROLLUP in %s only allowed on a subsystem with children" % (cid, f))
        if impl == "NOT_STARTED":
            if ver not in ("UNVERIFIED", "NOT_APPLICABLE"):
                errs.append("%s: implementation NOT_STARTED but verification=%s" % (cid, ver))
            if dep not in ("NOT_DEPLOYED", "NOT_APPLICABLE"):
                errs.append("%s: implementation NOT_STARTED but deployment=%s" % (cid, dep))
        if life == "PROPOSED" and (impl != "NOT_STARTED" or dep not in ("NOT_DEPLOYED", "NOT_APPLICABLE")):
            errs.append("%s: lifecycle PROPOSED must be NOT_STARTED / NOT_DEPLOYED" % cid)
        if life in ("FROZEN", "CANDIDATE", "ACTIVE") and impl == "NOT_STARTED":
            errs.append("%s: lifecycle %s but implementation NOT_STARTED" % (cid, life))
        if life == "APPROVED":
            ab = c.get("approved_by")
            if not ab or ab not in adr_by_id or adr_by_id[ab]["status"] != "APPROVED":
                errs.append("%s: lifecycle APPROVED needs approved_by = an ADR with Status APPROVED" % cid)
        elif c.get("approved_by"):
            warns.append("%s: approved_by set but lifecycle is %s" % (cid, life))
        if ver in ("VERIFIED", "PARTIAL") and "TEST_RESULT" not in kinds:
            errs.append("%s: verification %s needs TEST_RESULT evidence (code existing is not verification)" % (cid, ver))
        if ver in ("VERIFIED", "PARTIAL") and not c["last_verified"]:
            errs.append("%s: verification %s needs last_verified" % (cid, ver))
        if dep == "DEPLOYED":
            if "DEPLOYMENT" not in kinds:
                errs.append("%s: deployment DEPLOYED needs DEPLOYMENT evidence (a passing POC is not a deployment)" % cid)
            if impl == "NOT_STARTED" or life in ("PROPOSED", "APPROVED"):
                errs.append("%s: DEPLOYED conflicts with implementation/lifecycle" % cid)
        if "UNKNOWN" in (impl, ver, dep, life) and not c["known_limitations"]:
            errs.append("%s: has UNKNOWN status but known_limitations does not say what is unknown" % cid)
        if c["last_verified"]:
            if c["last_verified"] > meta["evidence_cutoff"]:
                errs.append("%s: last_verified after evidence_cutoff" % cid)
            elif _days(meta["evidence_cutoff"], c["last_verified"]) > 30:
                warns.append("%s: last_verified is %d days before the evidence cutoff" % (cid, _days(meta["evidence_cutoff"], c["last_verified"])))
        if c["last_verified"] and c["last_verified_basis"] == "NONE":
            errs.append("%s: last_verified set but basis NONE" % cid)
        if not c["last_verified"] and c["last_verified_basis"] != "NONE":
            errs.append("%s: no last_verified but basis %s" % (cid, c["last_verified_basis"]))

    # ---- dependencies ----
    for d in arch["dependencies"]:
        did = d["id"]
        for end in ("source", "target"):
            if d[end] not in A.comps:
                errs.append("%s: %s %s not found" % (did, end, d[end]))
        if d["source"] == d["target"]:
            errs.append("%s: self dependency" % did)
        if d["trust_boundary"] not in A.tb:
            errs.append("%s: unknown trust boundary %s" % (did, d["trust_boundary"]))
        for e in d["evidence"]:
            used_ev.add(e)
            if e not in A.ev:
                errs.append("%s: unknown evidence %s" % (did, e))
        if d["status"] == "CURRENT":
            if not d["evidence"]:
                errs.append("%s: CURRENT dependency needs evidence" % did)
            for end in ("source", "target"):
                cc = A.comps.get(d[end])
                if cc and cc["lifecycle_status"] in NON_CURRENT_LIFE:
                    errs.append("%s: CURRENT dependency touches %s component %s" % (did, cc["lifecycle_status"], cc["id"]))
        if d["status"] == "APPROVED":
            ab = d.get("approved_by")
            if not ab or ab not in adr_by_id or adr_by_id[ab]["status"] != "APPROVED":
                errs.append("%s: APPROVED dependency needs approved_by = an APPROVED ADR" % did)

    for g in arch["gaps"]:
        for c in g["components"]:
            if c not in A.comps:
                errs.append("%s: unknown component %s" % (g["id"], c))
        for e in g.get("evidence", []):
            used_ev.add(e)
            if e not in A.ev:
                errs.append("%s: unknown evidence %s" % (g["id"], e))

    # ---- dangling GAP references in text ----
    gap_ids = {g["id"] for g in arch["gaps"]}
    for ref in sorted(set(re.findall(r"GAP-\d+", json.dumps(arch, ensure_ascii=False))) - gap_ids):
        errs.append("text refers to unknown gap %s" % ref)
    # ---- home stack ----
    for cid in ((views.get("home") or {}).get("runner") or {}).get("scope", []) + ((views.get("home") or {}).get("runner") or {}).get("target", []):
        if cid not in A.comps:
            errs.append("views.json home.runner: unknown component %s" % cid)
    for ly in (views.get("home") or {}).get("layers", []):
        for cid in ly.get("members", []):
            if cid not in A.comps:
                errs.append("views.json home layer %s: unknown component %s" % (ly["id"], cid))
    # ---- views ----
    shown_comps, shown_deps = set(), set()
    for vid, v in A.views.items():
        if v["type"] in ("change", "compare"):
            if v["type"] == "compare":
                for k in ("current_view", "target_view"):
                    ref = (v.get("compare") or {}).get(k)
                    if ref not in A.views:
                        errs.append("%s: compare.%s %s not a view" % (vid, k, ref))
            continue
        seen_keys = set()
        for g in v.get("groups", []):
            cols = set()
            for m in g["members"]:
                mm = {"id": m} if isinstance(m, str) else m
                cid = mm.get("component") or mm.get("id")
                key = "s:" + mm["step"] if "step" in mm else cid
                if cid not in A.comps:
                    errs.append("%s: unknown component %s" % (vid, cid))
                    continue
                if "step" in mm and text_width(mm["label"], 13.5) > NW - 24:
                    errs.append("%s: step label %r too wide for a node" % (vid, mm["label"]))
                if key in seen_keys:
                    errs.append("%s: %s appears twice" % (vid, key))
                seen_keys.add(key)
                shown_comps.add(cid)
                if v["state"] == "CURRENT" and A.comps[cid]["lifecycle_status"] in NON_CURRENT_LIFE:
                    errs.append("%s: CURRENT view contains %s component %s" % (vid, A.comps[cid]["lifecycle_status"], cid))
                for e in mm.get("evidence", []):
                    if e not in A.ev:
                        errs.append("%s: step evidence %s unknown" % (vid, e))
        spec = v.get("edges") or {}
        for k in ("deps", "sequence", "exclude"):
            for did in spec.get(k, []):
                if did not in A.deps:
                    errs.append("%s: edges.%s references unknown %s" % (vid, k, did))
                elif v["state"] == "CURRENT" and A.deps[did]["status"] != "CURRENT" and k != "exclude":
                    errs.append("%s: CURRENT view uses %s dependency %s" % (vid, A.deps[did]["status"], did))
        if v["type"] == "flow" and not v.get("transitions"):
            errs.append("%s: flow view needs transitions" % vid)
        step_ids = set()
        for g in v.get("groups", []):
            for m in g["members"]:
                if isinstance(m, dict) and "step" in m:
                    step_ids.add(str(m["step"]))
        for t in v.get("transitions", []):
            for end in ("from", "to"):
                x = t[end]
                if not (x in step_ids or x in A.comps):
                    errs.append("%s: transition %s unknown endpoint %s" % (vid, t["label"], x))
            if v["state"] == "CURRENT" and t.get("status", "CURRENT") != "CURRENT":
                errs.append("%s: CURRENT view has non-current transition %s" % (vid, t["label"]))
            for e in t.get("evidence", []):
                if e not in A.ev:
                    errs.append("%s: transition evidence %s unknown" % (vid, e))
        for cid, target in (v.get("links") or {}).items():
            if cid not in A.comps or target not in A.views:
                errs.append("%s: bad link %s -> %s" % (vid, cid, target))
    if not errs:
        for vid in A.views:
            for e in A.resolve_view(vid)["edges"]:
                shown_deps.update(e["deps"])
    for cid in A.comps:
        if cid not in shown_comps:
            warns.append("component %s appears in no view" % cid)
    for e in arch["evidence"]:
        if e["id"] not in used_ev and e["kind"] != "ADR":
            warns.append("evidence %s is referenced by nothing" % e["id"])

    # ---- local evidence paths (informational; absent on other machines) ----
    for e in arch["evidence"]:
        if e["ref"].startswith("~/"):
            first = re.split(r"[;\s]", e["ref"])[0]
            p = os.path.expanduser(first)
            if os.path.isabs(p) and os.path.expanduser("~") != "~" and not os.path.exists(p):
                warns.append("%s: local path %s not found on this machine" % (e["id"], first))

    if scan:
        for f in leak_scan(root):
            errs.append("LEAK " + f)
    return errs, warns
