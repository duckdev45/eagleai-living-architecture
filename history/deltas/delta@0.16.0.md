# Delta v0.15.0 → v0.16.0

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
