"""Write path and publication guard for the architecture model (stdlib only).

- resolve_root: one fail-closed rule for which architecture root a command acts on (D2).
- apply: the whole read-modify-write under one lock, compare-and-swap on the current content hash,
  staged validate/release/render, atomic swap; failures leave the real tree untouched (D1, D3).
- publish_check: what may leave the machine when a commit is pushed (allowlist + leak scan + model/view digest).
"""
import copy
import datetime
import fnmatch
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile

MARKER = ".arch-home"
TXN = ".arch-txn"
PATCH_LOG = os.path.join("history", "patches.jsonl")
COLLECTIONS = ("components", "dependencies", "evidence", "gaps", "trust_boundaries")
PATCH_ID = re.compile(r"^[A-Za-z0-9._:-]{2,80}$")
STAGE_ITEMS = ("architecture.json", "views.json", "decisions", "history", "schemas", "output")


class RootError(Exception):
    pass


class PatchError(Exception):
    pass


def is_root(path):
    return os.path.isfile(os.path.join(path, "architecture.json")) and os.path.isfile(os.path.join(path, "views.json"))


def find_marker(start):
    d = os.path.realpath(start)
    while True:
        p = os.path.join(d, MARKER)
        if os.path.isfile(p):
            return p
        up = os.path.dirname(d)
        if up == d:
            return None
        d = up


def resolve_root(default_root, cli_root=None, cwd=None, env=None):
    """--root, a .arch-home marker (found from cwd upward) and ARCH_HOME must agree when more than one is given.
    Any of them present but invalid -> RootError. Never falls back to the default when one is given."""
    env = os.environ if env is None else env
    chosen = []
    if cli_root:
        r = os.path.realpath(os.path.expanduser(cli_root))
        if not is_root(r):
            raise RootError("--root %s is not an architecture root" % cli_root)
        chosen.append(("--root", r))
    m = find_marker(cwd or os.getcwd())
    if m:
        with open(m, "r", encoding="utf-8") as f:
            txt = f.read().strip()
        if not txt:
            raise RootError("%s is empty" % m)
        r = os.path.realpath(os.path.join(os.path.dirname(m), os.path.expanduser(txt)))
        if not is_root(r):
            raise RootError("%s points to %s, which is not an architecture root" % (m, txt))
        chosen.append((m, r))
    if "ARCH_HOME" in env:
        v = env["ARCH_HOME"].strip()
        if not v:
            raise RootError("ARCH_HOME is set but empty")
        r = os.path.realpath(os.path.expanduser(v))
        if not is_root(r):
            raise RootError("ARCH_HOME=%s is not an architecture root" % v)
        chosen.append(("ARCH_HOME", r))
    if len({r for _, r in chosen}) > 1:
        raise RootError("conflicting architecture roots: " + "; ".join("%s -> %s" % c for c in chosen))
    return chosen[0][1] if chosen else os.path.realpath(default_root)


def canonical(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def load_patch(path):
    with open(path, "r", encoding="utf-8") as f:
        p = json.load(f)
    if not isinstance(p, dict) or set(p) - {"patch_id", "note", "ops"}:
        raise PatchError("patch must be an object with patch_id, note, ops")
    if not isinstance(p.get("patch_id"), str) or not PATCH_ID.match(p["patch_id"]):
        raise PatchError("patch_id must match %s" % PATCH_ID.pattern)
    ops = p.get("ops")
    if not isinstance(ops, list) or not ops:
        raise PatchError("ops must be a non-empty list")
    for i, op in enumerate(ops):
        kind = op.get("op") if isinstance(op, dict) else None
        if kind == "set" and op.get("collection") in COLLECTIONS + ("views",) and isinstance(op.get("id"), str) \
                and isinstance(op.get("fields"), dict) and op["fields"] and "id" not in op["fields"] and set(op) == {"op", "collection", "id", "fields"}:
            continue
        if kind == "add" and op.get("collection") in COLLECTIONS + ("views",) and isinstance(op.get("value"), dict) \
                and isinstance(op["value"].get("id"), str) and set(op) == {"op", "collection", "value"}:
            continue
        if kind == "add_decision" and isinstance(op.get("file"), str) and re.match(r"^ADR-\d{4}-[a-z0-9-]+\.md$", op["file"]) \
                and isinstance(op.get("text"), str) and set(op) == {"op", "file", "text"}:
            continue
        if kind == "set_meta" and isinstance(op.get("fields"), dict) and set(op["fields"]) == {"evidence_cutoff"} \
                and set(op) == {"op", "fields"}:
            continue
        raise PatchError("op %d is not a valid set/add/add_decision/set_meta operation (removal is not allowed: use lifecycle_status; "
                         "set_meta may only set evidence_cutoff)" % i)
    return p


def apply_ops(arch, views, ops, decisions_dir, today=None):
    """Mutates copies; returns list of (file, text) decisions to add."""
    new_decisions = []
    for i, op in enumerate(ops):
        if op["op"] == "set_meta":  # only evidence_cutoff (load_patch); monotonic and never in the future
            v, cur = op["fields"]["evidence_cutoff"], arch["meta"]["evidence_cutoff"]
            try:
                ok = isinstance(v, str) and datetime.date.fromisoformat(v).isoformat() == v
            except ValueError:
                ok = False
            if not ok:
                raise PatchError("op %d: evidence_cutoff must be an ISO date YYYY-MM-DD, got %r" % (i, v))
            if v < cur:
                raise PatchError("op %d: evidence_cutoff may not move backwards (%s -> %s)" % (i, cur, v))
            if v > (today or datetime.date.today().isoformat()):
                raise PatchError("op %d: evidence_cutoff %s is after today" % (i, v))
            arch["meta"]["evidence_cutoff"] = v
            continue
        if op["op"] == "add_decision":
            if os.path.exists(os.path.join(decisions_dir, op["file"])):
                raise PatchError("op %d: decision %s already exists" % (i, op["file"]))
            new_decisions.append((op["file"], op["text"]))
            continue
        coll = views["views"] if op["collection"] == "views" else arch[op["collection"]]
        idx = {e.get("id"): e for e in coll}
        if op["op"] == "set":
            if op["id"] not in idx:
                raise PatchError("op %d: %s has no id %s" % (i, op["collection"], op["id"]))
            idx[op["id"]].update(copy.deepcopy(op["fields"]))
        else:
            if op["value"]["id"] in idx:
                raise PatchError("op %d: %s already has id %s" % (i, op["collection"], op["value"]["id"]))
            coll.append(copy.deepcopy(op["value"]))
    return new_decisions


def read_patch_log(root):
    p = os.path.join(root, PATCH_LOG)
    out = {}
    if os.path.isfile(p):
        with open(p, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    e = json.loads(line)
                    out[e["patch_id"]] = e
    return out


def _atomic_copy(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    tmp = "%s.tmp-%d" % (dst, os.getpid())
    shutil.copy2(src, tmp)
    os.replace(tmp, dst)


def _files(base, sub):
    out = set()
    top = os.path.join(base, sub)
    if os.path.isfile(top):
        return {sub}
    for dp, _, fns in os.walk(top):
        for fn in fns:
            out.add(os.path.relpath(os.path.join(dp, fn), base))
    return out


def _same(a, b):
    if not (os.path.isfile(a) and os.path.isfile(b)):
        return False
    with open(a, "rb") as fa, open(b, "rb") as fb:
        return fa.read() == fb.read()


def swap_in(stage, root):
    """Data first, then history and decisions, then rendered output: an interruption leaves either the old state,
    or new data whose missing release/views `arch.py sync` completes. Every file is replaced atomically."""
    with open(os.path.join(root, TXN), "w") as f:
        f.write("apply in progress; if this file remains, run: arch.py sync\n")
    for group in (("architecture.json", "views.json"), ("decisions", "history"), ("output",)):
        for sub in group:
            new = _files(stage, sub)
            for rel in sorted(new):
                if not _same(os.path.join(stage, rel), os.path.join(root, rel)):
                    _atomic_copy(os.path.join(stage, rel), os.path.join(root, rel))
            if sub == "output":  # views that no longer exist
                for rel in sorted(_files(root, sub) - new):
                    os.remove(os.path.join(root, rel))
    os.remove(os.path.join(root, TXN))


def stage_copy(root):
    tmp = tempfile.mkdtemp(prefix="arch-apply-")
    stage = os.path.join(tmp, "arch")
    os.makedirs(stage)
    for item in STAGE_ITEMS:
        src = os.path.join(root, item)
        if os.path.isdir(src):
            shutil.copytree(src, os.path.join(stage, item))
        elif os.path.isfile(src):
            shutil.copy2(src, os.path.join(stage, item))
    return tmp, stage


# ---------------------------------------------------------------- publication guard

def allowlist(text):
    return [x.strip() for x in text.splitlines() if x.strip() and not x.startswith("#")]


def git(root, *a, binary=False):
    r = subprocess.run(["git", "-C", root] + list(a), capture_output=True, check=True)
    return r.stdout if binary else r.stdout.decode("utf-8")
