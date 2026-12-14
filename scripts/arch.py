#!/usr/bin/env python3
"""Living architecture CLI (stdlib only, Python >= 3.9, no Hermes dependency).

  arch.py validate            schema + cross-reference + status consistency + leak scan
  arch.py build               regenerate output/ (index.html, svg/*.svg, manifest.json)
  arch.py delta               structural delta vs latest released snapshot, or ARCHITECTURE_UNCHANGED
  arch.py release [--baseline] [--bump minor|patch|major] [--note TEXT]
  arch.py sync [--base HASH] [--dry]   the completion checkpoint agents run (locks, validates, releases, builds)
  arch.py status              exit 0 only if data is validated, released and outputs are up to date
  arch.py hash                hash of the last synced state (record it before you edit; pass it as --base)
  arch.py selftest            synthetic status change on a temp copy; proves views regenerate correctly
  arch.py check               validate + build + reproducibility + selftest
  arch.py bundle              allowlisted share package in dist/
"""
import argparse
import datetime
import hashlib
import json
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from archlib import delta as D  # noqa: E402
from archlib import report as R  # noqa: E402
from archlib import validate as V  # noqa: E402
from archlib.model import Arch, ROOT, parse_adrs  # noqa: E402


def content_hash(root):
    h = hashlib.sha256()
    for rel in ("architecture.json", "views.json"):
        with open(os.path.join(root, rel), "rb") as f:
            h.update(f.read())
    for a in parse_adrs(root):
        with open(os.path.join(root, a["file"]), "rb") as f:
            h.update(f.read())
    return h.hexdigest()[:16]


STAMP = ".sync-stamp"


def write_stamp(root):
    with open(os.path.join(root, STAMP), "w") as f:
        f.write(content_hash(root) + "\n")


def baseline_hash(root):
    """The hash of the last SYNCED state (what an agent read before it started editing).
    Comparing --base with this detects 'someone else synced since I read' without tripping on my own edits."""
    try:
        with open(os.path.join(root, STAMP)) as f:
            v = f.read().strip()
            if v:
                return v
    except OSError:
        pass
    return content_hash(root)


def stamp_matches(root):
    try:
        with open(os.path.join(root, STAMP)) as f:
            return f.read().strip() == content_hash(root)
    except OSError:
        return False


def build(root, quiet=False):
    """Regenerate output/. Returns manifest."""
    A = Arch.load(root)
    snaps = D.list_snapshots(root)
    old, d = None, None
    if snaps:
        cur = D.current_state(root)
        latest = D.load_snapshot(root, snaps[-1])
        d_unreleased = D.diff(latest, cur)
        if d_unreleased["structural"] or len(snaps) < 2:
            old, d = latest, d_unreleased  # unreleased edits vs the last release
            if len(snaps) < 2 and not d_unreleased["structural"]:
                old, d = None, None  # baseline only: nothing to compare yet
        else:
            old = D.load_snapshot(root, snaps[-2])  # last release vs the one before it
            d = D.diff(old, latest)
    change_res = D.change_view_res(A, old, d)
    pages, svgs, manifest = R.build_report(A, d, change_res, parse_adrs(root), root)
    out = os.path.join(root, "output")
    os.makedirs(os.path.join(out, "svg"), exist_ok=True)
    for fn in os.listdir(os.path.join(out, "svg")):
        if fn.endswith(".svg") and fn[:-4] not in svgs:
            os.remove(os.path.join(out, "svg", fn))
    for vid, s in svgs.items():
        with open(os.path.join(out, "svg", vid + ".svg"), "w", encoding="utf-8") as f:
            f.write(s + "\n")
    for fn in os.listdir(out):
        if fn.endswith(".html") and fn not in pages:
            os.remove(os.path.join(out, fn))
    for fn, html_text in pages.items():
        with open(os.path.join(out, fn), "w", encoding="utf-8") as f:
            f.write(html_text)
    with open(os.path.join(out, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2, sort_keys=True)
        f.write("\n")
    if not quiet:
        print("built %d view(s), %d page(s) -> %s" % (len(manifest["views"]), len(pages), os.path.join(out, "index.html")))
    return manifest


def cmd_validate(root):
    errs, warns = V.validate_all(root)
    for w in warns:
        print("WARN  " + w)
    for e in errs:
        print("ERROR " + e)
    print("validate: %d error(s), %d warning(s)" % (len(errs), len(warns)))
    return 1 if errs else 0


def outputs_current(root):
    """True if regenerating would not change output/ (compares manifest hashes in a temp build)."""
    tmp = os.path.join(root, ".build-check")
    try:
        shutil.rmtree(tmp, ignore_errors=True)
        os.makedirs(tmp)
        for item in ("architecture.json", "views.json", "decisions", "history", "schemas"):
            src = os.path.join(root, item)
            if os.path.isdir(src):
                shutil.copytree(src, os.path.join(tmp, item))
            else:
                shutil.copy2(src, os.path.join(tmp, item))
        m_new = build(tmp, quiet=True)
        p = os.path.join(root, "output", "manifest.json")
        if not os.path.isfile(p):
            return False
        with open(p, "r", encoding="utf-8") as f:
            m_old = json.load(f)
        return m_old == json.loads(json.dumps(m_new, sort_keys=True))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


class Lock(object):
    """Cross-agent mutual exclusion: atomic mkdir; stale after 15 min or dead pid."""

    def __init__(self, root, wait=None):
        self.path = os.path.join(root, ".arch.lock")
        self.wait = int(os.environ.get("ARCH_LOCK_WAIT", "60")) if wait is None else wait

    def __enter__(self):
        end = time.time() + self.wait
        while True:
            try:
                os.mkdir(self.path)
                with open(os.path.join(self.path, "owner"), "w") as f:
                    f.write("%d %s\n" % (os.getpid(), datetime.datetime.now().isoformat()))
                return self
            except OSError:
                if self._stale():
                    shutil.rmtree(self.path, ignore_errors=True)
                    continue
                if time.time() > end:
                    raise RuntimeError("architecture lock held by another agent (%s)" % self.path)
                time.sleep(1)

    def _stale(self):
        try:
            age = time.time() - os.path.getmtime(self.path)
            with open(os.path.join(self.path, "owner")) as f:
                pid = int(f.read().split()[0])
            try:
                os.kill(pid, 0)
                alive = True
            except OSError:
                alive = False
            return age > 900 or not alive
        except (OSError, ValueError, IndexError):
            return True

    def __exit__(self, *a):
        shutil.rmtree(self.path, ignore_errors=True)


def cmd_sync(root, base=None, dry=False, bump="minor", note=""):
    try:
        with Lock(root):
            if base and base != baseline_hash(root):
                print("ARCHITECTURE_SYNC_FAILED\n  another agent synced the architecture since you recorded --base %s (last synced state is now %s). "
                      "Re-read architecture.json, re-apply your change on top of it, get a fresh hash, then sync again." % (base, baseline_hash(root)))
                return 2
            errs, warns = V.validate_all(root)
            if errs:
                print("ARCHITECTURE_SYNC_FAILED\n  " + "\n  ".join(errs[:25]))
                return 2
            snaps = D.list_snapshots(root)
            if not snaps:
                print("ARCHITECTURE_SYNC_FAILED\n  no baseline snapshot; run: arch.py release --baseline")
                return 2
            old = D.load_snapshot(root, snaps[-1])
            d = D.diff(old, D.current_state(root))
            if d["structural"] and not dry:
                code, text = D.release(root, bump=bump, note=note)
                if code:
                    print("ARCHITECTURE_SYNC_FAILED\n  " + text)
                    return 2
            was_current = outputs_current(root) if not d["structural"] else False
            build(root, quiet=True)
            if d["structural"]:
                print(D.format_delta(D.diff(old, D.current_state(root))) if not dry else D.format_delta(d) + "\n(dry run: not released)")
                print("generated: %s" % os.path.join(root, "output", "index.html"))
            else:
                print(D.format_delta(d) + ("" if was_current else "  [outputs refreshed]"))
            if not (d["structural"] and dry):
                write_stamp(root)
            return 0
    except Exception as e:  # never pretend a sync happened
        print("ARCHITECTURE_SYNC_FAILED\n  %s: %s" % (type(e).__name__, e))
        return 2


def cmd_status(root, fast=False):
    if fast:  # cheap drift check for completion hooks: was the data synced after its last edit?
        if stamp_matches(root):
            print("ARCHITECTURE_UNCHANGED")
            return 0
        print("ARCHITECTURE_SYNC_PENDING: architecture data changed since the last sync")
        return 1
    errs, _ = V.validate_all(root)
    if errs:
        print("ARCHITECTURE_SYNC_FAILED (validation: %d error)" % len(errs))
        return 2
    snaps = D.list_snapshots(root)
    if not snaps:
        print("ARCHITECTURE_SYNC_FAILED (no baseline)")
        return 2
    d = D.diff(D.load_snapshot(root, snaps[-1]), D.current_state(root))
    if d["structural"]:
        print("ARCHITECTURE_SYNC_PENDING: structural change not released — run: python3 %s sync" % os.path.join(root, "scripts", "arch.py"))
        return 1
    if not outputs_current(root):
        print("ARCHITECTURE_SYNC_PENDING: output/ is stale — run: python3 %s sync" % os.path.join(root, "scripts", "arch.py"))
        return 1
    write_stamp(root)
    print("ARCHITECTURE_UNCHANGED")
    return 0


def cmd_bundle(root):
    al = os.path.join(root, "bundle-allowlist.txt")
    with open(al, "r", encoding="utf-8") as f:
        pats = [x.strip() for x in f if x.strip() and not x.startswith("#")]
    import fnmatch
    files = []
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in (".git", "__pycache__", "dist", ".build-check", ".arch.lock")]
        for fn in fns:
            rel = os.path.relpath(os.path.join(dp, fn), root)
            if any(fnmatch.fnmatch(rel, p) for p in pats):
                files.append(rel)
    abs_files = [os.path.join(root, r) for r in files]
    bad = V.leak_scan(root, abs_files)
    if bad:
        print("bundle blocked:\n  " + "\n  ".join(bad))
        return 1
    dist = os.path.join(root, "dist")
    shutil.rmtree(dist, ignore_errors=True)
    for r in files:
        os.makedirs(os.path.dirname(os.path.join(dist, r)), exist_ok=True)
        shutil.copy2(os.path.join(root, r), os.path.join(dist, r))
    print("bundle: %d file(s) -> %s (allowlist: %s)" % (len(files), dist, os.path.basename(al)))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["validate", "build", "delta", "release", "sync", "status", "hash", "selftest", "check", "bundle"])
    ap.add_argument("--root", default=ROOT)
    ap.add_argument("--baseline", action="store_true")
    ap.add_argument("--bump", default="minor", choices=["minor", "patch", "major"])
    ap.add_argument("--note", default="")
    ap.add_argument("--base", default=None)
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--fast", action="store_true", help="status: only compare the data hash with the last sync stamp")
    ap.add_argument("--date", default=None)
    a = ap.parse_args(argv)
    root = os.path.abspath(a.root)
    if a.cmd == "validate":
        return cmd_validate(root)
    if a.cmd == "build":
        errs, _ = V.validate_all(root)
        if errs:
            print("build blocked by validation errors:\n  " + "\n  ".join(errs[:25]))
            return 1
        build(root)
        return 0
    if a.cmd == "delta":
        snaps = D.list_snapshots(root)
        if not snaps:
            print("no baseline snapshot")
            return 1
        print(D.format_delta(D.diff(D.load_snapshot(root, snaps[-1]), D.current_state(root))))
        return 0
    if a.cmd == "release":
        code, text = D.release(root, bump=a.bump, note=a.note, baseline=a.baseline, today=a.date)
        print(text)
        if code == 0 and "ARCHITECTURE_UNCHANGED" not in text:
            build(root)
            write_stamp(root)
        return code
    if a.cmd == "sync":
        return cmd_sync(root, a.base, a.dry, a.bump, a.note)
    if a.cmd == "status":
        return cmd_status(root, a.fast)
    if a.cmd == "hash":
        print(baseline_hash(root))
        return 0
    if a.cmd == "bundle":
        return cmd_bundle(root)
    if a.cmd == "selftest":
        from archlib import selftest
        return selftest.run(root)
    if a.cmd == "check":
        rc = cmd_validate(root)
        if rc:
            return rc
        build(root)
        m1 = json.load(open(os.path.join(root, "output", "manifest.json")))
        build(root, quiet=True)
        m2 = json.load(open(os.path.join(root, "output", "manifest.json")))
        if m1 != m2:
            print("FAIL: build is not reproducible")
            return 1
        print("build reproducible: ok")
        from archlib import selftest
        return selftest.run(root)
    return 0


if __name__ == "__main__":
    sys.exit(main())
