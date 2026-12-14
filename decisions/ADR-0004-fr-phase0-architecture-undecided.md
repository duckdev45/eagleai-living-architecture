# ADR-0004: FR Phase 0 架構方案（待決）
- Status: PROPOSED
- Date: 2026-12-14
- Approver:
- Evidence: EV-FR-DISC-OPTIONS, EV-FR-DISC-OPENQ, EV-HANDOVER
- Affects: target.fr-procore-adapter, target.fr-revision-guard, target.fr-canonical-renderer

## Context
Discovery 比較了三個方案但依指示沒有選型：A 直接整合 FR Web／PMS、B 獨立 Runner POC、C 純檔案資產＋既有 TS runtime。

## Decision
尚未決定。此 ADR 只是占位，讓 Target 圖中的提案元件有可追溯的出處；在外部 architecture review 做出決定、有人核准之前，所有 target.* 元件維持 PROPOSED，不得標為已核准。

## Open questions（P0）
編輯語意、修訂版並發與 idempotency 的位置、renderer 正本、Procore 存取、Push 的單位（見 OPEN-QUESTIONS.md）。
