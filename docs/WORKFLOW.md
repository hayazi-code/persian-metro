# Development and release workflow

## Start
Use a fresh ChatGPT or Codex session per issue or cohesive change. Read AGENTS.md and STATUS.md; inspect the relevant source and latest issue/PR evidence. Treat current repository HEAD and newest explicit user decisions as authoritative. The ChatGPT Space is a human-facing dashboard, not a competing technical source of truth.

## Work
Create or reuse an issue for substantial changes. Include screenshot/device, actual vs expected, acceptance criteria, and priority. P0: correctness/regression; P1: important coverage/reliability; P2: polish/maintenance. Short-lived branches for substantive or risky changes; one issue per PR when practical. Read current HEAD, avoid overlapping edits, keep changes minimal, do not force push. Documentation-only/clearly authorized low-risk patches may be merged without a separate approval; do not autonomously merge substantial changes without user approval.

## Verify
Run feasible static checks and automated tests, once available. For visual edits use real browser tests at desktop, phone and tablet sizes, plus physical iOS testing where possible. Record explicit test evidence, failures, and untested cases. Add a regression check per recurring bug. Mock live feeds for deterministic tests; separately check real production freshness. Never claim that commit, syntax check, or publication means visual acceptance.

## Release and handoff
Review diff; preserve unrelated files. Use preview before major release when available; staging is not established yet. Verify deployment revision, assets and actual behavior independently; record commit/PR, test status and deployment status separately. Keep production rollback possible via revert, not force-push. Update STATUS.md only for current material facts, issue/PR for detailed evidence, product standards for new accepted decisions. Git history and archived notes retain chronology; never append full conversation transcripts to AGENTS.md. Do not create duplicate issues or competing backlogs.

## Maintenance
Weekly audit (existing Monday 8am schedule): inspect latest source, issues, tests, deployment evidence; identify regressions and propose prioritized issues. No substantial autonomous production merges. CI and daily checks are proposed, not yet enabled. Keep changes auditable and use issue links in chat/Space.
