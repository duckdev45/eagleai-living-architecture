# Delta v0.16.0 → v0.17.0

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
