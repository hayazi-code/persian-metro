# Current project status

Snapshot: 2026-12-15; repository HEAD is authoritative. Update this file by replacing stale facts, not appending session diaries.

Production: https://hayazi-code.github.io/persian-metro/
Backlog: https://github.com/hayazi-code/persian-metro/issues

## Geographic preview
City mode uses the MTA regular subway GTFS 20261028 fall pick (2026-11-01 through 2027-05-15). Refresh the snapshot before expiry. Run node tests/city.test.cjs from the repository root. All 261 scheduled patterns, 29 route IDs and 496 station records checked. Q05 is ~103 m from the supplied shape endpoint. Other stations are within 5 m. Train animation uses estimated movement and omits uncertain matches. The map does not model temporary diversions or separate track elevations. The private build was checked in Chrome including mobile and tablet layout previews. Physical iOS and sustained frame rate unverified. Public release pending owner review.

## Current functionality and uncertainty
- Interactive startup requests the map SVG once and mounts the parsed document without cloning it. The static map remains available without JavaScript or after an interactive load failure. Pan and zoom apply the latest view and update the station ring and labels on the same animation frame.
- Line-first menu (خطوط مترو), 24 individual roundels grouped into 11 route-color families without redundant text, station list and reverse order; no separate station search, guide, route planner or print/export UI. Optional cartographic legend is hidden by default. Keep map station labels and unambiguous dots clickable.
- Route focus: selected service is full opacity; remaining original tracks stay visible at 34%, unrelated markers/labels at 58%. All 24 menu services now use explicit individual path memberships; no color-family fallback remains. The 4/5/6 shared green branches were visually reviewed on desktop. Usual map-era service is represented; temporary reroutes and peak-only variants are not inferred.
- Station catalog and dot crosswalk: 755 entries across 24 route sequences and 495 distinct GTFS parents checked against the official MTA inventory and static feed. All 495 catalog parents have confirmed SVG glyphs, including route overrides for stations drawn with separate platform dots. See [station audit](docs/STATION-AUDIT.md) for the evidence and unresolved records.
- Live board: north/south direction control, at most four upcoming trains in a selected direction, and an unknown-direction option when relevant. RTL swipe, horizontal wheel, keyboard and previous/next controls page along the selected route and synchronize map focus, the station ring and the station list. Ambiguous transfers require a route selection, and separate shuttle/branch segments do not wrap. Production live audit on 2026-12-10 (https://github.com/hayazi-code/persian-metro/actions/runs/48550677585) retrieved all eight feeds in Chromium and WebKit from the deployed origin, with ages 1–9 seconds, no page errors, and four predictions in each direction at five representative stations (one per borough). Full 495-parent live coverage, stale/error differentiation and Worker deployment remain unverified. PR #38 is diagnostic-only and awaits reconciliation with current main.
- Full-width phone line/station panel, adaptive label placement, five themes, fullscreen and opt-in schematic location are implemented. Session 4 ([PR #28](https://github.com/hayazi-code/persian-metro/pull/28)) is reconciled with production base `3bf3827`. It retains mobile pointer capture, pinch-to-pan, confirmed-only touch tolerance, relative zoom on resize, the compact-landscape drawer and safe-area handling. Arrival-board swipe capture stays separate from map panning. PR #40 merged as `443fff35b9d338245c9178ab508552b577f1b87a` after passing browser QA (https://github.com/hayazi-code/persian-metro/actions/runs/48554599117): installed masthead opaque paint and safe-area clearance across five themes. Pages deployment and physical iPhone/iPad verification remain pending.
- Route-isolation release: PR #18 was merged to `main` as `b5890cc2cec52e41792ae831b0bf628a2bcc3147`. GitHub Pages was directly verified after propagation: the new route script loaded and Line 6 lit only its explicit path rather than the old green color family.
- Browser QA uses pinned Playwright Chromium and WebKit, iPhone and iPad emulation, and mocked GTFS-RT. Local QA passed all 36 cases, including 31 production regressions, four Session 4 cases and a board/map gesture isolation case. The station audit against the recorded MTA inventory and static GTFS found zero unresolved glyphs.

- Citywide approximate location: replaces the 26-stop pilot with all 495 confirmed parent-stop coordinates from the GTFS snapshot in PR #22 (excluding unmapped H01); high-accuracy fixes resolve to confirmed station glyphs independently of active route. Marker is labeled نزدیک من, not exact position. Automated location regressions added; physical iOS and deployment verification remain necessary.

## Next actions
1. #39 verify Pages deployment of PR #40 and retain physical installed iOS acceptance gate; #3 review the citywide station audit.
2. #4 reconcile PR #38, extend station-level live coverage and distinguish stale/error states; #5 establish an independently verified preview/release path.
3. #6 complete the incremental localization and maintainability audit before any Bengali implementation.

Track detailed evidence in issues/PRs. Physical iOS, full cartographic geometry and live MTA data remain separate verification work.
