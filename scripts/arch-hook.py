#!/usr/bin/env python3
"""Completion-checkpoint hook (Claude Code `Stop`). Stdlib only. Never breaks a session.

If architecture data was edited but not synced (hash != .sync-stamp), ask the agent once to run
`arch.py sync` (or to report ARCHITECTURE_SYNC_FAILED). It cannot know whether a task *should*
have touched the architecture - that judgement is the global instruction's job (ARCHITECTURE.md 5.1).
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))


def out(obj):
    sys.stdout.write(json.dumps(obj, ensure_ascii=False) + "\n")
    sys.exit(0)


try:
    try:
        data = json.load(sys.stdin)
    except ValueError:
        data = {}
    if data.get("stop_hook_active"):
        out({})
    sys.path.insert(0, HERE)
    import arch as A  # noqa: E402
    try:  # same fail-closed rule as arch.py: a misconfigured test root never falls back to the real tree
        root = A.T.resolve_root(A.ROOT, cwd=data.get("cwd") or os.getcwd())
    except A.T.RootError:
        out({})
    lock = os.path.join(root, ".arch.lock")
    if os.path.isdir(lock) and time.time() - os.path.getmtime(lock) < 900:
        out({})  # another agent is syncing right now
    if not os.path.isfile(os.path.join(root, "architecture.json")) or A.synced(root):
        out({})
    cmd = "python3 %s/scripts/arch.py sync --base <hash> --note \"<work package>\"" % root
    out({"decision": "block", "reason":
         "Architecture data in %s was edited directly and not synced. Direct edits are not the protocol: architecture changes go "
         "through a patch and `arch.py apply` (rules: %s/ARCHITECTURE.md section 5.2). If the edit is yours and you are the only writer, "
         "finish it with `%s`; put the output (Delta / ARCHITECTURE_UNCHANGED / ARCHITECTURE_SYNC_FAILED) "
         "in your final report. If the change is not yours (another agent is mid-edit), say ARCHITECTURE_SYNC_PENDING (not mine) "
         "in your report and do not touch it." % (root, root, cmd)})
except SystemExit:
    raise
except Exception:  # a broken checkpoint must never break the session
    out({})
