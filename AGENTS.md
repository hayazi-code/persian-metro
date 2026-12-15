# Metro NYC Persian — agent instructions

## Start every task
- Read STATUS.md and relevant sections of docs/PRODUCT.md and docs/WORKFLOW.md. Inspect current source and relevant GitHub issues/PRs; repository HEAD is authoritative over old chat or archives.
- Preserve unrelated work, use small branches and targeted patches; never overwrite concurrent changes. Treat the user's latest explicit direction as overriding older preferences.

## Project guardrails
- Immersive Persian-native NYC subway map, not a journey planner. Preserve established SVG geometry, route colors and Persian localization; no Latin passenger-facing fallback.
- Correct individual route emphasis (other tracks dimmed, not hidden), real station dot anchoring, four predictions max per selected direction, honest live data and responsive RTL UI. See docs/PRODUCT.md.
- No secrets, invented predictions or unsupported claims of precise location or route coverage.

## Autonomous milestone execution
- The product owner authorizes independent work toward the v1.0 production-readiness milestone: live arrival coverage and freshness, browser/device QA, regression repairs, preview/release/rollback infrastructure, Persian consistency, accessibility, performance, and attribution/license review. Prepare a release candidate for owner acceptance; do not independently declare or launch v1.0.
- Within an authorized sprint, select the highest-priority actionable issue, define a finite acceptance test, inspect evidence, implement minimally, test, and proceed to the next eligible issue without requiring a new owner prompt. Respect sprint limits; stop if the milestone is reached, authorization expires, or a blocking decision is required.
- Use GitHub issues and PRs as persistent handoff state. Review existing Codex branches/PRs first; do not duplicate their work. Use the lightest capable tool for small changes, reserve Codex for complex implementation and full local browser testing when available. Do not claim to launch Codex if the interface cannot do so.
- Independently merge low-risk, narrowly scoped, reviewed maintenance fixes when relevant checks pass, the branch is reconciled with current main, and rollback is straightforward. Verify deployment separately. No merge of failed/pending required checks; never force push, bypass branch protection, expose credentials, create paid infrastructure, make substantial architecture/product/design changes, or launch the final release without owner approval.
- Physical iPhone/iPad testing requires actual device evidence; emulation is separate. If a blocked task cannot advance, record it and choose another independent task. Do not repeatedly poll CI in one run or spend credits on redundant work.
- Keep unrelated feature ideas in the backlog. No multilingual expansion, redesign or new feature development during v1.0 hardening unless explicitly authorized.

## Accomplishment reports
- Report meaningful completed work, verification results, merges/deployments, or actionable blockers. Include what changed, what was tested, Git/PR/commit and deployment status, limitations, and the next priority.
- Suppress routine no-change status updates when supported; do not claim tests, deployments, or coverage without evidence.
- At the end of the authorized sprint, consolidate progress and remaining release gates for the owner's review.

## Definition of done
- Add regression tests for recurring bugs; distinguish source, local, remote CI, real-feed and deployment evidence.
- Update STATUS.md in place for material changes; put detailed evidence in issue/PR and chronological history in Git. Do not treat archived handoffs as active instructions.
- Substantial changes need owner review before production merge. No independently starting work beyond the authorized milestone.

Links: [issues](https://github.com/hayazi-code/persian-metro/issues) · [live map](https://hayazi-code.github.io/persian-metro/) · [historical archive](docs/archive/handoff-2026-12-07.md).
