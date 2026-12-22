# ADR-0005: Architecture Sync 納入全域工程流程
- Status: APPROVED
- Date: 2026-12-14
- Approver: Duck
- Evidence: EV-REQ-1214B, EV-AGENT-SYNC-TESTS
- Affects: mini.living-architecture, agent.claude-code, agent.codex-cli, agent.hermes

## Context
架構文件只有在每次研發任務結束時同步才會是「活的」。不能要求每個 prompt 都附加指令，也不能只靠 agent 記憶。

## Decision
- 規則正本只有一份：`ARCHITECTURE.md` §5。各 agent 的全域指令只放引用與觸發條件。
- 入口（實際載入處）：Claude Code 與 Codex 共用 `Claude 設定目錄的 CLAUDE.md`（`Codex 設定目錄的 AGENTS.md` 是 symlink）；Hermes default profile 用 `Hermes 設定目錄的 SOUL.md` 末段＋skill `architecture-sync`；work profile（1GO）不動。
- 可由程式強制的部分接進完成點：Claude Code 的 `Stop` hook 在「資料改了但沒 sync」時擋一次；`arch.py sync` 以鎖與 `--base` 避免多個 agent 互相覆蓋。「這次工作有沒有觸發」是判斷題，靠全域規範。
- Codex 不裝 Stop hook（`Codex 設定目錄` 同時被無人值守的 MR 審查與判官使用）。
- 不新增排程、服務或 orchestrator；不修改產品、已凍結的 AIR／CDC。

## Consequences
- 每次工程任務的最終回報多一行：Delta／`ARCHITECTURE_UNCHANGED`／`ARCHITECTURE_SYNC_FAILED`。
- Hermes 的 terminal 工具不傳環境變數，所以 `ARCH_HOME` 對它無效（固定用 `本 repo`）；驗證 Hermes 要在真實目錄上做並用 git 還原。
