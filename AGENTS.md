# AGENTS.md — 維護 ~/architecture 時必須遵守

這個目錄是 EagleAI／Mac mini 的架構正本。完整規則在 `ARCHITECTURE.md`（尤其 §2 資料模型、§5 Update Protocol）。這裡只列**不能違反**的幾條。

1. **只改資料，不改圖。** 圖（`output/`）由 `python3 scripts/arch.py sync` 生成；不手寫、不手改 SVG／HTML。狀態與顏色一律來自 `architecture.json`，不要在 `views.json` 放狀態。
2. **證據先於狀態。** 沒有測試結果就不得標 `VERIFIED`／`PARTIAL`；沒有部署證據就不得標 `DEPLOYED`；POC 通過、程式存在都不算。缺證據寫 `UNKNOWN` 並在 `known_limitations` 說明。`arch.py validate` 會擋，別繞過。
3. **現況與目標分開。** 尚未實作的元件／依賴用 `PROPOSED`（提案）或 `APPROVED`（需指向 `Status: APPROVED` 的 ADR，核准者不能是你自己）。**不得把提案寫進現況。**
4. **保留元件 ID。** 改名只改 `name`；ID 不變，避免歷史斷線。移除元件用 `lifecycle_status: REMOVED`／`DEPRECATED` 並在 Delta 說明，不要悄悄刪。
5. **有結構性變更才同步。** 觸發條件見 `ARCHITECTURE.md` §5.1。同步指令固定：`python3 scripts/arch.py sync --base <Before 記下的 hash> --note "<WP>"`。結果只有三種：Delta、`ARCHITECTURE_UNCHANGED`、`ARCHITECTURE_SYNC_FAILED`——失敗要照實回報，不得假裝已同步。
6. **多 agent 不互相覆蓋。** 用 `patch` 做局部修改；`--base` 不符就重讀再重做；不得刪除 `.arch.lock`。
7. **不放機密。** 不放密碼、token、金鑰、客戶／住戶個資、金額、廠商報價、合約內容、案場與合約代碼。證據只記出處（路徑、commit、日期），不貼內容。公司名一律「福懋」。
8. **只改本目錄。** 不修改產品 repo、QA、福寶、AIR、CDC、Hermes 設定；只讀它們的狀態來查證。
9. **不新增基礎設施。** 不加資料庫、常駐服務、排程、agent framework、Dashboard 框架；只用 JSON、Markdown、Python 標準函式庫與靜態 HTML／SVG。
10. **不要 push。** 除非使用者明確要求；推送走 `scripts/publish.sh`（會先 `check`）。

快速檢查：`python3 scripts/arch.py check`（約 5 秒）。
