# ADR-0003: Lab 與產品之間只傳純檔案
- Status: RECORDED
- Date: 2026-12-13
- Approver:
- Evidence: EV-ARCH-MD, EV-HANDOVER
- Affects: fr.portable-assets, air.portable-package, target.product-agent-runtime

## Decision（記錄既有規則 B6）
- Lab 與產品之間不共用帳號、資料庫、token、記憶。
- 交給產品團隊的只有經 eval、由 owner 核准的規則、schema、eval 案例。
- 目前沒有任何資產已交給產品團隊（B6「尚未發生」）。

## Consequences
- 依賴圖中跨 Lab／產品的邊一律標 TB.LAB-PRODUCT，且目前全部是 PROPOSED。
