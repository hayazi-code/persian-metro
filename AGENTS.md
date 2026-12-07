# Metro NYC Persian — development handoff

## Working protocol
Read this file and the current source before editing. Treat repository HEAD as authoritative, not old chat summaries. For each request inspect the relevant code, make a minimal coherent change, preserve unrelated work, run feasible checks, commit, and report commit SHA and deployment/test status separately. Update this handoff when decisions, blockers, or architecture change. Never claim browser verification without performing it. Use a fresh conversation whenever convenient.

## Product and design standards
- Alternate-reality Persian-native NYC subway map; preserve established SVG cartography.
- All passenger-facing text, route badges, numerals, controls, errors and announcements in Persian; no Latin fallback. Use natural contemporary Iranian transit terminology, RTL, Estedad and selective Nastaliq. Center route glyphs; preserve route colors and legibility.
- Use دانشگاه rather than کالج for college station names. Preserve previously approved names.
- Desktop Chrome, iPad, iPhone Safari and standalone home-screen modes; responsive layout, safe areas, true map-only fullscreen, pinch zoom, progressive label density.
- Do not expose keys or fake live times.

## Current state (2026-12-07)
- Production: https://hayazi-code.github.io/persian-metro/
- Source: index.html currently contains UI, station metadata and live board logic; inspect current HEAD before editing.
- Masthead spacing commit e4433ff7d48f37c35bc60f52744ab0a4fd3ed636 increased title/subtitle gap; deployed visual not yet verified.
- Live board is not complete. Direct browser requests to eight MTA GTFS-RT feeds have failed in user testing; CORS is a hypothesis, not confirmed. Current implementation binds only pre-verified Brooklyn IDs; other groups deliberately show no prediction rather than wrong predictions.

## Prioritized backlog
1. Diagnose actual feed HTTP/CORS/decoding errors; if necessary deploy a narrowly scoped proxy with caching, freshness checks and explicit errors. Do not assume proxy is deployed.
2. Map all clickable station groups to verified official GTFS stop IDs, including multi-line complexes; test all boroughs and Staten Island. Distinguish no predictions from connectivity failure.
3. Verify real arrival/departure predictions and Persian route/destination labels on production; test mobile/tablet/desktop, stale data, outages, and refresh.
4. Verify masthead spacing and safe areas in production; maintain adaptive labels and route badge QA.
5. Incrementally split monolithic source into maintainable modules where safe; add automated checks for mappings, localization and feed parser.

## Definition of done
A commit alone is not deployment verification. Report what changed, what was tested, what remains unverified, and any new blockers. Never overwrite unrelated changes. Keep this handoff concise and current.
