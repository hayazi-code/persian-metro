# Metro NYC Persian — agent instructions

## Start every task
- Read STATUS.md and relevant sections of docs/PRODUCT.md and docs/WORKFLOW.md. Inspect current source and relevant GitHub issues/PRs; repository HEAD is authoritative over old chat or archives.
- Use a fresh conversation or Codex task whenever convenient. One cohesive change at a time. Preserve unrelated work, use small branches and targeted patches; never overwrite concurrent changes.
- Treat the user's latest explicit direction as overriding older preferences. Update active policy when accepted decisions change; don't append chronological chat logs here.

## Project guardrails
- Immersive Persian-native NYC subway map, not a journey planner. Preserve established SVG geometry, route colors and Persian localization; no Latin passenger-facing fallback.
- Correct individual route emphasis (other tracks dimmed, not hidden), real station dot anchoring, four predictions max per selected direction, honest live data and responsive RTL UI. See docs/PRODUCT.md for detailed requirements.
- No secrets, invented predictions or unsupported claims of precise location or route coverage.

## Discrete task execution
- Treat every development request as a finite, self-contained task with a clearly defined endpoint. Work on one task at a time.
- Identify the objective, scope and completion criteria before implementation. Do not independently begin subsequent tasks.
- Do not interpret a feature request as authorization to improve unrelated parts of the application. Record unrelated discoveries in the backlog rather than immediately investigating or fixing them.
- Break large requests into independently executable tasks. For complex requests, present the proposed task breakdown before undertaking extensive implementation.
- Avoid open-ended research, repeated verification cycles and speculative improvements. If a task becomes substantially more complicated than anticipated, report the blocker and stop before materially expanding its scope.
- Once the completion criteria are satisfied, conclude the task.

## Task completion report
At the end of each task, provide only:

1. What changed.
2. What was tested.
3. Whether the task is complete.
4. Git and deployment status.
5. Any unresolved blockers.

Do not automatically proceed to the next task; await the user's next instruction.

## Definition of done
- Inspect affected source, test feasible behavior, report commit/PR SHA, test results, deployment status and unresolved limitations separately.
- Add regression tests for recurring bugs; don't claim browser or deployment verification without performing it.
- After local tests pass and remote CI has been initiated, conclude the task and report remote checks as pending. Do not repeatedly poll GitHub Actions or use sleep commands while waiting; review remote results in the next relevant development session or before a later deployment.
- Use GitHub Issues as the execution backlog. Update STATUS.md in place for material changes; put detailed evidence in issue/PR and chronological history in Git. Do not treat archived handoffs as active instructions.
- Substantial changes need review before production merge; docs-only or explicitly authorized low-risk changes may be merged if safe.

Links: [issues](https://github.com/hayazi-code/persian-metro/issues) · [live map](https://hayazi-code.github.io/persian-metro/) · [historical archive](docs/archive/handoff-2026-12-07.md).
