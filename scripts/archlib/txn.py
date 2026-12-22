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
COLLECTIONS = ("components", "dependencies", "evidence", "gaps", "trust_boundaries", "glossary")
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
        if kind == "set_decision":
            _check_set_decision(i, op)
            continue
        raise PatchError("op %d is not a valid set/add/add_decision/set_meta/set_decision operation (removal is not allowed: use "
                         "lifecycle_status; set_meta may only set evidence_cutoff)" % i)
    return p


DECISION_KEYS = ("Status", "Approver", "Approval-Source", "Scope", "Superseded-By")  # header lines set_decision may rewrite


def _check_set_decision(i, op):
    if set(op) != {"op", "id", "fields", "note"}:
        raise PatchError("op %d: set_decision needs exactly op, id, fields, note" % i)
    if not isinstance(op["id"], str) or not re.match(r"^ADR-\d{4}$", op["id"]):
        raise PatchError("op %d: set_decision id must look like ADR-NNNN" % i)
    if not isinstance(op["note"], str) or not op["note"].strip() or "\n" in op["note"]:
        raise PatchError("op %d: set_decision needs a non-empty one-line note (why the decision changed)" % i)
    f = op["fields"]
    if not isinstance(f, dict) or not f:
        raise PatchError("op %d: set_decision fields must be a non-empty object" % i)
    bad = sorted(set(f) - set(DECISION_KEYS))
    if bad:
        raise PatchError("op %d: set_decision header key(s) %s not allowed (allowed: %s)" % (i, ", ".join(bad), ", ".join(DECISION_KEYS)))
    for k, v in f.items():
        if not isinstance(v, str) or "\n" in v:
            raise PatchError("op %d: set_decision %s must be a one-line string" % (i, k))


def rewrite_decision(text, fields, note, today):
    """Rewrite only the given '- Key: value' header lines (missing ones are added after the last header line) and append
    '- today OLD → NEW：note' under '## Status history' (created once, at the end). Body text is never touched."""
    from .model import STATUS_HISTORY
    lines = text.split("\n")
    end = 1
    while end < len(lines) and re.match(r"^- [A-Za-z-]+:", lines[end]):
        end += 1
    old = None
    for ln in lines[1:end]:
        mm = re.match(r"^- Status:(?: (.*))?$", ln)
        if mm:
            old = (mm.group(1) or "").strip() or None
    for k in DECISION_KEYS:
        if k not in fields:
            continue
        new_line = ("- %s: %s" % (k, fields[k].strip())) if fields[k].strip() else "- %s:" % k
        for j in range(1, end):
            if re.match(r"^- %s:" % re.escape(k), lines[j]):
                lines[j] = new_line
                break
        else:
            lines.insert(end, new_line)
            end += 1
    new = fields["Status"].strip() if "Status" in fields else old
    entry = "- %s %s → %s：%s" % (today, old or "NONE", new or "NONE", note.strip())
    while lines and lines[-1] == "":
        lines.pop()
    if STATUS_HISTORY in lines:
        s = lines.index(STATUS_HISTORY)
        e = s + 1
        while e < len(lines) and not lines[e].startswith("## "):
            e += 1
        last = e
        while last > s + 1 and not lines[last - 1].strip():
            last -= 1
        lines.insert(last, entry)
    else:
        lines += ["", STATUS_HISTORY, entry]
    return "\n".join(lines) + "\n"


def apply_ops(arch, views, ops, decisions_dir, today=None):
    """Mutates copies; returns list of (file, text) decisions to write (new ones and rewritten ones)."""
    new_decisions = []
    for i, op in enumerate(ops):
        if op["op"] == "set_decision":
            pending = {fn: n for n, (fn, _) in enumerate(new_decisions)}
            names = [fn for fn in pending if fn.startswith(op["id"] + "-")]
            if os.path.isdir(decisions_dir):
                names += [fn for fn in sorted(os.listdir(decisions_dir))
                          if fn.startswith(op["id"] + "-") and fn.endswith(".md") and fn not in pending]
            if len(names) != 1:
                raise PatchError("op %d: decision %s %s" % (i, op["id"], "not found" if not names else "is ambiguous (%s)" % ", ".join(names)))
            fn = names[0]
            if fn in pending:
                text = new_decisions[pending[fn]][1]
            else:
                with open(os.path.join(decisions_dir, fn), "r", encoding="utf-8") as f:
                    text = f.read()
            out = (fn, rewrite_decision(text, op["fields"], op["note"], today or datetime.date.today().isoformat()))
            if fn in pending:
                new_decisions[pending[fn]] = out
            else:
                new_decisions.append(out)
            continue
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
        coll = views["views"] if op["collection"] == "views" else arch.setdefault(op["collection"], [])
        idx = {e.get("id"): e for e in coll}
        if op["op"] == "set":
            if op["id"] not in idx:
                raise PatchError("op %d: %s has no id %s" % (i, op["collection"], op["id"]))
            for k, v in op["fields"].items():  # null removes an optional field; schema validation still guards required ones
                if v is None:
                    idx[op["id"]].pop(k, None)
                else:
                    idx[op["id"]][k] = copy.deepcopy(v)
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
