# Architecture changelog

每個版本只在有結構性變更時產生（見 ARCHITECTURE.md §更新規則）。最新在最上面。

## v0.12.0 — 2026-12-22

R&D Architecture Catalog: 12 研發模組／共用能力、43 名詞、成熟度與驗證等級、公開內容去除本機路徑與敏感細節

```
ARCHITECTURE DELTA  v0.11.0 -> v0.12.0
Evidence cutoff: 2026-12-20 -> 2026-12-22
Added components (12):
  - rnd.cintel
  - rnd.edai
  - rnd.edi
  - rnd.eiil
  - rnd.ese
  - rnd.ev3d
  - rnd.evtl
  - rnd.fubot-quality
  - rnd.opsres
  - rnd.speech
  - rnd.tkg
  - rnd.vision
Added dependencies (19):
  - D.RND-01
  - D.RND-02
  - D.RND-03
  - D.RND-04
  - D.RND-05
  - D.RND-06
  - D.RND-07
  - D.RND-08
  - D.RND-09
  - D.RND-10
  - D.RND-11
  - D.RND-12
  - D.RND-13
  - D.RND-14
  - D.RND-15
  - D.RND-16
  - D.RND-17
  - D.RND-18
  - D.RND-19
Glossary terms added (43):
  - T.abstention
  - T.audit-chain
  - T.authorization-cache
  - T.bitemporal
  - T.capability-maturity
  - T.checkpoint-replay
  - T.cic
  - T.coverage
  - T.critical-info-gate
  - T.crosswalk
  - T.document-reconciliation
  - T.drawing-diff
  - T.entity-resolution
  - T.evidence-linking
  - T.execution-failure-rate
  - T.false-acceptance
  - T.fault-injection
  - T.frozen
  - T.frozen-challenge
  - T.health-identity
  - T.holdout
  - T.human-confirmed-simulated
  - T.human-verification
  - T.idempotency
  - T.integration-evidence-level
  - T.invalidation
  - T.label-separation
  - T.macro-average
  - T.matched-baseline
  - T.micro-average
  - T.multi-dim-state
  - T.mutation-testing
  - T.negative-control
  - T.partial-diff
  - T.post-blind
  - T.progress-candidate-state
  - T.provenance
  - T.reconstruction-gate
  - T.resource-gate
  - T.shared-regression
  - T.silent-failure
  - T.synthetic-world
  - T.verification-level
Glossary capability changes (15):
  - T.audit-chain added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.authorization-cache added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.bitemporal added: PLANNED / NOT_VERIFIED
  - T.critical-info-gate added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.document-reconciliation added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.drawing-diff added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.entity-resolution added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.evidence-linking added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.fault-injection added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.human-verification added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.invalidation added: PLANNED / NOT_VERIFIED
  - T.multi-dim-state added: PLANNED / NOT_VERIFIED
  - T.progress-candidate-state added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.provenance added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.reconstruction-gate added: PROTOTYPE / SYNTHETIC_VERIFIED
Unresolved blockers (4):
  - GAP-003
  - GAP-004
  - GAP-014
  - GAP-023
Affected views (6):
  - L0.current
  - L0.target
  - L1.field-report
  - L1.mini
  - L1.products-infra
  - L1.rnd-architecture
```

## v0.11.0 — 2026-12-20

Chandra OCR 首輪重掃完成＋驗算不過的列加註 ERP 合約明細

```
ARCHITECTURE DELTA  v0.10.0 -> v0.11.0
Evidence cutoff: 2026-12-17 -> 2026-12-20
Changed components (1):
  - mini.chandra-ocr: source_path ai.eagle.chandra-ocr -> ocr-bench（本機）
Status transitions (1):
  - mini.chandra-ocr  verification: UNVERIFIED -> PARTIAL
Added dependencies (3):
  - D.CHANDRA-01
  - D.CHANDRA-02
  - D.CHANDRA-03
Unresolved blockers (4):
  - GAP-003
  - GAP-004
  - GAP-014
  - GAP-023
Affected views (5):
  - L0.current
  - L0.target
  - L1.fubao-rag
  - L1.mini
  - L1.products-infra
```

## v0.10.0 — 2026-12-17

QA 可靠性：GAP-001／018 關閉、MR 共識、執行鎖、判官固定模型與呼叫紀錄、12/17 工單狀態交易化與整批期限、套用中斷復原上線、剩餘缺口；新增回報字串 ARCHITECTURE_SYNC_PENDING_APPROVAL；自測快照依版本排序

```
ARCHITECTURE DELTA  v0.9.0 -> v0.10.0
Evidence cutoff: 2026-12-16 -> 2026-12-17
Changed components (2):
  - qa.judge: repository qa-tickets -> eagle-qa; source_path qa（本機） (judge／blind_replay) -> eagle-qa：QA/系統/工具（qa.py 判官與盲判、cand.py、journey_gate.py、blind_replay.py）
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

## v0.9.0 — 2026-12-16

Knowledge Distillation 結案：ADR-0009 改 RECORDED、GAP-026 整合基準、SEC-1b 標 P0

```
ARCHITECTURE DELTA  v0.8.0 -> v0.9.0
Changed components (2):
  - fr.agent-core-spec: status/responsibility only
  - sbx.fr-agent-integration: approved_by ADR-0009 -> None
Status transitions (1):
  - fr.agent-core-spec  lifecycle: CANDIDATE -> FROZEN
Changed architecture decisions (1):
  - ADR-0009: APPROVED -> RECORDED
Unresolved blockers (4):
  - GAP-003
  - GAP-004
  - GAP-014
  - GAP-023
Affected views (1):
  - L1.field-report
```

## v0.8.0 — 2026-12-16

FR Agent Core freeze 知識回灌：sandbox 凍結狀態、ADR-0009／0010、LLM 品質與契約分歧缺口

```
ARCHITECTURE DELTA  v0.7.0 -> v0.8.0
Evidence cutoff: 2026-12-14 -> 2026-12-16
Changed components (1):
  - sbx.fr-agent-integration: name FR Agent Sandbox（mock） -> FR Agent Sandbox; approved_by None -> ADR-0009
Status transitions (2):
  - sbx.fr-agent-integration  deployment: NOT_DEPLOYED -> UNKNOWN
  - sbx.fr-agent-integration  lifecycle: EXPERIMENTAL -> FROZEN
Added dependencies (1):
  - D.FR-46
New architecture decisions (2):
  - ADR-0009
  - ADR-0010
Unresolved blockers (4):
  - GAP-003
  - GAP-004
  - GAP-014
  - GAP-023
Affected views (7):
  - L0.current
  - L0.target
  - L1.agent-runtime
  - L1.fubao-rag
  - L1.mini
  - L2.contract-review
  - L2.rag-retrieval
```

## v0.7.0 — 2026-12-14

FR Agent Sandbox：Slice 2 Procore Push mock integration

```
ARCHITECTURE DELTA  v0.6.0 -> v0.7.0
Added components (1):
  - sbx.fr-agent-integration
Unresolved blockers (4):
  - GAP-003
  - GAP-004
  - GAP-014
  - GAP-023
```

## v0.6.0 — 2026-12-14

Vertical Slice 1 implementation (agent-core on local branch, harness-verified)

```
ARCHITECTURE DELTA  v0.5.0 -> v0.6.0
Changed components (1):
  - target.product-agent-runtime: source_path frontend/src/agent-core/（尚未建立） -> frontend/src/agent-core/（本機分支 feat/agent-core-slice1，未合併）
Status transitions (2):
  - target.product-agent-runtime  implementation: NOT_STARTED -> PARTIAL
  - target.product-agent-runtime  verification: UNVERIFIED -> PARTIAL
Unresolved blockers (4):
  - GAP-003
  - GAP-004
  - GAP-014
  - GAP-023
Affected views (2):
  - L0.target
  - L2.fr-push-procore
```

## v0.5.0 — 2026-12-14

FR Phase 0 — Interface Decision & Integration Kickoff

```
ARCHITECTURE DELTA  v0.4.0 -> v0.5.0
New architecture decisions (1):
  - ADR-0008
Unresolved blockers (4):
  - GAP-003
  - GAP-004
  - GAP-014
  - GAP-023
```

## v0.4.0 — 2026-12-14

FR Phase 0 Agent Core Interface Spec (draft; PM runtime decision recorded)

```
ARCHITECTURE DELTA  v0.3.0 -> v0.4.0
Added components (3):
  - fr.agent-core-spec
  - prod.sandbox-procore-upload
  - target.pms-agent-api
Changed components (1):
  - target.product-agent-runtime: name 產品 Agent runtime -> 產品 Agent Core; repository UNKNOWN -> gitlab eagle-ai/pms/field-report/pms-field-report-web; source_path UNKNOWN -> frontend/src/agent-core/（尚未建立）; owner None -> Duck; approved_by None -> ADR-0006
Status transitions (1):
  - target.product-agent-runtime  lifecycle: PROPOSED -> APPROVED
Added dependencies (3):
  - D.T-10
  - D.T-11
  - D.T-12
Changed dependencies (1):
  - D.T-07: flow 經 PMS API 讀寫（server 端權限與核准） -> 以使用者本人 bearer 讀報告、案場、Task（不使用服務帳號）
New architecture decisions (2):
  - ADR-0006
  - ADR-0007
Unresolved blockers (4):
  - GAP-003
  - GAP-004
  - GAP-014
  - GAP-023
Affected views (9):
  - L0.current
  - L0.target
  - L1.field-report
  - L1.products-infra
  - L1.qa-mr
  - L2.fr-edit-journey
  - L2.fr-push-procore
  - L2.qa-ticket-lifecycle
  - L3.fr-revision-publish
```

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

