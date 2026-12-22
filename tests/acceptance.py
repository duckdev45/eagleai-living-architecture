#!/usr/bin/env python3
"""Acceptance for the write path and publication gate (D1-D4). Every scenario runs on a DISPOSABLE copy.

usage: python3 tests/acceptance.py [--real ~/architecture] [--json out.json]
The tree this file lives in is the code under test; --real is only fingerprinted before/after to prove it was not touched
(together with the agents' global settings)."""
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOME = os.path.expanduser("~")
REAL = os.path.expanduser(sys.argv[sys.argv.index("--real") + 1]) if "--real" in sys.argv else os.path.join(HOME, "architecture")
GLOBALS = [os.path.join(HOME, p) for p in (".claude/CLAUDE.md", ".claude/settings.json", ".hermes/SOUL.md",
                                           ".hermes/skills/devops/architecture-sync/SKILL.md")]
PY = sys.executable
results = []
TMP = tempfile.mkdtemp(prefix="arch-accept-")


def check(name, ok, detail=""):
    results.append({"name": name, "ok": bool(ok), "detail": "" if ok else str(detail)[:400]})


def fingerprint():
    h = hashlib.sha256()
    for p in [os.path.join(REAL, x) for x in ("architecture.json", "views.json", "output/manifest.json", "history/CHANGELOG.md")] + GLOBALS:
        h.update(p.encode())
        if os.path.isfile(p):
            with open(p, "rb") as f:
                h.update(f.read())
    for d in ("history/snapshots", "decisions"):
        h.update(repr(sorted(os.listdir(os.path.join(REAL, d))) if os.path.isdir(os.path.join(REAL, d)) else "").encode())
    if os.path.isdir(os.path.join(REAL, ".git")):
        h.update(subprocess.run(["git", "-C", REAL, "rev-parse", "HEAD"], capture_output=True).stdout)
    return h.hexdigest()


def copy(name):
    dst = os.path.join(TMP, name)
    shutil.copytree(SRC, dst, ignore=shutil.ignore_patterns(".git", "__pycache__", ".arch.lock", ".build-check", "dist", "tests"))
    r = arch(dst, "sync")
    assert r.returncode == 0, r.stdout
    return dst


def arch(root, *a, env=None, cwd=None, py=PY):
    e = dict(os.environ)
    e.pop("ARCH_HOME", None)
    e.update(env or {})
    args = [py, os.path.join(root, "scripts", "arch.py")] + list(a)
    if "--root" not in a and not (env and "ARCH_HOME" in env) and cwd is None:
        args += ["--root", root]
    return subprocess.run(args, capture_output=True, text=True, env=e, cwd=cwd or TMP, timeout=300)


def h(root):
    return arch(root, "hash").stdout.strip()


def comp(root, cid, field="summary"):
    with open(os.path.join(root, "architecture.json"), encoding="utf-8") as f:
        return next(c for c in json.load(f)["components"] if c["id"] == cid)[field]


def patch(root, pid, sets, note="test"):
    p = os.path.join(TMP, "patch-%s-%s.json" % (os.path.basename(root), pid))
    with open(p, "w", encoding="utf-8") as f:
        json.dump({"patch_id": pid, "note": note,
                   "ops": [{"op": "set", "collection": "components", "id": c, "fields": fl} for c, fl in sets]}, f, ensure_ascii=False)
    return p


def other_life(root):
    """A structural change whatever the current data says (fixtures must not depend on the model's current values)."""
    return "CANDIDATE" if comp(root, "fr.lab-core", "lifecycle_status") != "CANDIDATE" else "FROZEN"


def tree_digest(root):
    hh = hashlib.sha256()
    for p in sorted(glob.glob(os.path.join(root, "**", "*"), recursive=True)):
        if os.path.isfile(p) and "/scripts/" not in p and not p.endswith(".sync-stamp"):
            hh.update(p[len(root):].encode())
            with open(p, "rb") as f:
                hh.update(f.read())
    return hh.hexdigest()


def consistent(root):
    r = arch(root, "status")
    return r.returncode == 0 and "ARCHITECTURE_UNCHANGED" in r.stdout, r.stdout


AGENT = r'''
import json, subprocess, sys, time
root, pid, cid, text, base, start = sys.argv[1:7]
while time.time() < float(start): time.sleep(0.005)
p = root + "/../patch-" + pid + ".json"
json.dump({"patch_id": pid, "note": pid, "ops": [{"op": "set", "collection": "components", "id": cid, "fields": {"summary": text}}]}, open(p, "w"))
r = subprocess.run([sys.executable, root + "/scripts/arch.py", "--root", root, "apply", "--base", base, "--patch", p], capture_output=True, text=True)
print(json.dumps({"pid": pid, "rc": r.returncode, "out": r.stdout}))
'''


def two_agents(root, a, b):
    """Two independent processes, same base, released at the same instant."""
    ag = os.path.join(TMP, "agent.py")
    with open(ag, "w") as f:
        f.write(AGENT)
    base, start = h(root), str(time.time() + 1.0)
    procs = [subprocess.Popen([PY, ag, root, pid, cid, text, base, start], stdout=subprocess.PIPE, text=True) for pid, cid, text in (a, b)]
    return [json.loads(p.communicate()[0]) for p in procs]


def scenario_concurrency():
    for label, a, b in (("different components", ("A1", "fr.discovery", "EDIT-A"), ("B1", "fr.lab-core", "EDIT-B")),
                        ("same component", ("A2", "fr.discovery", "EDIT-A"), ("B2", "fr.discovery", "EDIT-B"))):
        root = copy("conc-" + label.replace(" ", "-"))
        res = two_agents(root, a, b)
        ok = [r for r in res if r["rc"] == 0]
        rej = [r for r in res if r["rc"] != 0]
        check("concurrent apply (%s): exactly one wins, the other is explicitly rejected as stale" % label,
              len(ok) == 1 and len(rej) == 1 and "stale base" in rej[0]["out"], res)
        winner = ok[0]["pid"] if ok else None
        wa = a if winner == a[0] else b
        check("concurrent apply (%s): the winner's change is in the model" % label, ok and comp(root, wa[1]) == wa[2])
        # the loser reconciles: re-read, rebuild the patch on the current data, apply again
        la = b if wa is a else a
        r = arch(root, "apply", "--base", h(root), "--patch", patch(root, la[0] + "-retry", [(la[1], {"summary": la[2]})]))
        check("concurrent apply (%s): the rejected agent re-applies on the current data" % label, r.returncode == 0, r.stdout)
        if label == "different components":
            check("no lost update: both changes present", comp(root, a[1]) == a[2] and comp(root, b[1]) == b[2])
        else:
            check("same component: the later, explicitly re-applied value wins (no silent overwrite)", comp(root, la[1]) == la[2])
        c, out = consistent(root)
        check("after concurrent applies: model valid, views generated from the committed model digest", c, out)


def scenario_stale_dup_noop():
    root = copy("stale")
    old = h(root)
    r = arch(root, "apply", "--base", old, "--patch", patch(root, "S1", [("fr.discovery", {"summary": "first"})]))
    check("apply with the current base succeeds", r.returncode == 0, r.stdout)
    before = tree_digest(root)
    r = arch(root, "apply", "--base", old, "--patch", patch(root, "S2", [("fr.lab-core", {"summary": "late"})]))
    check("stale base -> ARCHITECTURE_SYNC_FAILED, nothing written", r.returncode == 2 and "stale base" in r.stdout and tree_digest(root) == before, r.stdout)
    p = patch(root, "S1", [("fr.discovery", {"summary": "first"})])
    r = arch(root, "apply", "--base", h(root), "--patch", p)
    check("duplicate patch (same id, same content) -> ARCHITECTURE_UNCHANGED, nothing written",
          r.returncode == 0 and "duplicate" in r.stdout and tree_digest(root) == before, r.stdout)
    r = arch(root, "apply", "--base", h(root), "--patch", patch(root, "S1", [("fr.discovery", {"summary": "other"})]))
    check("patch_id reused for different content -> rejected", r.returncode == 2 and "already used" in r.stdout and tree_digest(root) == before, r.stdout)
    snaps = sorted(os.listdir(os.path.join(root, "history", "snapshots")))
    r = arch(root, "apply", "--base", h(root), "--patch", patch(root, "N1", [("fr.discovery", {"summary": "first"})]))
    check("no-op patch -> ARCHITECTURE_UNCHANGED, no new version, nothing written",
          r.returncode == 0 and "no-op" in r.stdout and tree_digest(root) == before and sorted(os.listdir(os.path.join(root, "history", "snapshots"))) == snaps, r.stdout)
    r = arch(root, "apply", "--base", h(root), "--patch", patch(root, "S3", [("fr.lab-core", {"lifecycle_status": other_life(root)})]))
    check("structural patch -> new version + delta", r.returncode == 0 and "ARCHITECTURE DELTA" in r.stdout and
          len(os.listdir(os.path.join(root, "history", "snapshots"))) == len(snaps) + 1, r.stdout)
    r = arch(root, "apply", "--base", h(root), "--patch", patch(root, "S4", [("fr.lab-core", {"implementation_status": "BOGUS"})]))
    check("invalid result -> ARCHITECTURE_SYNC_FAILED (validation), nothing written", r.returncode == 2 and "validation" in r.stdout, r.stdout)
    with open(os.path.join(root, "architecture.json"), encoding="utf-8") as f:
        d = json.load(f)
    d["components"][0]["summary"] += " (direct edit)"
    with open(os.path.join(root, "architecture.json"), "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
    r = arch(root, "apply", "--base", h(root), "--patch", patch(root, "S5", [("fr.lab-core", {"summary": "x"})]))
    check("unsynced direct edit present -> apply refuses explicitly", r.returncode == 2 and "not synced" in r.stdout, r.stdout)


def scenario_cutoff():
    """set_meta: only evidence_cutoff, ISO date, monotonic, not after today; meta-only -> no new version."""
    import datetime
    root = copy("cutoff")
    snaps = lambda: sorted(os.listdir(os.path.join(root, "history", "snapshots")))
    meta = lambda: json.load(open(os.path.join(root, "architecture.json"), encoding="utf-8"))["meta"]
    today = datetime.date.today()
    cur = meta()["evidence_cutoff"]

    def ops_patch(pid, ops):
        p = os.path.join(TMP, "patch-cutoff-%s.json" % pid)
        with open(p, "w", encoding="utf-8") as f:
            json.dump({"patch_id": pid, "note": "cutoff test", "ops": ops}, f)
        return p

    def ev(eid, date):
        return {"op": "add", "collection": "evidence", "value": {"id": eid, "kind": "TEST_RESULT", "title": "cutoff acceptance probe",
                                                                  "ref": "tests/acceptance.py", "date": date, "basis": "DIRECT",
                                                                  "underlying_access": "LOCAL_ONLY"}}

    def rejected(label, pid, ops, expect):
        before = tree_digest(root)
        r = arch(root, "apply", "--base", h(root), "--patch", ops_patch(pid, ops))
        check("set_meta: %s -> ARCHITECTURE_SYNC_FAILED, nothing written" % label,
              r.returncode == 2 and "ARCHITECTURE_SYNC_FAILED" in r.stdout and expect in r.stdout and tree_digest(root) == before, r.stdout)

    # start one day before today so a forward move is always possible on the copy
    start = (today - datetime.timedelta(days=1)).isoformat()
    if cur > start:
        with open(os.path.join(root, "architecture.json"), encoding="utf-8") as f:
            d = json.load(f)
        d["meta"]["evidence_cutoff"] = start
        for x in d["evidence"] + d["components"]:  # keep the disposable copy valid under the lowered cutoff
            for k in ("date", "last_verified"):
                if isinstance(x.get(k), str) and x[k] > start:
                    x[k] = start
            cat = x.get("catalog") or {}
            for r in [cat] + cat.get("rounds", []):  # R&D catalog dates are bounded by the cutoff too
                for k in ("date", "started"):
                    if isinstance(r.get(k), str) and r[k] > start:
                        r[k] = start
        with open(os.path.join(root, "architecture.json"), "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=2)
        # the delta compares against the latest snapshot: lower its cutoff too, or a move back to the
        # real cutoff looks like "no change" (date-dependent failure once the real cutoff == today)
        # latest by version, the same order the tool uses (archlib.delta.list_snapshots); a plain name sort puts 0.9.0 after 0.10.0
        latest = max(snaps(), key=lambda n: tuple(int(x) for x in re.search(r"@(\d+)\.(\d+)\.(\d+)\.json$", n).groups()))
        sp = os.path.join(root, "history", "snapshots", latest)
        with open(sp, encoding="utf-8") as f:
            s = json.load(f)
        s["architecture"]["meta"]["evidence_cutoff"] = start
        with open(sp, "w", encoding="utf-8") as f:
            json.dump(s, f, ensure_ascii=False, indent=2)
        arch(root, "sync")
    cur = meta()["evidence_cutoff"]
    later = (datetime.date.fromisoformat(cur) + datetime.timedelta(days=1)).isoformat()
    rejected("evidence dated after the cutoff without set_meta", "C0", [ev("EV-CUTOFF-PROBE-0", later)], "dated after evidence_cutoff")
    rejected("backward cutoff", "C1", [{"op": "set_meta", "fields": {"evidence_cutoff": (datetime.date.fromisoformat(cur) - datetime.timedelta(days=1)).isoformat()}}], "backwards")
    rejected("future date", "C2", [{"op": "set_meta", "fields": {"evidence_cutoff": (today + datetime.timedelta(days=1)).isoformat()}}], "after today")
    rejected("other meta key", "C3", [{"op": "set_meta", "fields": {"architecture_version": "9.9.9"}}], "set_meta may only set evidence_cutoff")
    rejected("non-ISO date", "C4", [{"op": "set_meta", "fields": {"evidence_cutoff": "2026-13-01"}}], "ISO date")
    n = snaps()
    r = arch(root, "apply", "--base", h(root), "--patch", ops_patch("C5", [{"op": "set_meta", "fields": {"evidence_cutoff": later}}]))
    check("set_meta: forward cutoff accepted; meta-only -> ARCHITECTURE_UNCHANGED, no new version",
          r.returncode == 0 and "ARCHITECTURE_UNCHANGED" in r.stdout and "evidence_cutoff %s -> %s" % (cur, later) in r.stdout
          and meta()["evidence_cutoff"] == later and snaps() == n, r.stdout)
    c, out = consistent(root)
    check("set_meta: after a meta-only apply, model and views consistent", c, out)
    with open(os.path.join(root, "output", "manifest.json"), encoding="utf-8") as f:
        check("set_meta: regenerated views carry the new cutoff", json.load(f).get("evidence_cutoff") == later)
    # same patch: advance the cutoff to today and add evidence dated today (after the previous cutoff)
    t = today.isoformat()
    r = arch(root, "apply", "--base", h(root), "--patch", ops_patch("C6", [{"op": "set_meta", "fields": {"evidence_cutoff": t}}, ev("EV-CUTOFF-PROBE-1", t)]))
    with open(os.path.join(root, "architecture.json"), encoding="utf-8") as f:
        has = any(e["id"] == "EV-CUTOFF-PROBE-1" for e in json.load(f)["evidence"])
    check("set_meta: evidence dated after the old cutoff accepted when the same patch advances the cutoff",
          r.returncode == 0 and has and meta()["evidence_cutoff"] == t, r.stdout)


def scenario_decisions():
    """set_decision (ADR header status change + Status history), the Approval-Source rule, and `set` null removal."""
    import datetime
    sys.path.insert(0, os.path.join(SRC, "scripts"))
    from archlib.model import parse_adrs
    from archlib.validate import APPROVAL_SOURCE_REQUIRED_FROM as FROM
    root = copy("decisions")
    today = datetime.date.today().isoformat()
    snaps = lambda: sorted(os.listdir(os.path.join(root, "history", "snapshots")))
    adrs = parse_adrs(root)
    approved = [a for a in adrs if a["status"] == "APPROVED"]
    other = [a for a in adrs if a["status"] in ("PROPOSED", "RECORDED")]
    n = [0]

    def run(ops):
        n[0] += 1
        p = os.path.join(TMP, "patch-dec-%d.json" % n[0])
        with open(p, "w", encoding="utf-8") as f:
            json.dump({"patch_id": "DEC-%d" % n[0], "note": "decision test", "ops": ops}, f, ensure_ascii=False)
        return arch(root, "apply", "--base", h(root), "--patch", p)

    def rejected(label, ops, expect):
        before = tree_digest(root)
        r = run(ops)
        check("%s -> ARCHITECTURE_SYNC_FAILED, nothing written" % label,
              r.returncode == 2 and "ARCHITECTURE_SYNC_FAILED" in r.stdout and expect in r.stdout and tree_digest(root) == before, r.stdout)

    def sd(aid, fields, note="probe"):
        op = {"op": "set_decision", "id": aid, "fields": fields}
        if note is not None:
            op["note"] = note
        return op

    def text(a):
        with open(os.path.join(root, a["file"]), encoding="utf-8") as f:
            return f.read()

    def body(t):  # everything below the header block, without the Status history section
        ls = t.split("\n")
        i = 1
        while i < len(ls) and ls[i].startswith("- "):
            i += 1
        return "\n".join(ls[i:]).split("\n## Status history")[0].rstrip()

    def hd(eid, kind="HUMAN_DECISION"):
        cut = json.load(open(os.path.join(root, "architecture.json"), encoding="utf-8"))["meta"]["evidence_cutoff"]
        return {"op": "add", "collection": "evidence", "value": {"id": eid, "kind": kind, "title": "decision acceptance probe",
                                                                  "ref": "tests/acceptance.py", "date": cut, "basis": "DIRECT",
                                                                  "underlying_access": "LOCAL_ONLY"}}

    # old APPROVED ADRs without a source only warn
    old = [a for a in approved if (a["date"] or "") < FROM and not a.get("approval-source")]
    r = arch(root, "validate")
    check("approval source: APPROVED ADRs dated before %s without a source -> WARNING only (validate passes)" % FROM,
          old and r.returncode == 0 and all("WARN  %s: APPROVED needs '- Approval-Source:'" % a["id"] in r.stdout for a in old), r.stdout[-600:])

    # rejections at patch level
    tgt = approved[-1]
    rejected("set_decision: header key outside the allowlist (Date)", [sd(tgt["id"], {"Date": "2026-01-01"})], "not allowed")
    rejected("set_decision: missing note", [sd(tgt["id"], {"Status": "RECORDED"}, note=None)], "note")
    rejected("set_decision: empty note", [sd(tgt["id"], {"Status": "RECORDED"}, note="  ")], "note")
    rejected("set_decision: unknown ADR id", [sd("ADR-9999", {"Status": "RECORDED"})], "not found")

    # APPROVED -> RECORDED works, writes history, new version, body untouched
    before_text, n0 = text(tgt), snaps()
    r = run([sd(tgt["id"], {"Status": "RECORDED", "Approver": "", "Approval-Source": ""}, note="records implemented decisions; not a formal approval")])
    t = text(tgt)
    hdr = t.split("\n\n")[0].split("\n")
    check("set_decision: APPROVED -> RECORDED applied as a structural change (new version, Delta names it)",
          r.returncode == 0 and "Changed architecture decisions" in r.stdout and "%s: APPROVED -> RECORDED" % tgt["id"] in r.stdout
          and len(snaps()) == len(n0) + 1, r.stdout)
    check("set_decision: header rewritten (Status RECORDED, empty Approver and Approval-Source kept as keys)",
          "- Status: RECORDED" in hdr and "- Approver:" in hdr and "- Approval-Source:" in hdr, "\n".join(hdr))
    check("set_decision: Status history appended with today's date, old -> new and the note",
          t.rstrip().endswith("## Status history\n- %s APPROVED → RECORDED：records implemented decisions; not a formal approval" % today), t[-300:])
    check("set_decision: ADR body text untouched", body(t) == body(before_text))
    with open(os.path.join(root, "history", "CHANGELOG.md"), encoding="utf-8") as f:
        check("set_decision: CHANGELOG records the decision change", "%s: APPROVED -> RECORDED" % tgt["id"] in f.read())
    c, out = consistent(root)
    check("set_decision: model and views consistent afterwards", c, out)

    # a second change appends to the existing history section (created once)
    r = run([sd(tgt["id"], {"Scope": "probe scope"}, note="second entry")])
    t = text(tgt)
    check("set_decision: second change appends to the same Status history section",
          r.returncode == 0 and t.count("## Status history") == 1 and t.rstrip().endswith("- %s RECORDED → RECORDED：second entry" % today)
          and "- Scope: probe scope" in t, r.stdout + t[-300:])

    # moving to APPROVED needs an Approval-Source naming HUMAN_DECISION evidence, regardless of the ADR's date
    oth = other[0] if other else tgt
    rejected("set_decision -> APPROVED without Approval-Source (date %s)" % oth["date"],
             [sd(oth["id"], {"Status": "APPROVED", "Approver": "Duck"})], "Approval-Source")
    rejected("set_decision -> APPROVED with a non-HUMAN_DECISION source",
             [hd("EV-DEC-PROBE-TR", "TEST_RESULT"), sd(oth["id"], {"Status": "APPROVED", "Approver": "Duck", "Approval-Source": "EV-DEC-PROBE-TR"})],
             "Approval-Source")
    r = run([hd("EV-DEC-PROBE-HD"), sd(oth["id"], {"Status": "APPROVED", "Approver": "Duck", "Approval-Source": "EV-DEC-PROBE-HD（acceptance 探針）"})])
    check("set_decision -> APPROVED with a HUMAN_DECISION Approval-Source passes",
          r.returncode == 0 and "%s: %s -> APPROVED" % (oth["id"], oth["status"]) in r.stdout, r.stdout)

    # add_decision of a new-dated APPROVED ADR
    new_adr = "# ADR-0990: approval source probe\n- Status: APPROVED\n- Date: %s\n- Approver: Duck\n%s- Evidence:\n- Affects:\n\n## Decision\nprobe\n"
    rejected("add_decision: APPROVED ADR dated %s without Approval-Source" % FROM,
             [{"op": "add_decision", "file": "ADR-0990-probe.md", "text": new_adr % (FROM, "")}], "Approval-Source")
    r = run([{"op": "add_decision", "file": "ADR-0990-probe.md", "text": new_adr % (FROM, "- Approval-Source: EV-DEC-PROBE-HD\n")}])
    check("add_decision: APPROVED ADR with a HUMAN_DECISION Approval-Source passes", r.returncode == 0 and "ADR-0990" in r.stdout, r.stdout)

    # set: null removes an optional field; null on a required field fails validation
    r = run([{"op": "set", "collection": "components", "id": "fr.discovery", "fields": {"approved_by": oth["id"]}}])
    ok1 = r.returncode == 0 and comp(root, "fr.discovery", "approved_by") == oth["id"]
    r = run([{"op": "set", "collection": "components", "id": "fr.discovery", "fields": {"approved_by": None}}])
    with open(os.path.join(root, "architecture.json"), encoding="utf-8") as f:
        c0 = next(c for c in json.load(f)["components"] if c["id"] == "fr.discovery")
    check("set: null removes an optional field (approved_by)", ok1 and r.returncode == 0 and "approved_by" not in c0, r.stdout)
    rejected("set: null on a required field (summary)", [{"op": "set", "collection": "components", "id": "fr.discovery", "fields": {"summary": None}}],
             "validation")


RETRY = r'''
import json, subprocess, sys, time
root, pid, cid, start = sys.argv[1:5]
while time.time() < float(start): time.sleep(0.005)
for attempt in range(40):
    base = subprocess.run([sys.executable, root + "/scripts/arch.py", "--root", root, "hash"], capture_output=True, text=True).stdout.strip()
    p = "%s/../patch-%s-%d.json" % (root, pid, attempt)
    json.dump({"patch_id": "%s-%d" % (pid, attempt), "ops": [{"op": "set", "collection": "components", "id": cid, "fields": {"summary": "STRESS " + pid}}]}, open(p, "w"))
    r = subprocess.run([sys.executable, root + "/scripts/arch.py", "--root", root, "apply", "--base", base, "--patch", p], capture_output=True, text=True)
    if r.returncode == 0:
        print(json.dumps({"pid": pid, "attempts": attempt + 1})); sys.exit(0)
    if "stale base" not in r.stdout and "lock held" not in r.stdout:
        print(json.dumps({"pid": pid, "error": r.stdout})); sys.exit(1)
print(json.dumps({"pid": pid, "error": "gave up"})); sys.exit(1)
'''


def scenario_stress():
    root = copy("stress")
    with open(os.path.join(root, "architecture.json"), encoding="utf-8") as f:
        ids = [c["id"] for c in json.load(f)["components"]][:6]
    ag = os.path.join(TMP, "retry.py")
    with open(ag, "w") as f:
        f.write(RETRY)
    start = str(time.time() + 1.5)
    procs = [subprocess.Popen([PY, ag, root, "P%d" % i, cid, start], stdout=subprocess.PIPE, text=True) for i, cid in enumerate(ids)]
    res = [json.loads(p.communicate()[0] or "{}") for p in procs]
    lost = [cid for i, cid in enumerate(ids) if comp(root, cid) != "STRESS P%d" % i]
    check("stress: 6 processes contend (reject stale -> re-read -> retry); every change lands, none lost",
          all("attempts" in r for r in res) and not lost, {"res": res, "lost": lost})
    c, out = consistent(root)
    check("stress: model valid and views match the final model digest", c and not glob.glob(os.path.join(root, ".arch.lock*")), out)


FAULT = r'''
import os, sys
root, mode, base, patch = sys.argv[1:5]
sys.path.insert(0, root + "/scripts")
sys.argv = ["arch.py", "--root", root, "apply", "--base", base, "--patch", patch]
import arch as A
if mode == "render":
    def boom(*a, **k): raise RuntimeError("synthetic renderer failure")
    A.R.build_report = boom
elif mode == "kill-mid-swap":
    real = A.T._atomic_copy
    n = {"i": 0}
    def flaky(src, dst):
        real(src, dst)
        n["i"] += 1
        if dst.endswith("architecture.json"):
            os._exit(9)  # killed after the data file, before history and views
    A.T._atomic_copy = flaky
elif mode == "kill-before-swap":
    def die(*a, **k): os._exit(9)
    A.T.swap_in = die
sys.exit(A.main(sys.argv[1:]))
'''


def scenario_faults():
    fp = os.path.join(TMP, "fault.py")
    with open(fp, "w") as f:
        f.write(FAULT)
    root = copy("render")
    before = tree_digest(root)
    r = subprocess.run([PY, fp, root, "render", h(root), patch(root, "R1", [("fr.lab-core", {"lifecycle_status": other_life(root)})])],
                       capture_output=True, text=True)
    check("rendering failure -> ARCHITECTURE_SYNC_FAILED, no success claimed, real tree byte-identical",
          r.returncode == 2 and "ARCHITECTURE_SYNC_FAILED" in r.stdout and "DELTA" not in r.stdout and tree_digest(root) == before, r.stdout + r.stderr)
    c, out = consistent(root)
    check("after rendering failure: still consistent", c, out)

    root = copy("kill-before")
    before = tree_digest(root)
    r = subprocess.run([PY, fp, root, "kill-before-swap", h(root), patch(root, "K0", [("fr.lab-core", {"lifecycle_status": other_life(root)})])])
    check("process killed before the swap -> real tree byte-identical", r.returncode == 9 and tree_digest(root) == before)
    shutil.rmtree(os.path.join(root, ".arch.lock"), ignore_errors=True)  # dead owner: Lock would also take it over

    root = copy("kill-mid")
    want = other_life(root)
    r = subprocess.run([PY, fp, root, "kill-mid-swap", h(root), patch(root, "K1", [("fr.lab-core", {"lifecycle_status": other_life(root)})])])
    try:
        with open(os.path.join(root, "architecture.json"), encoding="utf-8") as f:
            json.load(f)
        valid = True
    except ValueError:
        valid = False
    check("interrupted write (killed mid-swap): architecture.json is complete, valid JSON", r.returncode == 9 and valid)
    st = arch(root, "status")
    check("interrupted write: status reports it (no silent success)", st.returncode == 1 and "interrupted" in st.stdout, st.stdout)
    r = arch(root, "apply", "--base", h(root), "--patch", patch(root, "K2", [("fr.discovery", {"summary": "after crash"})]))
    check("interrupted write: next apply refuses until recovered", r.returncode == 2, r.stdout)
    r = arch(root, "sync")
    c, out = consistent(root)
    check("interrupted write: `sync` completes it; model and views consistent", r.returncode == 0 and c and comp(root, "fr.lab-core", "lifecycle_status") == want, r.stdout + out)


def scenario_fail_closed():
    root = copy("fc")
    prod = copy("fc-prod")  # stands in for the production tree whose scripts an agent might call by absolute path
    pbefore = tree_digest(prod)
    for label, env in (("ARCH_HOME missing dir", {"ARCH_HOME": "/nonexistent/arch"}), ("ARCH_HOME empty", {"ARCH_HOME": " "})):
        r = arch(prod, "hash", env=env)
        check("fail closed: %s -> exit 3, no fallback to the default tree" % label, r.returncode == 3 and "architecture root" in r.stdout, r.stdout)
    work = os.path.join(TMP, "work-marker")
    os.makedirs(os.path.join(work, "sub"))
    with open(os.path.join(work, ".arch-home"), "w") as f:
        f.write(root)
    r = arch(prod, "where", cwd=os.path.join(work, "sub"))
    check("marker: production script run inside a test workdir acts on the test copy", r.returncode == 0 and r.stdout.strip() == os.path.realpath(root), r.stdout)
    r = arch(prod, "apply", "--base", h(root), "--patch", patch(root, "M1", [("fr.discovery", {"summary": "via marker"})]), cwd=os.path.join(work, "sub"))
    check("marker: apply via the production script lands in the copy; production untouched",
          r.returncode == 0 and comp(root, "fr.discovery") == "via marker" and tree_digest(prod) == pbefore, r.stdout)
    r = arch(prod, "where", cwd=work, env={"ARCH_HOME": prod})
    check("marker and ARCH_HOME disagree -> exit 3", r.returncode == 3 and "conflicting" in r.stdout, r.stdout)
    with open(os.path.join(work, ".arch-home"), "w") as f:
        f.write("/nonexistent/arch")
    r = arch(prod, "hash", cwd=work)
    check("invalid marker -> exit 3", r.returncode == 3, r.stdout)
    with open(os.path.join(work, ".arch-home"), "w") as f:
        f.write("")
    r = arch(prod, "where", cwd=work)
    check("empty marker -> exit 3", r.returncode == 3, r.stdout)
    e = dict(os.environ, ARCH_HOME="/nonexistent/arch")
    hk = subprocess.run([PY, os.path.join(prod, "scripts", "arch-hook.py")], input="{}", capture_output=True, text=True, env=e)
    check("Stop hook with an invalid ARCH_HOME does nothing (no fallback, no block)", hk.returncode == 0 and hk.stdout.strip() == "{}", hk.stdout)
    check("fail-closed scenarios left the production stand-in untouched", tree_digest(prod) == pbefore)


def scenario_determinism():
    pys = [p for p in ("/usr/bin/python3", os.path.join(HOME, ".hermes/tools/python-3.14.9+20261021-darwin-arm64/bin/python3"),
                       shutil.which("python3")) if p and os.path.isfile(p)]
    manifests = {}
    for i, p in enumerate(pys):
        root = os.path.join(TMP, "det%d" % i)
        shutil.copytree(SRC, root, ignore=shutil.ignore_patterns(".git", "__pycache__", "tests"))
        v = subprocess.run([p, "--version"], capture_output=True, text=True).stdout.strip()
        subprocess.run([p, os.path.join(root, "scripts", "arch.py"), "--root", root, "build"], capture_output=True, text=True)
        with open(os.path.join(root, "output", "manifest.json"), encoding="utf-8") as f:
            manifests[v] = f.read()
    check("views byte-identical across %s" % ", ".join(manifests), len(set(manifests.values())) == 1 and len(manifests) >= 2, list(manifests))
    root = os.path.join(TMP, "det0")
    st = subprocess.run([pys[0], os.path.join(root, "scripts", "arch.py"), "--root", root, "status"], capture_output=True, text=True)
    st2 = subprocess.run([pys[-1], os.path.join(root, "scripts", "arch.py"), "--root", root, "status"], capture_output=True, text=True)
    check("status agrees across interpreters (no false 'stale')", st.returncode == 0 and st2.returncode == 0, st.stdout + st2.stdout)


def scenario_catalog():
    """R&D catalog: two ladders, over-claims rejected, frozen != deployed, no local paths in public text, glossary links."""
    root = copy("catalog")
    model = lambda: json.load(open(os.path.join(root, "architecture.json"), encoding="utf-8"))
    snaps = lambda: os.listdir(os.path.join(root, "history", "snapshots"))
    test_ev = next(e["id"] for e in model()["evidence"] if e["kind"] == "TEST_RESULT")
    cut = model()["meta"]["evidence_cutoff"]

    def ops_patch(pid, ops):
        p = os.path.join(TMP, "patch-catalog-%s.json" % pid)
        with open(p, "w", encoding="utf-8") as f:
            json.dump({"patch_id": pid, "note": "catalog test", "ops": ops}, f, ensure_ascii=False)
        return p

    def probe(cid, life="FROZEN", impl="IMPLEMENTED", ver="PARTIAL", dep="LAB_ONLY", maturity="PROTOTYPE", level="SYNTHETIC_VERIFIED",
              abbr="PRB", terms=None, ref_ev=None):
        cat = {"category": "MODULE", "name_en": "Probe Module", "abbr": abbr, "name_zh": "測試模組", "scope": "acceptance probe",
               "maturity": maturity, "verification_level": level, "basis": "probe", "started": cut}
        if level != "NOT_VERIFIED":
            cat["verified_by"] = [ref_ev or test_ev]
        if terms:
            cat["terms"] = terms
        return {"op": "add", "collection": "components", "value": {
            "id": cid, "name": "Probe", "summary": "probe", "description": "probe", "layer": "mini-rnd", "kind": "repo",
            "responsibility": "probe", "repository": "probe", "source_path": "LOCAL_ONLY", "commit": "NOT_APPLICABLE",
            "execution_environment": "MINI_CLI", "implementation_status": impl, "verification_status": ver, "deployment_status": dep,
            "lifecycle_status": life, "last_verified": cut if ver in ("PARTIAL", "VERIFIED") else None,
            "last_verified_basis": "DIRECT" if ver in ("PARTIAL", "VERIFIED") else "NONE",
            "evidence": [ref_ev or test_ev], "known_limitations": ["probe"], "owner": "probe", "catalog": cat}}

    def rejected(label, pid, ops, expect):
        before = tree_digest(root)
        r = arch(root, "apply", "--base", h(root), "--patch", ops_patch(pid, ops))
        check("catalog: %s -> ARCHITECTURE_SYNC_FAILED, nothing written" % label,
              r.returncode == 2 and "ARCHITECTURE_SYNC_FAILED" in r.stdout and expect in r.stdout and tree_digest(root) == before, r.stdout[-400:])

    rejected("FROZEN prototype catalogued as DEPLOYED", "K1", [probe("rnd.probe-a", maturity="DEPLOYED")], "FROZEN research prototype")
    rejected("FROZEN prototype catalogued as PRODUCTION_VERIFIED", "K2", [probe("rnd.probe-a", level="PRODUCTION_VERIFIED")], "FROZEN research prototype")
    rejected("PLANNED with an implementation", "K3", [probe("rnd.probe-a", life="PROPOSED", maturity="PLANNED")], "PLANNED needs")
    rejected("proposal catalogued as PROTOTYPE", "K4",
             [probe("rnd.probe-a", life="PROPOSED", impl="NOT_STARTED", ver="UNVERIFIED", dep="NOT_DEPLOYED")], "can only be catalogued as PLANNED")
    rejected("HUMAN_VERIFIED without a human decision", "K5", [probe("rnd.probe-a", level="HUMAN_VERIFIED")], "needs a DIRECT HUMAN_DECISION")
    rejected("SYNTHETIC_VERIFIED without test evidence", "K6", [probe("rnd.probe-a", ver="UNVERIFIED")], "needs verification_status PARTIAL")
    rejected("local path in an evidence ref", "K7", [{"op": "add", "collection": "evidence", "value": {
        "id": "EV-PROBE-PATH", "kind": "FILE", "title": "probe", "ref": "~" + "/probe/file.md", "date": cut, "basis": "DIRECT",
        "underlying_access": "LOCAL_ONLY"}}], "local filesystem path")
    rejected("glossary term naming an unknown component", "K8", [{"op": "add", "collection": "glossary", "value": {
        "id": "T.probe", "term": "Probe", "zh": "測試", "category": "METHOD", "definition": "probe", "components": ["rnd.nope"]}}], "unknown component")
    rejected("capability above its implementing component", "K9", [probe("rnd.probe-a"), {"op": "add", "collection": "glossary", "value": {
        "id": "T.probe", "term": "Probe", "zh": "測試", "category": "CAPABILITY", "definition": "probe", "components": ["rnd.probe-a"],
        "maturity": "DEPLOYED", "verification_level": "SYNTHETIC_VERIFIED"}}], "above an implementing component")
    rejected("duplicate catalog abbreviation", "K10", [probe("rnd.probe-a"), probe("rnd.probe-b")], "catalog abbreviation PRB")
    nocat = probe("rnd.probe-a")
    del nocat["value"]["catalog"]
    rejected("R&D component without a catalog entry", "K13", [nocat], "needs a catalog entry")
    rejected("capability listing a PLANNED item as implementer", "K14", [
        probe("rnd.probe-a"), probe("rnd.probe-p", life="PROPOSED", impl="NOT_STARTED", ver="UNVERIFIED", dep="NOT_DEPLOYED",
                                    maturity="PLANNED", level="NOT_VERIFIED", abbr="PRP"),
        {"op": "add", "collection": "glossary", "value": {"id": "T.probe", "term": "Probe", "zh": "測試", "category": "CAPABILITY",
         "definition": "probe", "components": ["rnd.probe-a", "rnd.probe-p"], "maturity": "PROTOTYPE", "verification_level": "SYNTHETIC_VERIFIED"}}],
        "use planned_in")
    rejected("verification level citing no test result", "K15", [probe("rnd.probe-a", ref_ev=next(
        e["id"] for e in model()["evidence"] if e["kind"] == "REPO_COMMIT"))], "needs a TEST_RESULT in catalog.verified_by")
    rejected("duplicate glossary abbreviation", "K16", [{"op": "add", "collection": "glossary", "value": {
        "id": "T.probe%d" % i, "term": "Probe %d" % i, "zh": "測試", "category": "METHOD", "definition": "probe", "abbr": "PRBX"}} for i in (1, 2)],
        "glossary abbreviation PRBX")
    rejected("system temp path in an evidence ref", "K17", [{"op": "add", "collection": "evidence", "value": {
        "id": "EV-PROBE-TMP", "kind": "FILE", "title": "probe", "ref": "/" + "tmp/probe/file.md", "date": cut, "basis": "DIRECT",
        "underlying_access": "LOCAL_ONLY"}}], "local filesystem path")
    late = probe("rnd.probe-a")
    late["value"]["catalog"]["rounds"] = [{"round": "R9", "status": "probe", "date": "2099-01-01"}]
    rejected("catalog round dated after the evidence cutoff", "K18", [late], "after evidence_cutoff")
    bad_day = probe("rnd.probe-a")
    bad_day["value"]["catalog"]["rounds"] = [{"round": "R1", "status": "probe", "date": "2026-02-31"}]
    rejected("catalog date that is not a calendar date", "K19", [bad_day], "not a real calendar date")
    rejected("PLANNED capability claiming a verification level", "K21", [probe("rnd.probe-a"), {"op": "add", "collection": "glossary", "value": {
        "id": "T.probe", "term": "Probe", "zh": "測試", "category": "CAPABILITY", "definition": "probe", "components": ["rnd.probe-a"],
        "maturity": "PLANNED", "verification_level": "SYNTHETIC_VERIFIED"}}], "can only carry verification level NOT_VERIFIED")
    rejected("PLANNED capability listing an implementer", "K22", [probe("rnd.probe-a"), {"op": "add", "collection": "glossary", "value": {
        "id": "T.probe", "term": "Probe", "zh": "測試", "category": "CAPABILITY", "definition": "probe", "components": ["rnd.probe-a"],
        "maturity": "PLANNED", "verification_level": "NOT_VERIFIED"}}], "a PLANNED capability has no implementation")
    rejected("file URL in an evidence ref", "K20", [{"op": "add", "collection": "evidence", "value": {
        "id": "EV-PROBE-URL", "kind": "FILE", "title": "probe", "ref": "file" + ":///probe/file.md", "date": cut, "basis": "DIRECT",
        "underlying_access": "LOCAL_ONLY"}}], "local filesystem path")
    n = len(snaps())
    view = {"op": "add", "collection": "views", "value": {"id": "L1.rnd-probe", "level": "L1", "title": "probe", "summary": "probe",
                                                         "state": "TARGET", "type": "graph", "groups": [{"id": "g", "title": "g", "members": ["rnd.probe-a"]}]}}
    term = {"op": "add", "collection": "glossary", "value": {"id": "T.probe", "term": "Probe Capability", "zh": "測試能力", "category": "CAPABILITY",
                                                             "definition": "probe", "components": ["rnd.probe-a"], "maturity": "PROTOTYPE",
                                                             "verification_level": "SYNTHETIC_VERIFIED"}}
    r = arch(root, "apply", "--base", h(root), "--patch", ops_patch("K11", [probe("rnd.probe-a", terms=["T.probe"]), term, view]))
    out = os.path.join(root, "output")
    pages = {fn: open(os.path.join(out, fn), encoding="utf-8").read() for fn in ("rnd.html", "glossary.html", "maturity.html")
             if os.path.isfile(os.path.join(out, fn))}
    check("catalog: valid module + capability term + view applied; rnd / glossary / maturity pages list them",
          r.returncode == 0 and len(snaps()) == n + 1 and len(pages) == 3 and "Probe Module（PRB）" in pages["rnd.html"]
          and "Probe Capability" in pages["glossary.html"] and "Probe Module" in pages["maturity.html"], r.stdout[-400:])
    cat = dict(next(c for c in model()["components"] if c["id"] == "rnd.probe-a")["catalog"], verification_level="NOT_VERIFIED")
    cat.pop("verified_by", None)
    term2 = dict(term["value"], verification_level="NOT_VERIFIED")
    r = arch(root, "apply", "--base", h(root), "--patch", ops_patch("K12", [
        {"op": "set", "collection": "components", "id": "rnd.probe-a", "fields": {"catalog": cat}},
        {"op": "set", "collection": "glossary", "id": "T.probe", "fields": {k: v for k, v in term2.items() if k != "id"}}]))
    check("catalog: a verification-level change is structural (new version, shown in the delta)",
          r.returncode == 0 and len(snaps()) == n + 2 and "catalog.verification_level SYNTHETIC_VERIFIED -> NOT_VERIFIED" in r.stdout, r.stdout[-400:])
    c, o = consistent(root)
    check("catalog: model and views consistent after catalog changes", c, o)
    r = arch(root, "localref", "EV-PROBE.ref", "/tmp/probe-location")
    rr = arch(root, "localref", "EV-PROBE.ref")
    ignored = ".local-refs.json" in open(os.path.join(root, ".gitignore"), encoding="utf-8").read()
    allowed = any(l.strip() == ".local-refs.json" for l in open(os.path.join(root, "bundle-allowlist.txt"), encoding="utf-8"))
    check("localref: location recorded outside the published model (git-ignored, not allowlisted, mode 600)",
          r.returncode == 0 and rr.stdout.strip() == "/tmp/probe-location" and ignored and not allowed
          and oct(os.stat(os.path.join(root, ".local-refs.json")).st_mode & 0o777) == "0o600"
          and "/tmp/probe-location" not in open(os.path.join(root, "architecture.json"), encoding="utf-8").read(), r.stdout + rr.stdout)


def scenario_publish():
    root = copy("pub")
    remote = os.path.join(TMP, "remote.git")
    g = lambda *a, c=root: subprocess.run(["git", "-C", c] + list(a), capture_output=True, text=True)
    subprocess.run(["git", "init", "-q", "--bare", remote])
    shutil.copytree(os.path.join(SRC, "tests"), os.path.join(root, "tests"))
    for x in (["init", "-q", "-b", "main"], ["config", "user.email", "lab" + "@" + "example.invalid"], ["config", "user.name", "lab"],
              ["remote", "add", "origin", remote]):
        g(*x)
    os.remove(os.path.join(root, ".sync-stamp")) if os.path.exists(os.path.join(root, ".sync-stamp")) else None
    subprocess.run(["sh", os.path.join(root, "scripts", "install-hooks.sh")], capture_output=True)
    os.remove(os.path.join(root, ".git", "hooks", "post-commit"))  # push explicitly below (no background race in the test)
    g("add", "-A")
    g("commit", "-q", "-m", "clean")
    r = arch(root, "publish-check")
    check("publish-check: clean commit -> PUBLISH_OK", r.returncode == 0 and "PUBLISH_OK" in r.stdout, r.stdout)
    r = g("push", "-q", "origin", "main")
    check("pre-push: clean commit is pushed", r.returncode == 0, r.stderr)

    def bad(label, mutate, expect):
        mutate()
        g("add", "-A")
        g("commit", "-q", "-m", label)
        rr = g("push", "-q", "origin", "main")
        remote_head = subprocess.run(["git", "--git-dir", remote, "rev-parse", "main"], capture_output=True, text=True).stdout.strip()
        local_head = g("rev-parse", "HEAD").stdout.strip()
        check("pre-push blocks: %s" % label, rr.returncode != 0 and expect in rr.stderr and remote_head != local_head, rr.stderr[-300:])
        g("reset", "-q", "--hard", "HEAD~1")

    def add_file():
        with open(os.path.join(root, "internal-notes.md"), "w") as f:
            f.write("local only\n")
    bad("file outside the publishable allowlist", add_file, "not in bundle-allowlist")

    def add_secret():
        with open(os.path.join(root, "README.md"), "a") as f:
            f.write("\ncontact: someone" + "@" + "example.com\n")
    bad("leak-scan hit (email) in an allowlisted file", add_secret, "email address")

    def stale_views():
        with open(os.path.join(root, "architecture.json"), encoding="utf-8") as f:
            d = json.load(f)
        d["components"][0]["summary"] += " (not rendered)"
        with open(os.path.join(root, "architecture.json"), "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=2)
    bad("views not generated from the committed model", stale_views, "not generated from the committed model")

    deny = os.path.join(TMP, "deny.txt")
    with open(deny, "w", encoding="utf-8") as f:
        f.write("RESTRICTED-PROBE-TERM\n")
    os.environ["ARCH_DENYLIST"] = deny

    def add_term():
        with open(os.path.join(root, "README.md"), "a") as f:
            f.write("\nRESTRICTED-PROBE-TERM\n")
    bad("local-denylist term", add_term, "denylist")
    del os.environ["ARCH_DENYLIST"]

    def hidden_in_middle():  # a leak in an intermediate commit, removed again before the tip
        with open(os.path.join(root, "README.md"), "a") as f:
            f.write("\ncontact: someone" + "@" + "example.com\n")
        g("add", "-A")
        g("commit", "-q", "-m", "leak")
        g("revert", "--no-edit", "HEAD")
        g("reset", "-q", "--soft", "HEAD~1")
    bad("leak in an intermediate commit (tip is clean)", hidden_in_middle, "email address")
    g("reset", "-q", "--hard", "HEAD~1")

    def path_in_history():
        with open(os.path.join(root, "history", "CHANGELOG.md"), "a", encoding="utf-8") as f:
            f.write("\nsee " + "~" + "/somewhere/notes.md\n")
    bad("local filesystem path in published history", path_in_history, "local filesystem path")


def main():
    before = fingerprint()
    try:
        for s in (scenario_concurrency, scenario_stress, scenario_stale_dup_noop, scenario_cutoff, scenario_decisions, scenario_faults, scenario_fail_closed, scenario_determinism, scenario_catalog, scenario_publish):
            try:
                s()
            except Exception as e:
                check("%s ran without crashing" % s.__name__, False, "%s: %s" % (type(e).__name__, e))
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    after = fingerprint()
    check("real architecture tree and global agent settings untouched", after == before,
          "changed during the run - another writer? HEAD %s" % subprocess.run(["git", "-C", REAL, "log", "-1", "--format=%h %ci %s"],
                                                                               capture_output=True, text=True).stdout.strip())
    bad = [r for r in results if not r["ok"]]
    for r in results:
        print("%s  %s%s" % ("PASS" if r["ok"] else "FAIL", r["name"], "   [%s]" % r["detail"] if r["detail"] else ""))
    print("acceptance: %d/%d passed" % (len(results) - len(bad), len(results)))
    if "--json" in sys.argv:
        with open(sys.argv[sys.argv.index("--json") + 1], "w", encoding="utf-8") as f:
            json.dump({"passed": len(results) - len(bad), "total": len(results), "results": results}, f, ensure_ascii=False, indent=2)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
