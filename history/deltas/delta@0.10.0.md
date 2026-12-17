# Delta v0.9.0 → v0.10.0

```
ARCHITECTURE DELTA  v0.9.0 -> v0.10.0
Evidence cutoff: 2026-12-16 -> 2026-12-17
Changed components (2):
  - qa.judge: repository qa-tickets -> eagle-qa; source_path ~/qa/qa-tickets (judge／blind_replay) -> eagle-qa：QA/系統/工具（qa.py 判官與盲判、cand.py、journey_gate.py、blind_replay.py）
  - qa.pipeline-filter: status/responsibility only
Status transitions (1):
  - qa.pipeline-filter  verification: PARTIAL -> VERIFIED
Unresolved blockers (4):
  - GAP-003
  - GAP-004
  - GAP-014
  - GAP-023
Affected views (7):
  - L0.current
  - L0.target
  - L1.agent-runtime
  - L1.mini
  - L1.qa-mr
  - L2.qa-ticket-lifecycle
  - L3.reqa-decision
```
