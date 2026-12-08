# Metro NYC Persian — agent instructions

## Start every task
- Read STATUS.md and relevant sections of docs/PRODUCT.md and docs/WORKFLOW.md. Inspect current source and relevant GitHub issues/PRs; repository HEAD is authoritative over old chat or archives.
- Use a fresh conversation or Codex task whenever convenient. One cohesive change at a time. Preserve unrelated work, use small branches and targeted patches; never overwrite concurrent changes.
- Treat the user's latest explicit direction as overriding older preferences. Update active policy when accepted decisions change; don't append chronological chat logs here.

## Project guardrails
- Immersive Persian-native NYC subway map, not a journey planner. Preserve established SVG geometry, route colors and Persian localization; no Latin passenger-facing fallback.
- Correct individual route emphasis (other tracks dimmed, not hidden), real station dot anchoring, four predictions max per selected direction, honest live data and responsive RTL UI. See docs/PRODUCT.md for detailed requirements.
- No secrets, invented predictions or unsupported claims of precise location or route coverage.

## Definition of done
- Inspect affected source, test feasible behavior, report commit/PR SHA, test results, deployment status and unresolved limitations separately.
- Add regression tests for recurring bugs; don't claim browser or deployment verification without performing it.
- After local tests pass and remote CI has been initiated, conclude the task and report remote checks as pending. Do not repeatedly poll GitHub Actions or use sleep commands while waiting; review remote results in the next relevant development session or before a later deployment.
- Use GitHub Issues as the execution backlog. Update STATUS.md in place for material changes; put detailed evidence in issue/PR and chronological history in Git. Do not treat archived handoffs as active instructions.
- Substantial changes need review before production merge; docs-only or explicitly authorized low-risk changes may be merged if safe.

Links: [issues](https://github.com/hayazi-code/persian-metro/issues) · [live map](https://hayazi-code.github.io/persian-metro/) · [historical archive](docs/archive/handoff-2026-12-07.md).
