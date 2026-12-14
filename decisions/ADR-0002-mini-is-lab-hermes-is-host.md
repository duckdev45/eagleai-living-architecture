# ADR-0002: Mini 是內部 Lab，Hermes 是宿主
- Status: RECORDED
- Date: 2026-12-13
- Approver:
- Evidence: EV-ARCH-MD, EV-HANDOVER, EV-DUCK-1212
- Affects: agent.hermes, target.product-agent-runtime, mini.hermes-scheduler

## Context
Mini 上有 QA、MR 審查、Agent POC、Evals、福寶與資料服務。團隊對 Hermes 當正式 B2B runtime 有多租戶、RBAC、維運疑慮。

## Decision（記錄既有文件中的決定，非本輪新核准）
- Mini 是內部 Lab，不是對外產品的執行環境；正式產品 runtime／SDK 尚未決定（PENDING）。
- Hermes 主要是宿主（L3：排程、webhook、Slack、憑證、skills）；邏輯在工作域目錄（L1），模型從 L2 CLI 進來（claude／codex）。
- 邊界規則 B1–B6（見 ~/ARCHITECTURE.md §4）。

## Status note
RECORDED：決定出現在 ~/ARCHITECTURE.md 與 12/12 交接文件；無法獨立驗證當時的核准紀錄。要讓依賴它的目標元件標為已核准，需 Duck 把此 ADR 改成 APPROVED。
