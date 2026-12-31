# Architecture changelog

每個版本只在有結構性變更時產生（見 ARCHITECTURE.md §更新規則）。最新在最上面。

## v0.25.0 — 2026-12-31

日報填進度上線，大同每日清單改讀正式填報

```
ARCHITECTURE DELTA  v0.24.0 -> v0.25.0
Changed components (1):
  - target.pms-site-progress: repository n/a (not started) -> gitlab eagle-ai/pms/fullstack/pms; source_path LOCAL_ONLY -> frontend/src/features/daily-report/site-progress; execution_environment UNKNOWN -> AWS
Status transitions (3):
  - target.pms-site-progress  implementation: NOT_STARTED -> IMPLEMENTED
  - target.pms-site-progress  deployment: NOT_DEPLOYED -> DEPLOYED
  - target.pms-site-progress  lifecycle: PROPOSED -> ACTIVE
Added dependencies (1):
  - D.DATA-23P
Changed dependencies (1):
  - D.T-SP1: status PROPOSED -> CURRENT
Unresolved blockers (4):
  - GAP-003
  - GAP-004
  - GAP-014
  - GAP-023
Affected views (15):
  - L0.applications
  - L0.current
  - L0.engineering-twin
  - L0.lab-now
  - L0.target
  - L1.field-report
  - L1.fubao-rag
  - L1.mini
  - L1.products-infra
  - L1.qa-mr
  - L1.rnd-architecture
  - L2.fr-edit-journey
  - L2.fr-push-procore
  - L2.qa-ticket-lifecycle
  - L3.fr-revision-publish
```

## v0.24.0 — 2026-12-31

福寶建案清單與各案進度改由程式直接回答

```
ARCHITECTURE DELTA  v0.23.0 -> v0.24.0
Evidence cutoff: 2026-12-29 -> 2026-12-31
Added dependencies (1):
  - D.FB-21
Unresolved blockers (4):
  - GAP-003
  - GAP-004
  - GAP-014
  - GAP-023
Affected views (8):
  - L0.applications
  - L0.current
  - L0.engineering-twin
  - L0.target
  - L1.fubao-rag
  - L1.mini
  - L1.rnd-architecture
  - L2.rag-retrieval
```

## v0.23.0 — 2026-12-29

工地進度巡檢上線試跑；日報填進度列為提案

```
ARCHITECTURE DELTA  v0.22.0 -> v0.23.0
Evidence cutoff: 2026-12-28 -> 2026-12-29
Added components (2):
  - data.site-patrol
  - target.pms-site-progress
Added dependencies (5):
  - D.DATA-22
  - D.DATA-23
  - D.DATA-24
  - D.T-SP1
  - D.T-SP2
Unresolved blockers (4):
  - GAP-003
  - GAP-004
  - GAP-014
  - GAP-023
Affected views (16):
  - L0.applications
  - L0.current
  - L0.engineering-twin
  - L0.lab-now
  - L0.target
  - L1.field-report
  - L1.fubao-rag
  - L1.mini
  - L1.products-infra
  - L1.qa-mr
  - L1.rnd-architecture
  - L2.fr-edit-journey
  - L2.fr-push-procore
  - L2.qa-ticket-lifecycle
  - L2.rag-retrieval
  - L3.fr-revision-publish
```

## v0.22.0 — 2026-12-28

共用套件發新版後自動更新 Field 網站（只到 DEV）

```
ARCHITECTURE DELTA  v0.21.0 -> v0.22.0
Evidence cutoff: 2026-12-27 -> 2026-12-28
Added components (1):
  - qa.core-bump
Added dependencies (4):
  - D.QA-30
  - D.QA-31
  - D.QA-32
  - D.QA-33
Unresolved blockers (4):
  - GAP-003
  - GAP-004
  - GAP-014
  - GAP-023
Affected views (9):
  - L0.applications
  - L0.current
  - L0.target
  - L1.agent-runtime
  - L1.mini
  - L1.products-infra
  - L1.qa-mr
  - L2.qa-ticket-lifecycle
  - L3.reqa-decision
```

## v0.21.0 — 2026-12-27

Herdr 退役、補上 Orca、修正過時題數與施工階段推估的限制

```
ARCHITECTURE DELTA  v0.20.0 -> v0.21.0
Added components (1):
  - agent.orca
Changed components (2):
  - agent.herdr: status/responsibility only
  - fubao.regression: name 每晚回歸（18 題） -> 每晚回歸（21 題）
Status transitions (3):
  - agent.herdr  verification: UNKNOWN -> NOT_APPLICABLE
  - agent.herdr  deployment: LAB_ONLY -> NOT_DEPLOYED
  - agent.herdr  lifecycle: EXPERIMENTAL -> REMOVED
Added dependencies (1):
  - D.AG-20
Unresolved blockers (4):
  - GAP-003
  - GAP-004
  - GAP-014
  - GAP-023
Affected views (9):
  - L0.applications
  - L0.current
  - L0.engineering-twin
  - L0.target
  - L1.agent-runtime
  - L1.fubao-rag
  - L1.mini
  - L1.qa-mr
  - L1.rnd-architecture
```

## v0.20.0 — 2026-12-27

加入施工階段推估；並含建案主檔與簽呈附件下載（取代 uof-att-20261227-01）

```
ARCHITECTURE DELTA  v0.19.0 -> v0.20.0
Evidence cutoff: 2026-12-26 -> 2026-12-27
Added components (1):
  - data.stage-progress
Added dependencies (3):
  - D.DATA-20
  - D.DATA-21
  - D.FB-20
Glossary terms added (1):
  - T.stage-recognition
Unresolved blockers (4):
  - GAP-003
  - GAP-004
  - GAP-014
  - GAP-023
Affected views (10):
  - L0.applications
  - L0.current
  - L0.engineering-twin
  - L0.lab-now
  - L0.target
  - L1.field-report
  - L1.fubao-rag
  - L1.mini
  - L1.products-infra
  - L1.rnd-architecture
```

## v0.19.0 — 2026-12-26

Mac mini 業務盤點對齊：三項新業務、福寶資料流更正、版本更新；七個研發原型結案與研發階段收尾；Agent Core 更新到 269e87e

```
ARCHITECTURE DELTA  v0.18.0 -> v0.19.0
Evidence cutoff: 2026-12-25 -> 2026-12-26
Added components (10):
  - data.drawing-pdf
  - fubao.feedback
  - fubao.night-batch
  - rnd.aesi
  - rnd.cpi
  - rnd.edtir
  - rnd.eint
  - rnd.ewil
  - rnd.local-ai-efficiency
  - rnd.revi
Changed components (5):
  - agent.claude-code: name Claude Code CLI 2.1.346 -> Claude Code CLI 2.1.347
  - agent.codex-cli: name Codex CLI 0.174.0 -> Codex CLI 0.177.4
  - fubao.open-webui: name Open WebUI 0.13.0 -> Open WebUI 0.13.4
  - mini.ops-reports: status/responsibility only
  - sbx.fr-agent-integration: source_path frontend/src/features/fr-agent、frontend/src/agent-core（vendored）、frontend/src/app/api/fr-agent -> frontend/src/agent-core、frontend/src/features/fr-agent、frontend/src/app/api/fr-agent
Added dependencies (28):
  - D.DATA-05
  - D.FB-14
  - D.FB-15
  - D.FB-16
  - D.FB-17
  - D.FB-18
  - D.FB-19
  - D.FR-47
  - D.HOST-19
  - D.HOST-20
  - D.HOST-21
  - D.HOST-22
  - D.HOST-23
  - D.RND-36
  - D.RND-37
  - D.RND-38
  - D.RND-39
  - D.RND-40
  - D.RND-41
  - D.RND-42
  - D.RND-43
  - D.RND-44
  - D.RND-45
  - D.RND-46
  - D.RND-47
  - D.RND-48
  - D.RND-49
  - D.RND-50
Changed dependencies (3):
  - D.FB-07: source fubao.open-webui -> fubao.router; flow 重排序 -> 把候選段落重新排序；失敗就用原排序
  - D.FR-46: flow 合成資料的對話與工具結果（Demo 核准範圍）；PMS 只限指定的一份 DEV 測試草稿 -> 啟用真實模型時，送出對話與工具結果，或草稿建議與審查所需的文字；PMS DEV 資料要另外開啟
  - D.T-13: type reads -> calls; flow 只讀活動與推送狀態（限本機測試模式） -> 讀活動與推送狀態；開啟後可建立核准、送出決定、執行、對帳與保存對話; direction TARGET_TO_SOURCE -> BIDIRECTIONAL; access READ -> READ_WRITE
Glossary terms added (16):
  - T.agent-execution-contract
  - T.conditional-forecast
  - T.decision-intelligence
  - T.draft-edit-proposal
  - T.drawing-to-inspection
  - T.engineering-copilot
  - T.engineering-reasoning
  - T.event-journal
  - T.evidence-aware-progress
  - T.impact-analysis
  - T.projection-activation
  - T.recovery-console
  - T.resource-admission
  - T.semantic-edit-guard
  - T.verified-checkpoint
  - T.what-if-simulation
Glossary capability changes (37):
  - T.agent-task-contract components: ['rnd.evi'] -> ['rnd.evi', 'rnd.eint', 'rnd.ewil', 'rnd.aesi']
  - T.audit-chain components: ['rnd.edai', 'rnd.eiil', 'rnd.evtl'] -> ['rnd.edai', 'rnd.eiil', 'rnd.evtl', 'rnd.edtir']
  - T.bitemporal components: ['rnd.tkg', 'rnd.edt'] -> ['rnd.tkg', 'rnd.edt', 'rnd.edtir', 'rnd.eint', 'rnd.ewil']
  - T.checkpoint-replay components: ['rnd.opsres', 'rnd.eiil'] -> ['rnd.opsres', 'rnd.eiil', 'rnd.edtir', 'rnd.local-ai-efficiency']
  - T.decision-ledger components: ['rnd.edt'] -> ['rnd.edt', 'rnd.edtir']
  - T.delivery-ledger components: ['rnd.edt'] -> ['rnd.edt', 'rnd.edtir']
  - T.drawing-applicability components: ['rnd.edt'] -> ['rnd.edt', 'rnd.eint', 'rnd.ewil']
  - T.execution-safety components: ['rnd.tvh'] -> ['rnd.tvh', 'rnd.revi']
  - T.human-confirmed-simulated components: ['rnd.eiil'] -> ['rnd.eiil', 'rnd.ewil']
  - T.idempotency components: ['rnd.opsres'] -> ['rnd.opsres', 'rnd.edtir']
  - T.integration-evidence-level components: ['rnd.eiil'] -> ['rnd.eiil', 'rnd.ewil']
  - T.matched-baseline components: ['rnd.eiil'] -> ['rnd.eiil', 'rnd.eint', 'rnd.ewil', 'rnd.aesi', 'rnd.local-ai-efficiency', 'rnd.cpi']
  - T.multi-dim-state components: ['rnd.ese', 'rnd.edt'] -> ['rnd.ese', 'rnd.edt', 'rnd.eint']
  - T.post-blind components: ['rnd.eiil', 'rnd.cintel'] -> ['rnd.eiil', 'rnd.cintel', 'rnd.eint', 'rnd.ewil', 'rnd.aesi', 'rnd.local-ai-efficiency', 'rnd.cpi', 'rnd.revi']
  - T.provenance components: ['rnd.fubot-quality', 'rnd.eiil'] -> ['rnd.fubot-quality', 'rnd.eiil', 'rnd.ewil', 'rnd.aesi', 'rnd.cpi']
  - T.resource-gate components: ['rnd.eiil', 'rnd.opsres'] -> ['rnd.eiil', 'rnd.opsres', 'rnd.local-ai-efficiency']
  - T.scoped-reinspection components: ['rnd.tvh'] -> ['rnd.tvh', 'rnd.eint', 'rnd.ewil']
  - T.shared-regression components: ['rnd.eiil', 'rnd.ese', 'rnd.tvh', 'rnd.edt'] -> ['rnd.eiil', 'rnd.ese', 'rnd.tvh', 'rnd.edt', 'rnd.edtir', 'rnd.eint', 'rnd.revi']
  - T.source-authority components: ['rnd.evi'] -> ['rnd.evi', 'rnd.ewil']
  - T.two-track-sampling components: ['rnd.evi'] -> ['rnd.evi', 'rnd.eint']
  - T.verified-rebuild components: ['rnd.edt'] -> ['rnd.edt', 'rnd.edtir']
  - T.agent-execution-contract added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.conditional-forecast added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.decision-intelligence added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.draft-edit-proposal added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.drawing-to-inspection added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.engineering-copilot added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.engineering-reasoning added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.event-journal added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.evidence-aware-progress added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.impact-analysis added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.projection-activation added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.recovery-console added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.resource-admission added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.semantic-edit-guard added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.verified-checkpoint added: PROTOTYPE / NOT_VERIFIED
  - T.what-if-simulation added: PROTOTYPE / SYNTHETIC_VERIFIED
Glossary terms changed (21):
  - T.agent-task-contract
  - T.audit-chain
  - T.bitemporal
  - T.checkpoint-replay
  - T.decision-ledger
  - T.delivery-ledger
  - T.drawing-applicability
  - T.execution-safety
  - T.human-confirmed-simulated
  - T.idempotency
  - T.integration-evidence-level
  - T.matched-baseline
  - T.multi-dim-state
  - T.post-blind
  - T.provenance
  - T.resource-gate
  - T.scoped-reinspection
  - T.shared-regression
  - T.source-authority
  - T.two-track-sampling
  - T.verified-rebuild
Unresolved blockers (4):
  - GAP-003
  - GAP-004
  - GAP-014
  - GAP-023
Affected views (20):
  - L0.applications
  - L0.current
  - L0.engineering-twin
  - L0.lab-now
  - L0.target
  - L1.agent-runtime
  - L1.cdc
  - L1.field-report
  - L1.fubao-rag
  - L1.mini
  - L1.products-infra
  - L1.qa-mr
  - L1.rnd-architecture
  - L2.agent-core-runtime
  - L2.contract-review
  - L2.fr-edit-journey
  - L2.fr-push-procore
  - L2.qa-ticket-lifecycle
  - L2.rag-retrieval
  - L3.fr-revision-publish
```

## v0.18.0 — 2026-12-25

Hermes Agent 升級 v1.1.1

```
ARCHITECTURE DELTA  v0.17.0 -> v0.18.0
Evidence cutoff: 2026-12-23 -> 2026-12-25
Changed components (1):
  - agent.hermes: name Hermes Agent v0.23.6 -> Hermes Agent v1.1.1
Unresolved blockers (4):
  - GAP-003
  - GAP-004
  - GAP-014
  - GAP-023
Affected views (4):
  - L0.current
  - L0.target
  - L1.agent-runtime
  - L1.qa-mr
```

## v0.17.0 — 2026-12-23

首頁改為兩個分頁：EDT（Lab 目前在做什麼、工程數位孿生分層）與 Agent Core（runtime 流程、實際應用）；Agent Core、PMS Agent API、Procore 模組狀態更新到 12/23

```
ARCHITECTURE DELTA  v0.16.0 -> v0.17.0
Changed components (4):
  - ext.procore: status/responsibility only
  - sbx.fr-agent-integration: execution_environment UNKNOWN -> AWS
  - target.fr-procore-adapter: repository UNKNOWN -> gitlab eagle-ai/pms/fullstack/pms; source_path UNKNOWN -> server/src/modules/procore
  - target.pms-agent-api: repository UNKNOWN -> gitlab eagle-ai/pms/fullstack/pms; source_path UNKNOWN -> server/src/modules/agent
Status transitions (14):
  - ext.procore  implementation: NOT_STARTED -> NOT_APPLICABLE
  - ext.procore  verification: UNVERIFIED -> NOT_APPLICABLE
  - ext.procore  deployment: NOT_DEPLOYED -> NOT_APPLICABLE
  - ext.procore  lifecycle: PROPOSED -> ACTIVE
  - sbx.fr-agent-integration  deployment: UNKNOWN -> DEPLOYED
  - sbx.fr-agent-integration  lifecycle: FROZEN -> EXPERIMENTAL
  - target.fr-procore-adapter  implementation: NOT_STARTED -> IMPLEMENTED
  - target.fr-procore-adapter  verification: UNVERIFIED -> UNKNOWN
  - target.fr-procore-adapter  deployment: NOT_DEPLOYED -> DEPLOYED
  - target.fr-procore-adapter  lifecycle: PROPOSED -> ACTIVE
  - target.pms-agent-api  implementation: NOT_STARTED -> IMPLEMENTED
  - target.pms-agent-api  verification: UNVERIFIED -> PARTIAL
  - target.pms-agent-api  deployment: NOT_DEPLOYED -> DEPLOYED
  - target.pms-agent-api  lifecycle: PROPOSED -> ACTIVE
Added dependencies (1):
  - D.T-13
Changed dependencies (4):
  - D.FR-46: flow 合成資料的對話與工具結果（Demo 核准範圍；PMS 模式拒絕真實模型） -> 合成資料的對話與工具結果（Demo 核准範圍）；PMS 只限指定的一份 DEV 測試草稿
  - D.T-02: flow 推送報告／觀察項並留下可對帳紀錄 -> 推送報告 PDF／開觀察項（程式已上線，尚無實際送出證據）; status PROPOSED -> CURRENT
  - D.T-03: status PROPOSED -> CURRENT
  - D.T-12: flow 核准後執行 Export Plan（Idempotency-Key、opId、對帳） -> 核准後執行（冪等鍵、固定步驟編號、對帳）; status PROPOSED -> CURRENT
Unresolved blockers (4):
  - GAP-003
  - GAP-004
  - GAP-014
  - GAP-023
Affected views (19):
  - L0.applications
  - L0.current
  - L0.engineering-twin
  - L0.lab-now
  - L0.target
  - L1.agent-runtime
  - L1.field-report
  - L1.fubao-rag
  - L1.mini
  - L1.products-infra
  - L1.qa-mr
  - L1.rnd-architecture
  - L2.agent-core-runtime
  - L2.contract-review
  - L2.fr-edit-journey
  - L2.fr-push-procore
  - L2.qa-ticket-lifecycle
  - L2.rag-retrieval
  - L3.fr-revision-publish
```

## v0.16.0 — 2026-12-23

Engineering Digital Twin Round 01 結案：由規劃改為部分驗證的合成原型；其他模組成熟度不變

```
ARCHITECTURE DELTA  v0.15.0 -> v0.16.0
Changed components (1):
  - rnd.edt: kind function -> repo; repository 尚未建立 -> eagle-engineering-digital-twin-rnd（本機，無 remote）; catalog.maturity PLANNED -> PROTOTYPE; catalog.verification_level NOT_VERIFIED -> SYNTHETIC_VERIFIED; catalog.scope 圖面異動影響範圍、局部狀態失效、合法通過召回率。 -> 圖面多對多適用與改版影響、多軸工程狀態、雙時間查詢、決定與通知事件、核對後重建、授權出口、本機檢視原型。; catalog.out_of_scope 不取代既有正式系統。 -> 不接真實資料、不部署、不自動核准或派工、不判斷付款、不定案公司編號規則。; catalog.basis 只有任務書中的定位；EVI Round 01 只驗證合成契約，不代表本模組已開始。 -> 合成資料的研究原型，結案等級為部分驗證。凍結後正式題 500 題只跑一次：491 題通過、1 題漏擋、8 題執行失敗；16 個 gate 中 8 通過、6 部分通過、2 未通過（安全重建、正式挑戰）。引擎、題目與評估器是同一作者，尚未獨立審查；HUMAN_VERIFIED＝0。; catalog.rounds None -> [{'round': 'Round 01 凍結', 'status': '挑戰前凍結', 'tag': 'edt-r01-freeze', 'commit': 'd59257d', 'date': '2026-12-23'}, {'round': 'Round 01', 'status': '已結案（部分驗證）', 'tag': 'edt-r01-final', 'commit': 'd098c4e', 'date': '2026-12-23'}]; catalog.verified_by None -> ['EV-RND-EDT-TEST']
Status transitions (4):
  - rnd.edt  implementation: NOT_STARTED -> IMPLEMENTED
  - rnd.edt  verification: UNVERIFIED -> PARTIAL
  - rnd.edt  deployment: NOT_DEPLOYED -> LAB_ONLY
  - rnd.edt  lifecycle: PROPOSED -> FROZEN
Added dependencies (2):
  - D.RND-34
  - D.RND-35
Glossary terms added (4):
  - T.decision-ledger
  - T.delivery-ledger
  - T.drawing-applicability
  - T.verified-rebuild
Glossary capability changes (11):
  - T.bitemporal components: ['rnd.tkg'] -> ['rnd.tkg', 'rnd.edt']
  - T.engineering-digital-twin maturity: PLANNED -> PROTOTYPE
  - T.engineering-digital-twin verification_level: NOT_VERIFIED -> SYNTHETIC_VERIFIED
  - T.engineering-digital-twin components: None -> ['rnd.edt']
  - T.engineering-digital-twin planned_in: ['rnd.edt'] -> None
  - T.multi-dim-state components: ['rnd.ese'] -> ['rnd.ese', 'rnd.edt']
  - T.shared-regression components: ['rnd.eiil', 'rnd.ese', 'rnd.tvh'] -> ['rnd.eiil', 'rnd.ese', 'rnd.tvh', 'rnd.edt']
  - T.decision-ledger added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.delivery-ledger added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.drawing-applicability added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.verified-rebuild added: PROTOTYPE / NOT_VERIFIED
Glossary terms changed (4):
  - T.bitemporal
  - T.engineering-digital-twin
  - T.multi-dim-state
  - T.shared-regression
Unresolved blockers (4):
  - GAP-003
  - GAP-004
  - GAP-014
  - GAP-023
Affected views (1):
  - L1.rnd-architecture
```

## v0.15.0 — 2026-12-23

Trust & Validation Hardening Sprint 01 結案：新增候選修補與共用回歸；原模組成熟度不變

```
ARCHITECTURE DELTA  v0.14.0 -> v0.15.0
Evidence cutoff: 2026-12-22 -> 2026-12-23
Added components (1):
  - rnd.tvh
Added dependencies (3):
  - D.RND-31
  - D.RND-32
  - D.RND-33
Glossary terms added (6):
  - T.evaluation-integrity
  - T.execution-safety
  - T.qualification-separation
  - T.scoped-reinspection
  - T.serving-boundary
  - T.temporal-validity
Glossary capability changes (7):
  - T.shared-regression components: ['rnd.eiil', 'rnd.ese'] -> ['rnd.eiil', 'rnd.ese', 'rnd.tvh']
  - T.evaluation-integrity added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.execution-safety added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.qualification-separation added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.scoped-reinspection added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.serving-boundary added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.temporal-validity added: PROTOTYPE / SYNTHETIC_VERIFIED
Glossary terms changed (1):
  - T.shared-regression
Unresolved blockers (4):
  - GAP-003
  - GAP-004
  - GAP-014
  - GAP-023
Affected views (1):
  - L1.rnd-architecture
```

## v0.14.0 — 2026-12-23

EVI Round 01 結案：新增驗證層；EDT、EIT、EAO 列為規劃

```
ARCHITECTURE DELTA  v0.13.0 -> v0.14.0
Added components (4):
  - rnd.eao
  - rnd.edt
  - rnd.eit
  - rnd.evi
Added dependencies (11):
  - D.RND-20
  - D.RND-21
  - D.RND-22
  - D.RND-23
  - D.RND-24
  - D.RND-25
  - D.RND-26
  - D.RND-27
  - D.RND-28
  - D.RND-29
  - D.RND-30
Glossary terms added (12):
  - T.agent-task-contract
  - T.blind-evaluation-runner
  - T.delegated-authorization
  - T.engineering-digital-twin
  - T.golden-dataset-registry
  - T.product-readiness-gate
  - T.protocol-gateway
  - T.review-adjudication
  - T.scoped-state-validation
  - T.source-authority
  - T.two-track-sampling
  - T.validation-portal
Glossary capability changes (12):
  - T.agent-task-contract added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.blind-evaluation-runner added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.delegated-authorization added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.engineering-digital-twin added: PLANNED / NOT_VERIFIED
  - T.golden-dataset-registry added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.product-readiness-gate added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.protocol-gateway added: PLANNED / NOT_VERIFIED
  - T.review-adjudication added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.scoped-state-validation added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.source-authority added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.two-track-sampling added: PROTOTYPE / SYNTHETIC_VERIFIED
  - T.validation-portal added: PROTOTYPE / SYNTHETIC_VERIFIED
Unresolved blockers (4):
  - GAP-003
  - GAP-004
  - GAP-014
  - GAP-023
Affected views (1):
  - L1.rnd-architecture
```

## v0.13.0 — 2026-12-23

ESTE Round 01 結案：ESE、EVTL、TKG 由規劃改為凍結原型

```
ARCHITECTURE DELTA  v0.12.0 -> v0.13.0
Changed components (3):
  - rnd.ese: repository 尚未建立 -> eagle-engineering-state-trust-rnd（本機，無 remote）; catalog.maturity PLANNED -> PROTOTYPE; catalog.verification_level NOT_VERIFIED -> SYNTHETIC_VERIFIED; catalog.basis 任務書已備（Engineering State & Trust Engine Round 01），尚未開始。 -> 合成資料：80 項測試通過；凍結後正式挑戰 172 案只跑一次，凍結版 3 個 gate 未過；修正後同題重跑列為 POST_BLIND，不是新的盲測；HUMAN_VERIFIED＝0。; catalog.rounds None -> [{'round': 'Round 01 引擎凍結', 'status': '挑戰前凍結', 'tag': 'est-r01-freeze', 'commit': 'bc0073a', 'date': '2026-12-22'}, {'round': 'Round 01', 'status': '已結案（凍結）', 'tag': 'est-r01-final', 'commit': '9c26c61', 'date': '2026-12-22'}]; catalog.verified_by None -> ['EV-RND-ESTE-TEST']
  - rnd.evtl: repository 尚未建立 -> eagle-engineering-state-trust-rnd（本機，無 remote）; catalog.maturity PLANNED -> PROTOTYPE; catalog.verification_level NOT_VERIFIED -> SYNTHETIC_VERIFIED; catalog.basis 任務書已備；前身為 EDAI Trust Sprint 與 EIIL 實驗室信任層（皆為合成驗證原型）。 -> 合成資料：80 項測試通過；凍結後正式挑戰 172 案只跑一次，凍結版 3 個 gate 未過；修正後同題重跑列為 POST_BLIND，不是新的盲測；HUMAN_VERIFIED＝0。; catalog.rounds None -> [{'round': 'Round 01 引擎凍結', 'status': '挑戰前凍結', 'tag': 'est-r01-freeze', 'commit': 'bc0073a', 'date': '2026-12-22'}, {'round': 'Round 01', 'status': '已結案（凍結）', 'tag': 'est-r01-final', 'commit': '9c26c61', 'date': '2026-12-22'}]; catalog.verified_by None -> ['EV-RND-ESTE-TEST']
  - rnd.tkg: repository 尚未建立 -> eagle-engineering-state-trust-rnd（本機，無 remote）; catalog.maturity PLANNED -> PROTOTYPE; catalog.verification_level NOT_VERIFIED -> SYNTHETIC_VERIFIED; catalog.basis 任務書已備（Bitemporal Engineering Knowledge Graph），尚未開始。 -> 合成資料：80 項測試通過；凍結後正式挑戰 172 案只跑一次，凍結版 3 個 gate 未過；修正後同題重跑列為 POST_BLIND，不是新的盲測；HUMAN_VERIFIED＝0。; catalog.rounds None -> [{'round': 'Round 01 引擎凍結', 'status': '挑戰前凍結', 'tag': 'est-r01-freeze', 'commit': 'bc0073a', 'date': '2026-12-22'}, {'round': 'Round 01', 'status': '已結案（凍結）', 'tag': 'est-r01-final', 'commit': '9c26c61', 'date': '2026-12-22'}]; catalog.verified_by None -> ['EV-RND-ESTE-TEST']
Status transitions (12):
  - rnd.ese  implementation: NOT_STARTED -> IMPLEMENTED
  - rnd.ese  verification: UNVERIFIED -> PARTIAL
  - rnd.ese  deployment: NOT_DEPLOYED -> LAB_ONLY
  - rnd.ese  lifecycle: PROPOSED -> FROZEN
  - rnd.evtl  implementation: NOT_STARTED -> IMPLEMENTED
  - rnd.evtl  verification: UNVERIFIED -> PARTIAL
  - rnd.evtl  deployment: NOT_DEPLOYED -> LAB_ONLY
  - rnd.evtl  lifecycle: PROPOSED -> FROZEN
  - rnd.tkg  implementation: NOT_STARTED -> IMPLEMENTED
  - rnd.tkg  verification: UNVERIFIED -> PARTIAL
  - rnd.tkg  deployment: NOT_DEPLOYED -> LAB_ONLY
  - rnd.tkg  lifecycle: PROPOSED -> FROZEN
Changed dependencies (7):
  - D.RND-11: flow 證據交換契約、授權與稽核（規劃） -> 證據交換契約驗證；授權在讀取時檢查; status PROPOSED -> CURRENT
  - D.RND-12: flow 當時有效／當時已知的雙時間查詢（規劃） -> 當時有效／當時已知的雙時間查詢; status PROPOSED -> CURRENT
  - D.RND-13: flow 依當前權限過濾的關聯查詢（規劃） -> 查詢模組內建權限過濾（規劃）；目前由原型頁面後端檢查
  - D.RND-14: flow 23 項共用回歸案例與已知反例（規劃中的輸入） -> 23 項共用回歸案例；58% 誤判場景的同條件對照; status PROPOSED -> CURRENT
  - D.RND-15: flow 實體解析與 trustlib 作為信任層前身（規劃） -> 信任測試對照執行凍結的 trustlib；授權層另行實作; status PROPOSED -> CURRENT
  - D.RND-16: flow 圖面異動、版次、PARTIAL_DIFF 作為失效來源（規劃） -> 只測圖面正規化 adapter；完整差異引擎未執行，影響範圍為模擬; status PROPOSED -> CURRENT
  - D.RND-18: flow 語音觀測候選（規劃） -> 只測語音欄位 adapter，合成文字; status PROPOSED -> CURRENT
Glossary capability changes (22):
  - T.audit-chain components: ['rnd.edai', 'rnd.eiil'] -> ['rnd.edai', 'rnd.eiil', 'rnd.evtl']
  - T.audit-chain planned_in: ['rnd.evtl'] -> None
  - T.authorization-cache components: ['rnd.edai', 'rnd.eiil'] -> ['rnd.edai', 'rnd.eiil', 'rnd.evtl']
  - T.authorization-cache planned_in: ['rnd.evtl'] -> None
  - T.bitemporal maturity: PLANNED -> PROTOTYPE
  - T.bitemporal verification_level: NOT_VERIFIED -> SYNTHETIC_VERIFIED
  - T.bitemporal components: None -> ['rnd.tkg']
  - T.bitemporal planned_in: ['rnd.tkg'] -> None
  - T.cic components: ['rnd.eiil'] -> ['rnd.eiil', 'rnd.evtl']
  - T.cic planned_in: ['rnd.evtl'] -> None
  - T.human-verification components: ['rnd.edai'] -> ['rnd.edai', 'rnd.evtl']
  - T.human-verification planned_in: ['rnd.evtl'] -> None
  - T.invalidation maturity: PLANNED -> PROTOTYPE
  - T.invalidation verification_level: NOT_VERIFIED -> SYNTHETIC_VERIFIED
  - T.invalidation components: None -> ['rnd.ese']
  - T.invalidation planned_in: ['rnd.ese'] -> None
  - T.multi-dim-state maturity: PLANNED -> PROTOTYPE
  - T.multi-dim-state verification_level: NOT_VERIFIED -> SYNTHETIC_VERIFIED
  - T.multi-dim-state components: None -> ['rnd.ese']
  - T.multi-dim-state planned_in: ['rnd.ese'] -> None
  - T.shared-regression components: ['rnd.eiil'] -> ['rnd.eiil', 'rnd.ese']
  - T.shared-regression planned_in: ['rnd.ese'] -> None
Glossary terms changed (8):
  - T.audit-chain
  - T.authorization-cache
  - T.bitemporal
  - T.cic
  - T.human-verification
  - T.invalidation
  - T.multi-dim-state
  - T.shared-regression
Unresolved blockers (4):
  - GAP-003
  - GAP-004
  - GAP-014
  - GAP-023
Affected views (1):
  - L1.rnd-architecture
```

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

