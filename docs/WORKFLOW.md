# Development and release workflow

## Start
Read AGENTS.md and STATUS.md; inspect current source and latest issue/PR evidence. Repository HEAD and newest explicit user decisions are authoritative. The ChatGPT Space is a human-facing dashboard, not a competing technical source of truth.

## Work
Within an authorized milestone sprint, independently select the next actionable issue and execute finite, cohesive tasks. P0: correctness/regression; P1: important coverage/reliability; P2: polish/maintenance. Reuse existing issues and Codex PRs. Use short-lived branches for substantive changes, keep changes minimal, avoid overlapping edits, and do not force push. Use Codex for complex work when available; use lightweight tools for small patches and review.

## Verify
Run feasible static and automated tests. For visual edits use real browser tests at desktop, phone and tablet sizes, plus physical iOS testing where possible. Record explicit evidence and untested cases. Add regression checks for recurring bugs. Mock live feeds for deterministic tests; separately verify real production freshness. Never equate publication with visual acceptance. Do not repeatedly poll pending CI during a single iteration.

## Release and handoff
Review diffs and preserve unrelated files. During an authorized sprint, independently merge low-risk reviewed maintenance fixes only after applicable checks pass, reconciling with current main. Verify deployment revision, assets and behavior separately. Preserve rollback via revert, not force-push. Substantial architecture/design changes, risky deployments and final v1.0 launch require owner acceptance. Establish staging before major release; do not create paid infrastructure or expose secrets. Record evidence in issues/PRs and current material facts in STATUS.md; no competing backlog.

## Maintenance
Continue the existing weekly audit. A bounded autonomous hardening sprint may advance the v1.0 backlog across independent tasks without new owner prompts, within the scope of AGENTS.md. Report meaningful accomplishments, merges, tests, and blockers; consolidate remaining gates at sprint end. Do not claim actual physical-device or live-feed testing unless performed. Stop on expiry, milestone completion or decisions outside authorization.
