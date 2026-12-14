# ADR-0001: Architecture as Code
- Status: APPROVED
- Date: 2026-12-14
- Approver: Duck
- Evidence: EV-REQ-1214
- Affects: mini.living-architecture

## Context
Mac mini 的架構散在 ~/ARCHITECTURE.md、Desktop 的 HTML 報告、各工作域 README 與 Discovery 報告。每次盤點都要重畫，圖與現況很快分歧。

## Decision
- 架構的正本是 `~/architecture/architecture.json`（元件、依賴、證據、缺口）與 `views.json`（視圖版面）。
- 所有 HTML／SVG 由 `scripts/arch.py` 從這兩個檔案生成；不手繪、不在圖裡硬編碼狀態。
- 實作、驗證、部署、生命週期四種狀態分開記錄；顏色由四種狀態推導。
- 只用 JSON、JSON Schema、Markdown、Python 標準函式庫與靜態 HTML／SVG；不新增資料庫、服務、排程或 agent framework；不依賴 Hermes。
- 有結構性變更才產生新版本與 Delta；沒有就回報 ARCHITECTURE_UNCHANGED。

## Consequences
- 沿用概念：architecture-diagram skill 的深色配色與圖例慣例。沒有沿用 archify JSON（逐圖手動座標，無共用元件模型）與 dashboard seed（盤點列，無依賴）。
- 之後每個 Work Package 結束時要跑 `arch.py sync`；規則見 ARCHITECTURE.md。
