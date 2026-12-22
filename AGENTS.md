# AGENTS.md — 維護 ~/architecture 時必須遵守

這個目錄是 EagleAI／Mac mini 的架構正本。完整規則在 `ARCHITECTURE.md`（尤其 §2 資料模型、§5 Update Protocol）。這裡只列**不能違反**的幾條。

1. **只改資料，不改圖。** 圖（`output/`）由 `python3 scripts/arch.py sync` 生成；不手寫、不手改 SVG／HTML。狀態與顏色一律來自 `architecture.json`，不要在 `views.json` 放狀態。
2. **證據先於狀態。** 沒有測試結果就不得標 `VERIFIED`／`PARTIAL`；沒有部署證據就不得標 `DEPLOYED`；POC 通過、程式存在都不算。缺證據寫 `UNKNOWN` 並在 `known_limitations` 說明。`arch.py validate` 會擋，別繞過。
3. **現況與目標分開。** 尚未實作的元件／依賴用 `PROPOSED`（提案）或 `APPROVED`（需指向 `Status: APPROVED` 的 ADR，核准者不能是你自己）。**不得把提案寫進現況。**
4. **保留元件 ID。** 改名只改 `name`；ID 不變，避免歷史斷線。移除元件用 `lifecycle_status: REMOVED`／`DEPRECATED` 並在 Delta 說明，不要悄悄刪。
5. **有結構性變更才同步。** 觸發條件見 `ARCHITECTURE.md` §5.1。寫入一律：`python3 scripts/arch.py apply --base <讀之前記下的 hash> --patch <patch 檔>`（§5.2）。結果只有四種：Delta、`ARCHITECTURE_UNCHANGED`、`ARCHITECTURE_SYNC_FAILED`（失敗要照實回報，不得假裝已同步）、`ARCHITECTURE_SYNC_PENDING_APPROVAL`（patch 已驗證但依指示刻意暫不發布）。
6. **多 agent 不互相覆蓋。** 不直接編輯 `architecture.json`／`views.json`；`stale base` 就重讀再重做 patch；不得刪除 `.arch.lock`。測試只在副本做（`.arch-home` 或 `ARCH_HOME`，設錯會直接失敗）。
7. **不放機密。** 不放密碼、token、金鑰、客戶／住戶個資、金額、廠商報價、合約內容、案場與合約代碼。證據只記出處（commit、日期、`LOCAL_ONLY`），不貼內容。**公開資料檔不放本機路徑**（寫 `LOCAL_ONLY`，路徑用 `arch.py localref` 記在 git-ignored 的 `.local-refs.json`）、同仁姓名寫角色、未修補弱點只寫項目與狀態。公司名一律「福懋」。
8. **只改本目錄。** 不修改產品 repo、QA、福寶、AIR、CDC、Hermes 設定；只讀它們的狀態來查證。
9. **不新增基礎設施。** 不加資料庫、常駐服務、排程、agent framework、Dashboard 框架；只用 JSON、Markdown、Python 標準函式庫與靜態 HTML／SVG。
10. **commit 會自動發布。** Duck 已授權：commit → GitHub → Vercel。只 commit `apply`／`sync` 成功後的狀態；`pre-push` 的 `publish-check` 擋 allowlist 外的檔、洩漏、圖與資料不一致。不要繞過 hook（`--no-verify`），不要把 allowlist 外的東西加進 git。
11. **研發結案要看 Catalog。** 研發輪次結案時檢查 R&D Catalog（成熟度、驗證等級、凍結 tag、上下游、名詞）；凍結的原型不得標為上線，未完成的能力只能 PLANNED／IN_PROGRESS（§2、§5.1 第 9 項）。

快速檢查：`python3 scripts/arch.py check`（約 5 秒）。
