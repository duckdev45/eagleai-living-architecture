"""Self-test: apply a synthetic component state change to a TEMP COPY and prove that
validation, generation, delta, release and concurrency guards behave. The real tree is never modified."""
import contextlib
import copy
import io
import json
import os
import re
import shutil
import sys
import tempfile

from . import delta as D
from . import validate as V
from .model import Arch, dump_json, load_json

PICK = "fr.lab-core"  # synthetic target; must exist in architecture.json


def _hash_tree(root):
    import hashlib
    h = hashlib.sha256()
    for rel in ("architecture.json", "views.json"):
        with open(os.path.join(root, rel), "rb") as f:
            h.update(f.read())
    return h.hexdigest()


def run(root):
    sys.path.insert(0, os.path.join(root, "scripts"))
    import arch as CLI  # same package as caller
    results = []

    def check(name, ok, detail=""):
        results.append((name, bool(ok), detail))

    before_real = _hash_tree(root)
    tmp = tempfile.mkdtemp(prefix="arch-selftest-")
    work = os.path.join(tmp, "arch")
    try:
        shutil.copytree(root, work, ignore=shutil.ignore_patterns(".git", "output", "dist", "__pycache__", ".arch.lock", ".build-check"))
        A0 = Arch.load(work)
        check("synthetic target %s exists" % PICK, PICK in A0.comps)
        if PICK not in A0.comps:
            return _report(results, tmp)
        m0 = CLI.build(work, quiet=True)
        with contextlib.redirect_stdout(io.StringIO()):
            rc0 = CLI.cmd_status(work)
        check("fresh copy: status = ARCHITECTURE_UNCHANGED (no meaningless update)", rc0 == 0)

        # --- non-structural edit must not create a version ---
        arch = load_json(os.path.join(work, "architecture.json"))
        for c in arch["components"]:
            if c["id"] == PICK:
                c["last_verified"] = arch["meta"]["evidence_cutoff"]
                c["last_verified_basis"] = "DIRECT"
        dump_json(arch, os.path.join(work, "architecture.json"))
        snaps0 = D.list_snapshots(work)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = CLI.cmd_sync(work)
        check("non-structural refresh -> ARCHITECTURE_UNCHANGED, no new snapshot",
              rc == 0 and "ARCHITECTURE_UNCHANGED" in buf.getvalue() and D.list_snapshots(work) == snaps0, buf.getvalue().strip()[:120])
        m_refresh = CLI.build(work, quiet=True)
        base_before_edit = CLI.baseline_hash(work)  # what `arch.py hash` printed before the structural edit

        # --- invalid synthetic change must be rejected ---
        bad = copy.deepcopy(arch)
        for c in bad["components"]:
            if c["id"] == PICK:
                c["deployment_status"] = "DEPLOYED"
        dump_json(bad, os.path.join(work, "architecture.json"))
        errs, _ = V.validate_all(work, scan=False)
        check("DEPLOYED without deployment evidence is rejected (POC pass != deployed)",
              any(PICK in e and "DEPLOYMENT evidence" in e for e in errs))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = CLI.cmd_sync(work)
        check("sync on invalid data -> ARCHITECTURE_SYNC_FAILED (exit 2)", rc == 2 and "ARCHITECTURE_SYNC_FAILED" in buf.getvalue())

        # --- valid synthetic status change ---
        good = copy.deepcopy(arch)
        good["evidence"].append({"id": "EV-SYNTHETIC-DEPLOY", "kind": "DEPLOYMENT", "title": "SYNTHETIC deployment evidence (self-test only)",
                                 "ref": "selftest", "date": arch["meta"]["evidence_cutoff"], "basis": "DIRECT", "underlying_access": "SHAREABLE"})
        for c in good["components"]:
            if c["id"] == PICK:
                c["deployment_status"] = "DEPLOYED"
                c["evidence"] = c["evidence"] + ["EV-SYNTHETIC-DEPLOY"]
        dump_json(good, os.path.join(work, "architecture.json"))
        errs, _ = V.validate_all(work, scan=False)
        check("valid synthetic change passes validation", not errs, "; ".join(errs[:2]))

        # Phase A: regenerate WITHOUT a release (version stamp unchanged) -> only affected views may change
        m1 = CLI.build(work, quiet=True)
        A1 = Arch.load(work)
        direct, touched_any = set(), set()
        for vid, v in A1.views.items():
            if v["type"] in ("change", "compare"):
                continue
            res = A1.resolve_view(vid)
            if any(n["comp"] == PICK for n in res["nodes"].values()):
                direct.add(vid)
            if res["touched"] & ({PICK} | set(A1.ancestors(PICK))):
                touched_any.add(vid)
        changed = set(k for k in m1["views"] if m1["views"][k] != m_refresh["views"].get(k))
        non_structural = set(k for k, v in A1.views.items() if v["type"] in ("change",))
        check("views that show %s regenerated (%d)" % (PICK, len(direct)), bool(direct) and direct <= changed)
        unexpected = changed - touched_any - non_structural - set(k for k, v in A1.views.items() if v["type"] == "compare")
        check("views NOT touching %s are byte-identical" % PICK, not unexpected, ", ".join(sorted(unexpected)))
        vid0 = sorted(direct)[0] if direct else None
        if vid0:
            with open(os.path.join(work, "output", "svg", vid0 + ".svg"), encoding="utf-8") as f:
                svg = f.read()
            i = svg.find("<title>%s\n" % PICK)
            seg = svg[i:i + 1100] if i >= 0 else ""
            check("node colour/state in SVG follows the data (deployment=DEPLOYED, amber)", "deployment=DEPLOYED" in seg and "#fbbf24" in seg)
        check("class derived from data: %s lab-verified -> live-unverified" % PICK,
              A0.classify(PICK) == "lab-verified" and A1.classify(PICK) == "live-unverified", "%s -> %s" % (A0.classify(PICK), A1.classify(PICK)))

        # completion hook: edited-but-unsynced data -> block once; synced / already-continued -> silent
        import subprocess
        hook = os.path.join(work, "scripts", "arch-hook.py")
        env = dict(os.environ, ARCH_HOME=work)
        def run_hook(stdin):
            r = subprocess.run([sys.executable, hook], input=stdin, capture_output=True, text=True, env=env, timeout=30)
            return json.loads(r.stdout or "{}")
        check("completion hook blocks when data is edited but not synced", run_hook("{}").get("decision") == "block")
        check("completion hook does not loop (stop_hook_active)", run_hook('{"stop_hook_active": true}') == {})

        # Phase B: release path (base recorded BEFORE the edit must still be accepted)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = CLI.cmd_sync(work, base=base_before_edit, note="synthetic self-test")
        out = buf.getvalue()
        check("sync releases a new version and prints the delta", rc == 0 and "ARCHITECTURE DELTA" in out and "deployment: LAB_ONLY -> DEPLOYED" in out, out.strip().splitlines()[0] if out.strip() else "")
        snaps = D.list_snapshots(work)
        check("new snapshot + delta + changelog written", len(snaps) == len(snaps0) + 1 and
              os.path.isfile(os.path.join(work, "history", "deltas", "delta@%s.json" % snaps[-1])) and snaps[-1] in open(os.path.join(work, "history", "CHANGELOG.md"), encoding="utf-8").read())
        with open(os.path.join(work, "output", "svg", "CHG.latest.svg"), encoding="utf-8") as f:
            chg = f.read()
        check("Change view lists the changed component", "異動 Changed" in chg and A1.comps[PICK]["name"] in chg)
        with contextlib.redirect_stdout(io.StringIO()):
            rc = CLI.cmd_status(work)
        check("after sync: status = ARCHITECTURE_UNCHANGED", rc == 0)
        check("completion hook silent after sync", run_hook("{}") == {})
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = CLI.cmd_sync(work)
        check("second sync -> ARCHITECTURE_UNCHANGED, no new version", rc == 0 and "ARCHITECTURE_UNCHANGED" in buf.getvalue() and len(D.list_snapshots(work)) == len(snaps))

        # --- leak scan must catch a secret-shaped string (synthetic, built at runtime) ---
        probe = os.path.join(work, "leak-probe.md")
        with open(probe, "w", encoding="utf-8") as f:
            f.write("synthetic: " + "gh" + "p_" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6Q7r8" + "\n")
        check("leak scan blocks a secret-shaped string", any("leak-probe.md" in x for x in V.leak_scan(work)))
        os.remove(probe)

        # --- concurrency guards ---
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = CLI.cmd_sync(work, base="0000000000000000")
        check("stale --base (another agent synced meanwhile) -> ARCHITECTURE_SYNC_FAILED", rc == 2 and "another agent" in buf.getvalue())
        lock = os.path.join(work, ".arch.lock")
        os.mkdir(lock)
        with open(os.path.join(lock, "owner"), "w") as f:
            f.write("%d now\n" % os.getpid())
        os.environ["ARCH_LOCK_WAIT"] = "1"
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = CLI.cmd_sync(work)
        del os.environ["ARCH_LOCK_WAIT"]
        shutil.rmtree(lock, ignore_errors=True)
        check("lock held by a live agent -> sync refuses (no overwrite)", rc == 2 and "lock" in buf.getvalue())
        m_a = CLI.build(work, quiet=True)
        m_b = CLI.build(work, quiet=True)
        check("generation is deterministic (same input, same bytes)", m_a == m_b)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    check("real tree untouched by self-test", _hash_tree(root) == before_real)
    return _report(results, None)


def _report(results, tmp):
    width = max(len(r[0]) for r in results)
    bad = 0
    for name, ok, detail in results:
        print("%s  %s%s" % ("PASS" if ok else "FAIL", name, ("   [" + detail + "]") if (detail and not ok) else ""))
        bad += 0 if ok else 1
    print("selftest: %d/%d passed" % (len(results) - bad, len(results)))
    if tmp:
        shutil.rmtree(tmp, ignore_errors=True)
    return 1 if bad else 0
