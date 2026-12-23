# Delta v0.12.0 → v0.13.0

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
