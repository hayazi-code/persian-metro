# Current project status

Snapshot: 2026-12-09; repository HEAD is authoritative. Update this file by replacing stale facts, not appending session diaries.

Production: https://hayazi-code.github.io/persian-metro/
Backlog: https://github.com/hayazi-code/persian-metro/issues

## Current functionality and uncertainty
- Interactive startup requests the map SVG once and mounts the parsed document without cloning it. The static map remains available without JavaScript or after an interactive load failure. Pan and zoom apply the latest view and update the station ring and labels on the same animation frame.
- Line-first menu (خطوط مترو), 24 individual roundels grouped into 11 route-color families without redundant text, station list and reverse order; no separate station search, guide, route planner or print/export UI. Optional cartographic legend is hidden by default. Keep map station labels and unambiguous dots clickable.
- Route focus: selected service is full opacity; remaining original tracks stay visible at 34%, unrelated markers/labels at 58%. All 24 menu services now use explicit individual path memberships; no color-family fallback remains. The 4/5/6 shared green branches were visually reviewed on desktop. Usual map-era service is represented; temporary reroutes and peak-only variants are not inferred.
- Station catalog and dot crosswalk: 755 entries across 24 route sequences and 495 distinct GTFS parents checked against the official MTA inventory and static feed. 284 parents have confirmed SVG glyphs, including all catalog stations on Lines 4, 5, 6 and 7. The remaining 211 retain provisional candidates. See [station audit](docs/STATION-AUDIT.md) for the evidence and unresolved records.
- Live board: north/south direction control, at most four upcoming trains in a selected direction, and an unknown-direction option when relevant. Adjacent-station navigation adds RTL swipe, horizontal wheel, keyboard and previous/next controls using the station catalog; ambiguous transfer stations require a route selection, and separate shuttle/branch segments do not wrap. PR #32 passed pre-merge browser QA and merged at 7f1fa40; user confirmed swipe gestures on iPhone but requested synchronized map selection. Follow-up preserves provisional dashed rings and map focus, verifies three Grand Concourse/Lexington Avenue station parents (415, 416, 621), and removes disruptive cartographic warning toasts during ordinary paging. A truly missing association has a quiet inline note. Combined QA for the updated patch pending. Production feed coverage, freshness, CORS behavior and Worker deployment remain unverified.
- Full-width phone line/station panel, automatic label detail with stable zoom bands and clearance for station dots, route symbols and airport pictograms, five themes, safe-area/fullscreen behavior and opt-in schematic location are implemented. Combined browser QA run #45 passed 18/20 tests; iPhone minimum station-label count now passes, but iPhone/iPad collision checks fail. Small-dot reservation and overview halo clearance correction with detailed SVG diagnostics awaits browser QA. Physical iPhone/iPad verification remains pending.
- Route-isolation release: PR #18 was merged to `main` as `b5890cc2cec52e41792ae831b0bf628a2bcc3147`. GitHub Pages was directly verified after propagation: the new route script loaded and Line 6 lit only its explicit path rather than the old green color family.
- Browser QA foundation: PR #8 was merged to `main` as `055a243f625d4023255a16e168e66d20fee43c73`. Local validation passed 11 Playwright checks in Chromium and WebKit with mocked GTFS-RT, covering route controls, F/B isolation, station/ring behavior, arrivals and iPhone/iPad emulation. Its first remote browser-QA run (#9) is in progress; mocked results are not live-feed or physical-device verification.

## Next actions
1. #1 confirm the first remote browser-QA run; #3 review the station audit and track candidate-only glyphs.
2. #4 verify live arrival coverage/freshness; #5 establish an independently verified preview/release path.
3. #6 complete the incremental localization and maintainability audit before any Bengali implementation.

Track detailed evidence in issues/PRs. Physical iOS, full cartographic geometry, citywide station anchors and live MTA data remain separate verification work.
