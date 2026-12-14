# Delta v0.2.0 → v0.3.0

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
