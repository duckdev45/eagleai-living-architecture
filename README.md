# EagleAI / Mac mini Living Architecture

Architecture as code for the EagleAI Mac mini lab and the systems around it.
The architecture is kept as structured data (JSON). Diagrams, the HTML report and the change history are generated from that data, so they cannot drift from it by hand-editing.

- Python 3.9+ standard library only. No database, no service, no scheduler, no agent framework.
- Does not depend on Hermes, Claude Code or Codex. Any person or agent uses the same commands.
- Output is static HTML + SVG. Open it locally; no web server is needed.

> Most prose in this repo (`ARCHITECTURE.md`, `AGENTS.md`, component text, diagram labels) is Traditional Chinese. Identifiers, schemas, scripts and this README are English.

## Quick start

```sh
python3 scripts/arch.py check      # validate + build + reproducibility check + self-test (about 5 s)
open output/index.html             # the full report (all views, legend, gaps, ADRs, register)
```

GitHub shows `output/index.html` as source, not as a page. Clone the repo or download the file and open it in a browser. Single diagrams are in `output/svg/` (GitHub renders those).

## What is modelled

| Concept | Where | Notes |
|---|---|---|
| Components | `architecture.json` | stable ID, layer, repository, source path, commit, environment, owner, evidence, known limitations |
| Four separate statuses | per component | **implementation**, **verification**, **deployment**, **lifecycle**; colour in diagrams is derived from them, never stored |
| Dependencies | `architecture.json` | source, target, type, flow kind, direction, read/write, trust boundary, evidence, `CURRENT` / `APPROVED` / `PROPOSED` |
| Evidence | `architecture.json` | repo commit, file, test result, deployment, ADR, discovery report, human decision; source references only, never content |
| Gaps | `architecture.json` | prioritised known gaps; `UNKNOWN` is used instead of guessing |
| Views | `views.json` | layout only (which components on which row); no status |
| Decisions | `decisions/ADR-*.md` | `APPROVED`, `RECORDED`, `PROPOSED`, `SUPERSEDED` |
| History | `history/` | per-version snapshots, deltas, `CHANGELOG.md` |
| R&D catalog | `catalog` on `rnd.*` components | English name, abbreviation, Chinese name, scope, **maturity** (PLANNED / IN_PROGRESS / PROTOTYPE / DEPLOYED) and **verification level** (NOT_VERIFIED / SYNTHETIC_VERIFIED / HUMAN_VERIFIED / PRODUCTION_VERIFIED), kept as two separate ladders |
| Glossary | `glossary[]` in `architecture.json` | capabilities, methods, statuses, metrics, contracts; capability levels may not exceed the components that implement them |

Hard rules enforced by `arch.py validate`:

- Code existing is not verification: `VERIFIED` / `PARTIAL` needs test-result evidence.
- A passing POC is not a deployment: `DEPLOYED` needs deployment evidence.
- Proposals stay `PROPOSED`; `APPROVED` needs an ADR that a human approved.
- Current views and current dependencies cannot contain unimplemented items. Unimplemented dependencies are drawn dashed.
- Anything `UNKNOWN` must say what is unknown.
- A frozen research prototype cannot be catalogued as DEPLOYED or PRODUCTION_VERIFIED; proposals can only be PLANNED or IN_PROGRESS.
- No local filesystem paths in the published model, ADRs, history or pages: write `LOCAL_ONLY` and keep the location in the git-ignored `.local-refs.json` (`arch.py localref`).
- A leak scan blocks secret-shaped strings, e-mail addresses, private IPs and locally configured restricted terms.

## Views

| Level | Content |
|---|---|
| L0 | Overall system: products, agent runtime, domain intelligence, Mac mini R&D, infrastructure (current and target) |
| L1 | Mac mini, agent harness / runtime, QA / MR pipeline, RAG assistant, domain core, Field Report, products and infrastructure |
| L2 | Feature flows: Field Report edit journey, push to Procore (target), QA ticket lifecycle, RAG retrieval, contract review, runtime-input integration |
| L3 | Detailed execution: decision flow, run lifecycle, failure handling (with human-approval and failure paths) |
| CT / CHANGE | Current vs Target; the change between the last two released versions |
| R&D | `rnd.html` (R&D Architecture with the module relationship view), `maturity.html` (Capability Maturity), `glossary.html` (Technology Glossary) |

Every diagram shows the architecture version, last-updated date, evidence cutoff, the CURRENT / TARGET / CHANGE marker, the repo commits of the components it shows, and a legend.

## Commands

```sh
python3 scripts/arch.py validate     # schema + cross references + status consistency + leak scan
python3 scripts/arch.py build        # regenerate output/
python3 scripts/arch.py sync         # completion checkpoint: lock, validate, release if needed, build, print delta
python3 scripts/arch.py status       # read-only; exit 0 means validated, released and up to date
python3 scripts/arch.py hash         # hash of the last synced state (record it before editing, pass as --base)
python3 scripts/arch.py delta        # structural delta since the last release, or ARCHITECTURE_UNCHANGED
python3 scripts/arch.py release [--baseline] [--bump minor|patch|major] [--note TEXT]
python3 scripts/arch.py selftest     # synthetic status change on a temp copy
python3 scripts/arch.py check        # validate + build + reproducible + selftest
python3 scripts/arch.py bundle       # allowlisted package in dist/ (bundle-allowlist.txt)
```

A new version is produced only when something structural changed. Otherwise the result is `ARCHITECTURE_UNCHANGED` and nothing is rewritten. Failures print `ARCHITECTURE_SYNC_FAILED` with a reason; a sync is never faked. When a validated patch is intentionally held for approval, the report is `ARCHITECTURE_SYNC_PENDING_APPROVAL`; it is neither a failure nor a completed sync.

## Updating the architecture

1. Before the work: read the affected components and dependencies; run `arch.py hash` and keep the value.
2. After the work: edit `architecture.json` from real code, test and deployment evidence (keep component IDs stable); add an ADR if a decision was made.
3. Run `python3 scripts/arch.py sync --base <hash> --note "<work package>"` and attach the printed delta to the report.

The full protocol (triggers, concurrency rules, report strings) is section 5 of `ARCHITECTURE.md`. It is the single source; agent instructions only point to it. Rules for anyone editing this repo are in `AGENTS.md` (`CLAUDE.md` imports it).

Concurrent updates are serialised by an atomic lock (`.arch.lock`). A `--base` that no longer matches means someone else synced after you read; re-read, redo your change on top, sync again.

## Layout

```
architecture.json     components, dependencies, evidence, gaps, trust boundaries (source of truth)
views.json            view layouts
schemas/              JSON Schemas for both files
decisions/            ADRs
history/              snapshots/, deltas/, CHANGELOG.md
scripts/              arch.py (CLI), archlib/ (validate, render, delta, report, selftest), hooks, publish helpers
output/               generated index.html, svg/*.svg, manifest.json (do not edit by hand)
ARCHITECTURE.md       data model, update protocol (source of truth for the protocol), governance
AGENTS.md             rules for agents editing this repo
```

## Governance

- No secrets, tokens, customer or resident data, amounts, vendor prices or private contract content. Evidence entries record where something is (commit, date, `LOCAL_ONLY`), not what it says. Colleagues are named by role; unremediated weaknesses are named by item and status only.
- Anything shared outside the machine goes through an explicit allowlist (`arch.py bundle`).
- Raw evidence marked `LOCAL_ONLY` stays on the Mac mini.
- This repo only describes other systems. It does not modify products, QA, the RAG assistant, the agent runner or the domain core.

## Status

Baseline v0.1.0 was released on 2026-12-14 and v0.2.0 followed the same day (Architecture Sync integrated into the global engineering workflow, ADR-0005). Most component statuses cite reports from 2026-12-13/14 (`basis: REPORT`); only items marked `DIRECT` were re-checked on the machine that day. Known gaps are listed in the report and in `architecture.json`.
