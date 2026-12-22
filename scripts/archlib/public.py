"""Public-content rules: what may appear in files that leave this machine (GitHub / Vercel).

- Local filesystem locations (home-relative or absolute user paths) never go into the published model, ADRs, history or
  generated pages. The model writes LOCAL_ONLY instead; the real location is kept in `.local-refs.json` at the
  architecture root, which is git-ignored and not in the publish allowlist.
- Docs and scripts (README, ARCHITECTURE.md, AGENTS.md, scripts/) may name the tool's own install location; they are
  not scanned by this rule.
"""
import json
import os
import re

LOCAL_ONLY = "LOCAL_ONLY"
LOCAL_REFS = ".local-refs.json"
# user dirs are unambiguous anywhere (also inside file:// URLs); system dirs only count when they start a path (not inside a
# URL or a relative path such as docs/tmp/x)
LOCAL_PATH = re.compile(r"(?<![A-Za-z0-9_.])~/[^\s/]|/Users/[^\s/]+|/home/[^\s/]+/|/Volumes/[^\s/]|file://"
                        r"|(?<![A-Za-z0-9_./-])/(?:private|tmp|var|opt|etc|Library|System|Applications|usr|bin|sbin|mnt|srv|root|Network)/[^\s/]")
# published files that must carry no local path (relative to the root; fnmatch patterns)
PUBLIC_DATA = ("architecture.json", "views.json", "decisions/*.md", "history/CHANGELOG.md", "history/patches.jsonl",
               "history/snapshots/*.json", "history/deltas/*", "output/*.html", "output/manifest.json", "output/svg/*.svg")


def find_local_paths(text):
    return LOCAL_PATH.findall(text or "")


def is_public_data(rel):
    import fnmatch
    return any(fnmatch.fnmatch(rel, p) for p in PUBLIC_DATA)


def scan_public_text(rel, text):
    """Report file + count only (never the path itself: the message may be logged or pushed)."""
    n = len(find_local_paths(text))
    return ["%s: contains %d local filesystem path(s); write LOCAL_ONLY and keep the location in %s" % (rel, n, LOCAL_REFS)] if n else []


def model_paths(arch, views):
    """(where, count) for every string in the model that holds a local path; where = collection/id/field."""
    out = []

    def walk(o, where):
        if isinstance(o, dict):
            for k, v in o.items():
                walk(v, where + [str(k)])
        elif isinstance(o, list):
            for v in o:
                walk(v, where)
        elif isinstance(o, str):
            n = len(find_local_paths(o))
            if n:
                out.append(("/".join(where), n))
    for coll in ("meta", "layers", "trust_boundaries", "components", "dependencies", "evidence", "gaps", "glossary"):
        val = arch.get(coll)
        if isinstance(val, list):
            for item in val:
                walk(item, [coll, str(item.get("id", "?"))])
        elif val is not None:
            walk(val, [coll])
    for v in views.get("views", []):
        walk(v, ["views", v.get("id", "?")])
    if "home" in views:
        walk(views["home"], ["views", "home"])
    return out


def load_local_refs(root):
    """{"<ID>.<field>": "<local path>"} or None when the file does not exist (other machines, scratch copies)."""
    p = os.path.join(root, LOCAL_REFS)
    if not os.path.isfile(p):
        return None
    with open(p, "r", encoding="utf-8") as f:
        d = json.load(f)
    return d if isinstance(d, dict) else None


def save_local_refs(root, refs):
    p = os.path.join(root, LOCAL_REFS)
    tmp = p + ".tmp-%d" % os.getpid()
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)  # private from the first byte
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(refs, f, ensure_ascii=False, indent=2, sort_keys=True)
        f.write("\n")
    os.chmod(tmp, 0o600)
    os.replace(tmp, p)


def update_local_ref(root, key, value):
    """Read-modify-write under an exclusive lock, so two writers cannot drop each other's entries."""
    import fcntl
    lock = os.open(os.path.join(root, LOCAL_REFS + ".lock"), os.O_WRONLY | os.O_CREAT, 0o600)
    try:
        fcntl.flock(lock, fcntl.LOCK_EX)
        refs = load_local_refs(root) or {}
        refs[key] = value
        save_local_refs(root, refs)
    finally:
        fcntl.flock(lock, fcntl.LOCK_UN)
        os.close(lock)
