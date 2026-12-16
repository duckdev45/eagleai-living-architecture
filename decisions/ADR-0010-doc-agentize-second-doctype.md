# ADR-0010: Doc Agentize——以第二種文件驗證共用層，再決定是否抽出服務
- Status: PROPOSED
- Date: 2026-12-16
- Approver:
- Evidence: EV-DUCK-1216-HANDOFF, EV-ADR-0009
- Affects: target.product-agent-runtime

## Context
FR Agent Core 只在一種文件（Field Report）上驗證過。ADR-0006 留下「Phase 1 才考慮抽成 eagle-agent-service」，但沒有可檢查的條件。

## Decision（提案）
- 順序：FR Web Phase 0 → Field Report（第一棒，目標 12/24）→ Pay App PoC（第二棒，目標 1/08）。
- 用第二個 docType 驗證哪些可以共用：Context、Runtime、Approval lifecycle、UI parts、Evaluation harness；工具、資料模型與業務規則預期維持各自的 domain。
- 兩種文件都實際整合之後，才評估是否抽出 eagle-agent-service。
- 日期是規劃目標；Phase 0 是否包含 Agent 依 Natt 的 D-N5 決定。

## Not assumed
共用比例（例如 70–80%）沒有證據，不得當作規劃前提；第二種文件的結果才是證據。
