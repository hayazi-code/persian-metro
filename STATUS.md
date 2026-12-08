# Current project status

Snapshot: 2026-12-07; based on the prior handoff at source commit 28eab2f2be87461c1e6bce6ee36f420ad2cb5574. Reconcile with current HEAD before editing. Update this file by replacing stale facts, not appending session diaries.

Production: https://hayazi-code.github.io/persian-metro/
Backlog: https://github.com/hayazi-code/persian-metro/issues

## Current functionality and uncertainty
- Line-first menu (خطوط مترو), 24 menu entries, station list and reverse order; no separate station search, guide, route planner or print/export UI. Optional cartographic legend hidden by default. Keep map station labels and unambiguous dots clickable.
- Route focus: selected service full opacity, remaining original tracks visible at 34%, unrelated markers/labels at 58%; separate transfer layer (historically 60% for relevant links, 20% others). Keep geography. Exact individual path mappings reported for 1, 7, G, L, E, Q, N, R, W, F, B, D, M. Remaining families have explicitly disclosed color-family fallbacks; this is technical debt, not desired behavior. Latest F/B repair recorded at 8034a14aa84b3e0434f305db8a91a7b0b6a69e0b; browser verification pending.
- Station catalog and dot crosswalk: 750 entries across 24 route sequences, 495 distinct GTFS IDs reportedly have crosswalk entries following missing-anchor repair. Many associations are heuristic, not independently validated. Ring around real SVG station glyph only; uncertain candidate may be dashed, never ring label text. Selected GTFS ID must be preserved for arrivals.
- Live board: north/south direction control, at most four upcoming trains in selected direction; unknown direction option when relevant. User screenshot showed predictions at Flatbush Ave; network-wide accuracy, feed health, freshness and deployment unverified. Direct feed failure previously observed; CORS not established. Optional restricted Worker exists but deployment not confirmed.
- Full-width phone line/station panel with isolated map layers, compact masthead, expandable route caveats and attribution: implemented on the mobile-panel branch (#11); browser and physical-device verification pending.
- Five themes, automatic zoom-dependent label density, no decorative masthead illustrations or floating zoom hints. Opt-in client-side location is schematic nearest-station anchoring using limited Brooklyn pilot coordinates; not calibrated citywide GPS.
- Source checks reported for recent patches, but end-to-end browser/device tests and production verification are not established. Do not equate syntax checks with visual correctness.

- Phone interface polish (issue #14): removed the manual density setting in favor of automatic zoom-dependent label detail, removed redundant map status footer and all view-label references, extended phone map to bottom safe area with inset-aware controls, and increased portrait masthead clearance and raised the Nastaliq title by 7 CSS px for optical alignment. Source checks and JS parsing passed; WebKit regression added but not executed; physical device and deployment unverified.

- Full-screen phone canvas: replaced the pale fallback background with theme-matched root/body/viewport and browser chrome colors; added an opaque top safe-area surface, a contrasting exit control, installed-app CSS fullscreen, and viewport resize handling. Source commit 72982f58ae59a0b39786658f9456979e91c05ec1; inline JS parse passed. WebKit regression expanded at af3e859b27b854e3faf9fd0dd33736c0ce620978; browser/physical iOS and deployment verification pending.

## Next actions
1. #1 browser regression tests / CI; #2 route geometry audit and generalized fixes.
2. #3 station crosswalk audit; #4 live data verification.
3. #5 preview/release verification; #6 language and incremental maintainability.
Track execution and evidence in issues/PRs. Route focus repair under review for all 24 menu services: exact source paths and shared-section overlays replace color-family fallback; browser and visual geometry verification pending (issue #2). Keep this status summary concise. Historical notes: docs/archive/handoff-2026-12-07.md.
