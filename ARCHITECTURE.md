# EagleAI／Mac mini Living Architecture

架構的正本。**不是一次性的圖**：資料在 JSON，圖由程式生成，每次有架構影響的工作結束時同步。
目前版本、更新日、證據截止日、各圖對應的 repo commit 都印在每張圖上。

- 看圖：用瀏覽器開 `output/index.html`（單一檔案，電腦與手機都能讀；不需要伺服器）。單張 SVG 在 `output/svg/`。
- 重跑：`python3 scripts/arch.py check`（驗證＋生成＋可重現檢查＋自我測試）。
- 只需要 Python ≥ 3.9 標準函式庫。**不依賴 Hermes、Claude Code、Codex**，任何人／任何 agent 都用同一套指令。

## 1. 目錄

| 路徑 | 內容 |
|---|---|
| `architecture.json` | 元件、依賴、證據、缺口、信任邊界的**唯一正本** |
| `views.json` | 各視圖的版面（哪些元件放哪一列）；**不含任何狀態**，狀態一律來自 architecture.json |
| `schemas/` | 兩份 JSON Schema（驗證用） |
| `decisions/` | ADR（`ADR-NNNN-*.md`） |
| `history/` | `CHANGELOG.md`、`snapshots/`（每個版本的完整資料）、`deltas/`（每個版本的 Delta） |
| `scripts/` | `arch.py`（CLI）與 `archlib/`（驗證、渲染、Delta、自我測試） |
| `output/` | 生成的 `index.html`、`svg/*.svg`、`manifest.json`（**請勿手改**） |
| `AGENTS.md` | 維護這份資料時 agent 必須遵守的規則 |
| `bundle-allowlist.txt` | 對外交付包的 allowlist |

## 2. 資料模型

### 元件（`components[]`）

必填：`id`（穩定、不改名）、`name`、`summary`、`description`、`layer`、`kind`、`responsibility`、`repository`、`source_path`、`commit`、`execution_environment`、四種狀態、`last_verified`＋`last_verified_basis`（DIRECT 本人查過／REPORT 引用報告／NONE）、`evidence[]`、`known_limitations[]`、`owner`。
選填：`parent`（子系統包含關係）、`branch`、`approved_by`（ADR）、`status_basis`、`execution_note`、`tags`。
元件的依賴**不存在元件裡**，由 `dependencies[]` 反向推出（避免兩份資料）。

### 四種狀態（分開記錄，不互相推導）

| 欄位 | 值 | 意義 |
|---|---|---|
| `implementation_status` | NOT_STARTED／PARTIAL／IMPLEMENTED／UNKNOWN／NOT_APPLICABLE | 程式是否存在、完整到哪 |
| `verification_status` | UNVERIFIED／PARTIAL／VERIFIED／FAILED／UNKNOWN／NOT_APPLICABLE | 有沒有測試或實測**證據**，涵蓋範圍寫在 `status_basis` |
| `deployment_status` | NOT_DEPLOYED／LAB_ONLY／DEPLOYED／UNKNOWN／NOT_APPLICABLE | 是否在預定環境實際運作 |
| `lifecycle_status` | PROPOSED／APPROVED／EXPERIMENTAL／CANDIDATE／ACTIVE／FROZEN／DEPRECATED／REMOVED／UNKNOWN | 在架構中的位置 |

子系統（`kind: subsystem`）可在前三欄寫 `ROLLUP`，由**現行**子元件推導（提案中的不計入）。

硬規則（`arch.py validate` 會擋）：
- 程式存在 ≠ VERIFIED：`VERIFIED`／`PARTIAL` 必須有 `TEST_RESULT` 證據與 `last_verified`。
- POC 通過 ≠ DEPLOYED：`DEPLOYED` 必須有 `DEPLOYMENT` 證據。
- `PROPOSED` 必須 NOT_STARTED／NOT_DEPLOYED；`APPROVED` 必須指向 `Status: APPROVED` 的 ADR（`approved_by`）。
- 任何 `UNKNOWN` 都要在 `known_limitations` 說明未知什麼。缺證據就寫 UNKNOWN，**不推測為現況**。
- 現行視圖（`state: CURRENT`）不得出現 PROPOSED／APPROVED 元件或非 CURRENT 依賴。

### 依賴（`dependencies[]`）

`source`、`target`、`type`、`flow_kind`（DATA／COMMAND／EVENT／FILE／CONTROL）、`flow`（流向內容）、`direction`（箭頭方向＝資料或指令流向）、`access`（READ／WRITE／READ_WRITE／EXECUTE／NONE）、`trust_boundary`、`evidence[]`、`status`（CURRENT／APPROVED／PROPOSED）。
**未實作的依賴（APPROVED／PROPOSED）一律畫虛線**，與運作中的實線分開。CURRENT 依賴必須有證據；APPROVED 依賴必須指向 APPROVED 的 ADR。

### 證據（`evidence[]`）

`REPO_COMMIT`、`FILE`、`TEST_RESULT`、`DEPLOYMENT`、`ADR`、`DISCOVERY_REPORT`、`REPORT_DOC`、`HUMAN_DECISION`。只記出處、日期、`basis`（DIRECT／REPORT）、`underlying_access`（SHAREABLE／LOCAL_ONLY），**不貼內容**。

### R&D Catalog（研發模組、共用能力、名詞）

研發模組與規劃中的共用底層能力也是元件（目前放在 `mini-rnd` 層、ID 以 `rnd.` 開頭），另外帶選填的 `catalog`：
`category`（MODULE／SHARED_CAPABILITY／LAB）、`name_en`、`abbr`、`name_zh`、`scope`（責任範圍）、`out_of_scope`、`maturity`、`verification_level`、`basis`（驗證依據）、`started`、`rounds[]`（各輪狀態、tag、commit）、`terms[]`（名詞 ID）、`verified_by[]`（驗證等級所依據的證據 ID）。上下游由 `dependencies[]` 推出，不另存。

兩個階梯**分開記錄，不合併成一個分數**：

| 欄位 | 值 | 意義 |
|---|---|---|
| `catalog.maturity` | PLANNED／IN_PROGRESS／PROTOTYPE／DEPLOYED | 做到哪裡 |
| `catalog.verification_level` | NOT_VERIFIED／SYNTHETIC_VERIFIED／HUMAN_VERIFIED／PRODUCTION_VERIFIED | 用什麼證明 |

硬規則（`arch.py validate`）：FROZEN 的研發原型不得標 DEPLOYED／PRODUCTION_VERIFIED；PROPOSED／APPROVED 只能標 PLANNED 或 IN_PROGRESS；PLANNED 不得有實作；PROTOTYPE 必須有實作且未部署；SYNTHETIC_VERIFIED 以上需要 PARTIAL／VERIFIED（TEST_RESULT）；驗證等級要在 `verified_by` 列出依據：SYNTHETIC_VERIFIED 以上至少一筆 TEST_RESULT，HUMAN_VERIFIED 另需一筆 DIRECT 的 HUMAN_DECISION（具名的人逐項確認輸出的紀錄），PRODUCTION_VERIFIED 需 DEPLOYED＋VERIFIED＋DEPLOYMENT 證據；`rnd.*` 元件必須有 catalog；輪次日期不得晚於 evidence_cutoff；縮寫不得重複。規則只擋「說多了」，不擋保守標示；它檢查宣稱有沒有指名可查的依據、依據的類型對不對，**依據的內容是否真的支持該等級，仍由審查者對照證據判斷**（例如一筆 HUMAN_DECISION 是不是逐項確認輸出的紀錄）。

`glossary[]`（`T.<id>`）：`term`、`abbr`、`zh`、`category`（CAPABILITY／METHOD／STATUS／METRIC／CONTRACT）、`definition`、`components[]`（已實作的元件）、`planned_in[]`（規劃承接、尚未實作的元件）、`related[]`。CAPABILITY 另帶 `maturity`／`verification_level`，以 `components` 中最低的一個為上限；PLANNED 的元件只能放 `planned_in`。名詞文字變更不算結構性變更；`catalog` 的成熟度、驗證等級、範圍、類別、輪次、驗證依據，以及能力名詞的等級與承接元件改變都算。

### 公開內容與本機位置

整個 repo 與網站都是公開的。公開的資料檔（`architecture.json`、`views.json`、`decisions/`、`history/`、`output/`）**不放本機路徑**：證據 `ref` 與元件 `source_path` 寫 `LOCAL_ONLY`，實際位置記在根目錄的 `.local-refs.json`（git-ignored、不在 allowlist、權限 600；`arch.py localref KEY PATH` 寫入、`arch.py localref KEY` 查詢）。模型文字含本機路徑 → `validate` 錯誤；產生的頁面含本機路徑 → `build` 失敗；推送的 commit 中 `decisions/`／`history/` 含本機路徑 → `publish-check` 擋下。ID 不改名；帶內部標記的舊 ID 只在頁面上顯示公開別名（`render.PUBLIC_ALIAS`），JSON 仍是原 ID。同仁姓名寫角色；尚未修補的安全弱點只寫項目與狀態（例：「SEC-1b OPEN（P0），細節不公開」）。工具文件（README、本檔、AGENTS.md、scripts/）可提到工具自己的安裝位置，不在此限。

### 其他

- `gaps[]`：Known Gaps（`GAP-NNN`、優先級、是否阻擋）。
- `trust_boundaries[]`：信任邊界登記（`crossing: true` 的邊在圖上畫粗線）。
- ADR 狀態：`APPROVED`（有人核准；APPROVED 需要明確核准來源（Approval-Source 指向 HUMAN_DECISION 證據），見 §5.2）、`RECORDED`（把既有文件的決定記下來，核准無法獨立驗證）、`PROPOSED`、`SUPERSEDED`。

## 3. 視圖

| 層 | 內容 |
|---|---|
| L0 | 整體：產品、Agent Runtime、Domain Intelligence、Mac mini R&D、基礎設施（現況＋目標） |
| L1 | Mac mini、Agent Harness／Runtime（含 AIR）、QA／MR、福寶 RAG、CDC、Field Report、產品與基礎設施 |
| L2 | Field Report Edit Journey、Push to Procore、QA Ticket Lifecycle、RAG Retrieval、Contract Review、Runtime Input Integration |
| L3 | 只在必要處：複驗決策、AIR 執行生命週期、報告修訂發行與失敗處理（含人工核准與失敗路徑） |
| CT | Current vs Target（只存在於目標的元件與依賴） |
| R&D | `rnd.html`（R&D Architecture：研發模組、整合實驗室、共用底層能力與上下游，含關聯圖 `L1.rnd-architecture`）、`maturity.html`（Capability Maturity：成熟度 × 驗證等級與判定規則）、`glossary.html`（Technology Glossary：中英名詞索引） |
| 首頁 | 兩個可切換的分頁：EDT、Agent Core。內容是有 `tab` 的 `type: "stack"` 視圖（`archlib/stack.py`）。`views.json` 只寫方塊對應哪些元件，狀態文字與顏色由 `architecture.json` 推導；`components: []`＝沒有實作，一律畫虛線；現況（CURRENT）視圖只能放在 `style: "gap"` 的區塊 |
| CHANGE | 最近一次版本差異（沒有前一版時顯示 Baseline） |

同一個元件在所有視圖用同一個 ID。節點下方三顆圓點＝實作／驗證／部署；右下角小字＝生命週期。完整圖例在 `output/index.html#legend` 與每張 SVG 的底部。

## 4. 指令

```sh
python3 scripts/arch.py validate      # Schema＋交叉參照＋狀態一致性＋洩漏掃描
python3 scripts/arch.py build         # 重生成 output/
python3 scripts/arch.py sync          # 完成點檢查點：鎖、驗證、必要時 release、生成、輸出 Delta
python3 scripts/arch.py status        # 只檢查，不寫檔；0＝已同步
python3 scripts/arch.py hash          # 最後一次 sync 的資料雜湊（先記下，給 --base 用）
python3 scripts/arch.py delta         # 與最近發行版的差異，或 ARCHITECTURE_UNCHANGED
python3 scripts/arch.py release --baseline | [--bump minor|patch|major] [--note "..."]
python3 scripts/arch.py selftest      # 在暫存副本上做一次合成狀態變更，驗證重生成、Delta、鎖
python3 scripts/arch.py check         # validate＋build＋可重現＋selftest
python3 scripts/arch.py bundle        # 依 bundle-allowlist.txt 產生可外傳的 dist/
python3 scripts/arch.py localref [KEY [PATH]]   # 本機位置（LOCAL_ONLY 的實際路徑）；檔案不進 git、不發布
```

## 5. Architecture Update Protocol（正本）

> 各 agent 的全域指令**只引用本節**，不複製。規則有改只改這裡。

### 5.1 什麼時候要同步（Trigger）

研發任務（Work Package、POC、部署、架構決策）結束時，只要發生下列任一項，就要做 Architecture Sync：

1. 新增、移除或重構系統元件。
2. API、資料契約或資料流改變。
3. 元件之間的依賴改變。
4. Runtime、部署或基礎設施改變。
5. 權限或信任邊界改變。
6. 架構決策，或重要的驗收狀態改變（例如通過驗收、驗證失敗）。
7. POC 完成、凍結（FROZEN）或淘汰（DEPRECATED）。
8. 元件職責改變，或 Candidate／Frozen／Deprecated 狀態改變。
9. **研發輪次結案**（Round／Sprint 收尾、凍結、驗收）：檢查 R&D Catalog 是否需要更新——新模組、成熟度或驗證等級改變、新的凍結 tag、上下游改變、新名詞。需要就照 §5.2 做 patch；任務指示說不發 Architecture 或要等核可時，回報 `ARCHITECTURE_SYNC_PENDING_APPROVAL`＋patch_id，不要自己發布。

**不需要同步**：一般問答、例行 QA、單純修正文字、沒有架構影響的 bug fix、只更新 commit 或測試數字（這類在下次同步時順帶刷新即可）。拿不準時：問「這件事會讓任何一張圖的方塊、箭頭、顏色或虛實線不同嗎？」不會就不用。

### 5.2 流程

**Before**
1. **先**記下 `python3 ~/architecture/scripts/arch.py hash`（＝你讀到的資料雜湊，之後給 `--base`），**再**讀與本次工作相關的元件與依賴（`architecture.json`，用元件 ID 搜尋）。
3. 只動本輪會影響的子系統；不修改無關元件。

**During** — 記下有意義的變更：元件增減、依賴、資料流、信任邊界、職責、執行環境、驗收狀態、Candidate／Frozen／Deprecated。

**After**（有觸發條件時）
1. 依**實際程式與執行證據**寫一個 patch 檔（JSON，放在你自己的工作目錄，不放進 `~/architecture`）。**不要直接編輯 `architecture.json`**：
   ```json
   {"patch_id": "<WP 名稱>-<日期>-<序號>", "note": "<Work Package 名稱>",
    "ops": [{"op": "set", "collection": "components", "id": "<元件 ID>", "fields": {"verification_status": "PARTIAL", "...": "..."}},
            {"op": "add", "collection": "evidence", "value": {"id": "EV-...", "...": "..."}},
            {"op": "add_decision", "file": "ADR-0006-xxx.md", "text": "# ...\nStatus: PROPOSED\n..."}]}
   ```
   `collection`：components／dependencies／evidence／gaps／trust_boundaries／views。只能 `set`、`add`、`add_decision`、`set_meta`、`set_decision`；移除用 `lifecycle_status`，不刪條目。`set` 的欄位值給 `null` ＝移除該**選填**欄位（例：`{"approved_by": null}`）；必填欄位給 `null` 會被 Schema 驗證擋下。狀態只能被證據推進（見 §2 硬規則）；保留原本的元件 ID。新的架構決策沒有人核准就寫 `PROPOSED`。
   證據 `ref`／元件 `source_path` 不寫本機路徑：寫 `LOCAL_ONLY`，並用 `arch.py localref <ID>.ref <路徑>` 記下實際位置（見 §2「公開內容與本機位置」）。
   證據日期晚於 `meta.evidence_cutoff` 會被驗證擋下；要記錄較新的證據，在同一個 patch 加 `{"op": "set_meta", "fields": {"evidence_cutoff": "YYYY-MM-DD"}}`（只接受這個鍵；必須是合法日期、不早於目前 cutoff、不晚於今天本機日期）。只推進 cutoff 不算結構性變更：不發新版本，輸出 `ARCHITECTURE_UNCHANGED  (evidence_cutoff 舊 -> 新)` 並重生成圖；與結構性變更同批時，Delta／CHANGELOG 會多一行 `Evidence cutoff: 舊 -> 新`。
   **改既有 ADR 的狀態**只能用 `{"op": "set_decision", "id": "ADR-0009", "fields": {"Status": "RECORDED", "Approver": "", "Approval-Source": ""}, "note": "<為什麼，必填一行>"}`：只改 header 的 `Status`／`Approver`／`Approval-Source`／`Scope`／`Superseded-By`（其他鍵拒絕；缺的行補在最後一行 header 後；空字串＝保留鍵、值留空），內文不動；檔尾 `## Status history` 追加 `- YYYY-MM-DD 舊 → 新：note`。ADR 狀態改變是結構性變更（發新版本，Delta／CHANGELOG 列 `Changed architecture decisions`）。
   **核准來源**：`Status: APPROVED` 的 ADR 必須有 `Approver` 與 `- Approval-Source: <EV-ID>[, <EV-ID>…] [說明]`，至少一個 ID 是 `architecture.json` 裡 `kind: HUMAN_DECISION` 的證據。`Date` ≥ 2026-12-17（`validate.py` 的 `APPROVAL_SOURCE_REQUIRED_FROM`）或經 `set_decision` 改成 APPROVED 的 ADR，缺來源＝錯誤；更早的 APPROVED ADR 只警告。
2. 執行：`python3 ~/architecture/scripts/arch.py apply --base <Before 記下的 hash> --patch <patch 檔>`。
   **整個讀取—修改—寫入都在同一把鎖內**：比對 `--base` 與目前資料（compare-and-swap）→ 在暫存副本套用 → 驗證 → 必要時發行新版本（快照＋Delta＋CHANGELOG）→ 重生成 HTML／SVG → 全部成功才逐檔原子換入，並印出 Architecture Delta。任何一步失敗，正式目錄不變。
3. 成功後 `git -C ~/architecture add -A && git -C ~/architecture commit -m "<WP>: <摘要>"`。commit 會自動推到 GitHub、由 Vercel 發布（Duck 授權，見 §7）；push 前 `pre-push` 會擋下不合格的 commit。
4. 把 Delta 的重點附在任務回報裡。

`sync` 只用在單一寫入者的情況：重生成圖、或完成一次中斷的 `apply`（`status` 會提示）。

### 5.3 回報字串（固定四種，不得自創）

| 情況 | 輸出 |
|---|---|
| 沒有架構變化 | `ARCHITECTURE_UNCHANGED`（不產生新版本、不改圖） |
| 有變化且同步成功 | Architecture Delta（見 §6） |
| 驗證失敗、鎖被占用、`--base` 不符、渲染失敗、架構根目錄設定錯誤、任何錯誤 | `ARCHITECTURE_SYNC_FAILED` ＋原因。**不得假裝已同步**；在任務回報中列為未完成項目 |
| patch 已備好且在 scratch 驗證通過，但依負責人指示刻意暫不發布（等核可） | `ARCHITECTURE_SYNC_PENDING_APPROVAL` ＋ patch_id 與等待的核可。不是失敗，也**不得當成已同步**；在任務回報中列為待核可項目 |

同一個 `patch_id` 內容相同時重送 → `ARCHITECTURE_UNCHANGED (duplicate)`；內容不同 → 失敗。patch 套上去沒有任何差異 → `ARCHITECTURE_UNCHANGED`，不產生版本。

### 5.4 多個 agent 同時更新

- `apply`／`sync` 以 `.arch.lock` 互斥：鎖目錄連同 owner 檔一次以 rename 原子出現；持有者行程已不存在或滿 15 分鐘才會被接管（接管本身也是 rename，只有一個人成功）；只有持有者會移除它。
- `apply` 回 `stale base`＝在你讀完之後別的 agent 已套用變更：**重新取 hash、重新讀 architecture.json、在最新內容上重做 patch（新的 `patch_id`），再 apply**。不得硬覆蓋、不得刪鎖。
- 有人直接改了 `architecture.json` 而沒有同步時，`apply` 一律拒絕（不會把別人的半成品一起發行）；先查明是誰的，確定合法才用 `sync` 收尾。
- 中斷（行程被殺）：資料檔一定完整；留下 `.arch-txn` 時 `status` 會回 `ARCHITECTURE_SYNC_PENDING`，`apply` 會拒絕，直到有人 `sync` 收尾。
- 驗收：`python3 tests/acceptance.py`（全部在一次性副本上；兩個／六個行程同時寫、過期 base、重送、no-op、中斷寫入、渲染失敗、根目錄 fail-closed、跨 Python 版本、發布閘門；最後確認正式目錄與全域設定沒被碰）。

### 5.5 與測試、安全閘門的關係

架構同步是 Definition of Done 的一部分，**不取代也不放寬**既有測試與安全閘門。同步失敗不得拿來阻擋已通過閘門的部署，但必須如實回報。

### 5.6 接入點（各 agent 怎麼被帶進這套流程）

規則只在本節與 §5.1–5.5；下列入口**只放引用與觸發條件**，不複製規則。要改規則只改這份。

| Agent | 全域規範入口（實際載入） | 補強 |
|---|---|---|
| Claude Code | `~/.claude/CLAUDE.md` 的「架構同步」一節 | `~/.claude/settings.json` 的 `Stop` hook → `scripts/arch-hook.py`：資料改了但還沒 sync 時擋一次並提醒；`stop_hook_active` 時不再擋，避免迴圈；另一個 agent 正在 sync（鎖）時不吭聲 |
| Codex | `~/.codex/AGENTS.md`（symlink 指向上面同一個檔，所以內容與 Claude Code 完全一致） | **沒有裝 hook**：`~/.codex` 也被無人值守的 MR 審查／判官使用，Stop hook 擋下它們的輪次會改變自動化行為；Codex 靠全域規範 |
| Hermes（default profile） | `~/.hermes/SOUL.md` 末段三行＋skill `architecture-sync`（只是指標） | work profile（1GO）刻意不動 |

- 「這次工作有沒有觸發」是判斷題，無法由程式判定；程式能強制的只有「資料改了就必須 sync」（Stop hook）與「sync 不成功不得宣稱已同步」。
- **測試一律用副本，設定錯誤就失敗（fail closed）**：`arch.py`／`arch-hook.py` 依序看 `--root`、從目前目錄往上找到的 `.arch-home` 標記檔（內容是副本路徑）、`ARCH_HOME`；任何一個有給但無效、或彼此不一致 → 直接失敗（exit 3），**不會退回 `~/architecture`**。都沒給時才用腳本所在的目錄。`arch.py where` 印出實際會動的目錄。Hermes 的 terminal 不傳環境變數，所以 Hermes 測試要在含 `.arch-home` 的工作目錄裡跑（不要再拿真實目錄測）。
- 實測（12/14，任務 prompt 完全不提架構）：Claude Code、Codex、Hermes 各跑「新增本機服務」（有架構變更）與「改 README 錯字」（無變更）。前者三者都自行讀 §5、更新 architecture.json、跑 `sync` 並在回報附 Delta；後者都沒有動資料（Claude Code、Codex 回報 `ARCHITECTURE_UNCHANGED`；Hermes 第一次只說「不需要同步」，SOUL.md 改成「一律回報三種字串之一」後重跑通過）。Stop hook 對抗測試：prompt 明令不准跑 arch.py，hook 仍擋了一次，agent 如實回報 `ARCHITECTURE_SYNC_PENDING`，沒有假裝同步。
- 第一版 `--base` 拿「目前內容」比對，agent 一改檔就必然不符（三個 agent 都踩到）；已改成比對「最後一次 sync 的狀態」。
- 不新增排程、服務或 orchestrator；hook 只在 agent 回合結束時被動執行一次（毫秒級）。

## 6. Architecture Delta（每次有變更時附上）

只列非空的區塊：Added／Removed／Changed components、Status transitions、Added／Removed／Changed dependencies、Trust boundary changes、New architecture decisions、Unresolved blockers、Affected views，以及生成位置（`output/index.html`）。只在有實際變更時才有 Before／After（Change View）；不重新輸出整份系統報告。

## 7. 治理

- **不放**：密碼、token、金鑰、客戶原始資料、住戶個資、金額、廠商報價、私有合約內容、未核准跨公司分享的資料。證據條目只記出處。
- 公開資料檔不放本機路徑、同仁姓名（寫角色）與未修補弱點的細節（見 §2「公開內容與本機位置」）。
- `validate` 內建洩漏掃描（金鑰樣式、email、內網 IP、Slack ID、錯誤的公司名寫法）；另可在**本機**放 `~/.config/architecture/denylist.txt`（每行一個受限詞，例如案名、合約代碼）——這個檔案不在 repo 內。
- **對外發布（Duck 2026-12-14 授權）**：本 repo 的 commit 由 `post-commit` 自動推到 GitHub，Vercel 從 `output/` 發布 https://eagleai-living-architecture.vercel.app/ 。不需要逐次人工核准，但每個被推送的 commit 都要通過 `pre-push` 的 `arch.py publish-check`：
  - git 裡的每個檔都要列在 `bundle-allowlist.txt`（可發布資料 allowlist）；
  - 每個文字檔過洩漏掃描（含本機 denylist）；
  - 資料通過 `validate`，且 `output/manifest.json` 的 `model_hash` 等於該 commit 的資料雜湊（網站上的圖一定由同一版資料生成）。
  不合格 → 不推送，記在 `.git/auto-push.log`。內部證據與受限原稿只留在本機：證據條目只記出處，不放內容。
- `arch.py bundle` 用同一份 allowlist 產生離線交付包。
- 資料分級標在證據的 `underlying_access`：`LOCAL_ONLY` 的原始資料只留在 Mac mini。
- 不修改任何產品、QA、福寶、AIR、CDC；本目錄只讀它們的狀態。

## 8. 已知限制（工具本身）

- 自動版面是分層網格＋正交走線；邊很多時（L0）仍會有長線，靠編號與表格閱讀。版面順序在 `views.json` 調整。
- `verification_status` 的「涵蓋範圍」只在 `status_basis` 文字，工具不檢查其內容。
- 「Last verified」多數是引用 12/13–12/14 報告（basis=REPORT）；只有標 DIRECT 的是本輪親自查的。
- 沒有排程、沒有服務：同步靠工作流程的完成點呼叫（見各 agent 的全域指令與 §5）。
