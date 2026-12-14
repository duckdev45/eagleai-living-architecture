# Architecture changelog

每個版本只在有結構性變更時產生（見 ARCHITECTURE.md §更新規則）。最新在最上面。

## v0.3.0 — 2026-12-14

FR Phase 0 handoff-ready d445c1c import

```
ARCHITECTURE DELTA  v0.2.0 -> v0.3.0
Added components (4):
  - fr.lab-export-plan
  - fr.lab-renderer-adapter
  - fr.lab-revision-mock
  - fr.lab-working-copy
Changed components (5):
  - fr.lab-core: repository n/a (not versioned) -> fr-phase0-lab (local git, no remote)
  - fr.lab-fake-target: repository n/a (not versioned) -> fr-phase0-lab (local git, no remote)
  - fr.lab-pdf-verify: repository n/a (not versioned) -> fr-phase0-lab (local git, no remote)
  - fr.portable-assets: repository n/a (not versioned) -> fr-phase0-lab (local git, no remote)
  - sys.fr-phase0: status/responsibility only
Status transitions (8):
  - fr.lab-core  implementation: PARTIAL -> IMPLEMENTED
  - fr.lab-core  lifecycle: EXPERIMENTAL -> FROZEN
  - fr.lab-fake-target  verification: UNKNOWN -> PARTIAL
  - fr.lab-fake-target  lifecycle: EXPERIMENTAL -> FROZEN
  - fr.lab-pdf-verify  lifecycle: EXPERIMENTAL -> FROZEN
  - fr.portable-assets  verification: UNVERIFIED -> PARTIAL
  - fr.portable-assets  lifecycle: EXPERIMENTAL -> FROZEN
  - sys.fr-phase0  lifecycle: EXPERIMENTAL -> FROZEN
Added dependencies (6):
  - D.FR-40
  - D.FR-41
  - D.FR-42
  - D.FR-43
  - D.FR-44
  - D.FR-45
Unresolved blockers (3):
  - GAP-003
  - GAP-004
  - GAP-014
Affected views (7):
  - L0.current
  - L0.target
  - L1.field-report
  - L1.mini
  - L1.qa-mr
  - L2.fr-edit-journey
  - L2.fr-push-procore
```

## v0.2.0 — 2026-12-14

Integrate Living Architecture into global engineering workflow (ADR-0005)

```
ARCHITECTURE DELTA  v0.1.0 -> v0.2.0
Added dependencies (3):
  - D.ARCH-01
  - D.ARCH-02
  - D.ARCH-03
New architecture decisions (1):
  - ADR-0005
Unresolved blockers (3):
  - GAP-003
  - GAP-004
  - GAP-014
Affected views (6):
  - L0.current
  - L0.target
  - L1.agent-runtime
  - L1.mini
  - L1.qa-mr
  - L2.contract-review
```

## v0.1.0 — 2026-12-14 — BASELINE

Architecture Baseline v0.1：Mac mini／EagleAI 現況與目標的第一版；證據截止 2026-12-14。

- 元件 94、依賴 106、證據 49、ADR 4。

