# Delta v0.3.0 → v0.4.0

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
