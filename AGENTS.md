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

## Creative experience direction (2026-12-07)
The primary product is an immersive alternate-reality Persian-speaking New York, not a navigation replacement. Prioritize delight, authentic Iranian design, map exploration and coherent visual identity; practical transit functionality is complementary. Avoid commercial-map clutter and unnecessary turn-by-turn navigation.
- Five independent visual themes (historical, classic Persian default, sleek, modern, minimal) and three label-density levels. Preferences persist locally; animation and ornamental اینجام label can be switched independently.
- creative.css and creative.js separate presentation and client-side preferences/location from index.html; integration commit 5ca8a1dc6423601c3df8ecfad5bd6c5ac46b06e6. Preserve route identity and map geometry. Browser/device rendering remains unverified.
- Location is opt-in, client-only, stopped explicitly or on page exit. Current prototype anchors to the nearest of 26 known Brooklyn stations using provisional coordinates, not a true geographic projection. Verify coordinates against official station data and expand calibrated coverage before claiming citywide GPS. Do not misrepresent station anchoring as exact position.
- Outstanding: verified live feed connectivity, citywide station mapping and geographic calibration, deeper visual motifs/typographic refinement, animation QA, and device tests. No production browser verification yet.

## Creative Edition II — approved visual direction
- Four selectable vector location emblems: Persian tilework (default), NYC blue/white/orange flag-inspired ribbon (not an official seal), gold NYC skyline medallion, classic Persian plaque. Retain independent label/animation controls; preview without GPS and persist selection locally. Approved based on concept board; vector interpretations are not pixel-identical.
- Theme distinction now includes targeted SVG water/land/park and label colors, night-edition brightened route strokes in corresponding hues, vintage paper effects, classic ornamental borders, modern rounded controls, and restrained minimal edition. Header art: Brooklyn Bridge-inspired engraving, Persian arcade, night skyline and modern skyline; decorative artwork hidden on narrow screens for legibility. Keep all five themes and independent density settings; do not change source map geometry or route badges.
- Edition II integration commit c61b788844afe43ce9a1709b1e71703b820421cf; creative.js syntax parsed successfully, browser/device rendering and Pages publication not independently verified. GPS calibration and live feeds remain separate outstanding issues.

## Line exploration (2026-12-07)
- Integration commit a5bbe27efb32e0ee015fd5a04be327c2dc67c7cb. New line-explorer.js/css turn existing Persian route badges into toggles, fade other route strokes, provide an unobtrusive clear/sequence control and show a reversible Persian station timeline. Source SVG unchanged.
- Explicit individual path-ID mappings and manually localized standard stop sequences added for 1, 7 (local station list), G and L; these mappings need browser visual QA. For other services, the SVG's shared color classes are highlighted and the UI expressly identifies this as a family view; only existing verified Brooklyn sequence data for 2/3/4/5 is shown. Do not imply citywide individual service coverage or live status. Next step: map remaining route-specific path IDs, verify branches and exact Persian station sequences, and test on desktop/iOS/iPad.
- JavaScript source and inline script syntax checked; no browser or Pages deployment verification. The single approved tilework emblem and hidden successful nearest-station popup remain unchanged.

## Route focus refinement
- Unrelated tracks, transfer connectors, station glyphs and labels are suppressed in focus mode only. Route-specific path mappings now include Q, N, R and W using original paths and derived shared segments; geometry was inspected in source but not visually validated. Do not treat same-color family highlighting as a satisfactory final single-line mode. Remaining unmapped services and station sequences need individual mapping, and the yellow routes need end-to-end visual checks, especially where original SVG geometry is incomplete. Full-network artwork remains unchanged.

## Direct track interaction
- Tap/click track geometry between stations to activate route focus; tap focused track again to restore full network. Use existing gesture suppression so dragging/pinch does not activate routes, and preserve station click priority. Persian route glyphs also activate routes. A temporary, touch-friendly chooser disambiguates mapped shared segments; incomplete color families are explicitly labeled rather than claiming verified route membership. Hit testing uses source SVG geometry and screen-space tolerance, with no permanent visual overlays. Syntax checked; deployed touch interaction and route membership still require device/geometry QA.

## Live data connectivity hardening (2026-12-07)
- Commit 340318cf4e35f2b5f3dea9d2a5895d0c579c14f1 uses encoded official feed URL first, literal slash fallback, per-feed diagnostics, feed timestamp freshness and explicit partial-coverage messages. Inline JS parsed successfully. Direct network probe could not resolve host from working environment; CORS and production feed operation remain unconfirmed.
- mta-feed-worker.js (dc452e7a1f445e184c75c0d188ace48184c3f2c7) is a restricted optional Cloudflare Worker proxy, not deployed. If browser direct feeds fail, deploy separately, verify origin and binary response, then configure liveProxy. Do not claim live availability until a mapped station produces current predictions in the deployed interface. Remaining citywide GTFS station mapping is separate.

## Route emphasis — revised user preference (supersedes strict hiding)
- The selected route must stand out at full opacity while the rest of the network remains visible at reduced opacity (24% for tracks and connectors, 38% for unrelated station labels). Preserve geography, adaptive labels, and station click interactions. Prioritize selected-route labels in collision layout; do not force unrelated labels hidden solely because of route focus. Other same-color services must be dimmed where individual route mappings exist. Tap an emphasized track to clear, or tap another dimmed track to switch/select via the chooser. Focus-only derived segments remain invisible unless selected. Syntax checked; production visual and device testing remain outstanding.

## Blue route correction
- E (ی) has an individual geometry mapping: Queens Boulevard/53rd Street paths polyline2682 and polyline2650, derived shared Eighth Avenue Manhattan segment, and WTC spur polyline2640. Standard E terminates at WTC, not Brooklyn or the Rockaways. A and C still require their own validated geometry. Source SVG unchanged; syntax checked, visual QA pending.

## Route emphasis follow-up
- User screenshot still showed isolation and removed navigation hint, suggesting stale published HTML/assets; not conclusive. New route-background class names avoid old visibility:hidden rules. Background tracks/connectors now 46% opacity; unrelated station labels 60%, with milder collision priority reduction. Inline HTML guard preserves original track visibility; derived focus-only segments remain hidden unless selected. All asset versions bumped. Latest deployed HTML could not be retrieved, and no push workflow runs were returned for preceding commit; no claim of publication or browser validation.
- User also requested removing floating gesture hint, zoom percentage and all decorative theme-specific header illustrations; keep metro logo and functional masthead elements only.

## Strict route isolation, legend toggle, and export (latest user direction)
- Latest instruction supersedes both earlier opacity-based emphasis revisions: show only the selected subway service, with city geography retained. No shared-color family fallback. Nine individually mapped services (1, 7, G, L, E, Q, N, R, W) currently support isolation; other services report that their dedicated geometry is incomplete. Individual geometries and station labels need further visual verification. Source map unchanged.
- Original map legend is now hidden by default, with a persistent dedicated toggle. Mark legend primitives using known SVG panel bounds and explicit furniture/group IDs; exclude them from route filtering and adaptive labels. Review completeness of legend grouping visually.
- map-export.js/css add a separate map output panel beside zoom controls: current view or entire city extent, plain image or titled poster, PNG/JPEG or A4 image-based PDF, independent legend option. Exports use local SVG snapshot with theme styles, selected route, high-resolution raster (3200px longest map edge), and no live-location marker or UI chrome. Full-city capture temporarily recalculates label layout then restores view. PDF is raster, not editable vector. No server upload. Integration commit d37abaf621da7e160f0d9053bac631bc2f1bf65c. Syntax checked; browser export, legend completeness and Pages deployment not yet verified.

## Simplified navigation and arrival board
- User wants exploration rather than an instruction manual or journey planner. Remove guide/instructions and journey-planning tabs, panels, origin/destination controls and planner code. Keep the functional station/line drawer, with its header button renamed ایستگاه‌ها و خطوط, and keep independent optional cartographic legend, attribution, route exploration, themes and export.
- Show at most four upcoming trains TOTAL per selected station, across directions, in chronological order, with direction on each row. Continue automatic refresh and honest partial-feed/unknown-station messages. Do not invent predictions. Implemented in index.html commit 70d1d16240df97b54ae3f1426ef8f7112d9d8ac5; inline syntax and removed control reference checks passed, deployed UI/feed behavior unverified.

## Arrival board direction refinement
- Separate شمال‌رو and جنوب‌رو with segmented direction buttons; show at most four upcoming trains in the selected direction, never eight simultaneously. Default to the direction of the earliest available train on station selection; preserve selected direction during refresh. Unknown-direction predictions have a separate option if present. Syntax checked; browser verification pending.

## Lines-first interface and expanded station catalog
- Latest user direction: remove print/export UI temporarily; preserve optional legend. Remove station search and separate station tab. Main drawer is now خطوط مترو: select a line to see its station sequence, reverse order, return to all lines, or tap a station for live predictions. Keep map station labels clickable. Four predictions per selected direction unchanged.
- station-catalog.js adds an explicit SVG-label/GTFS parent-stop crosswalk and curated lists for all 24 route menu entries (including combined shuttles and SIR). Source check found 430 matching SVG groups; parent IDs checked against static MTA stops.txt mirror anthonylo/realtime-transit-api/src/main/resources/gtfs/stops.txt. This validates identifier existence and matching SVG group presence, not every semantic association, transfer complex, service pattern, or prediction. F/M lists account for December 2025 weekday swap. Lists reflect usual routes, not temporary changes; audit all sequences, branch/shuttle handling, and direct map hit targets. Unmapped labels fail closed. Original 26 station location anchors remain unchanged; do not claim citywide GPS. Nine individual route geometries still available; other routes open station lists without showing wrong color-family isolation. Latest integration commit 44c8a0651a3a7f5dd8450b2ea632651fcf3def04. Source syntax and reference checks passed; production browser/feed QA outstanding. User screenshot previously demonstrated live predictions at Flatbush Ave.

## Uniform route emphasis (2026-12-07, supersedes strict isolation)
- Every route uses the same emphasis state: selected tracks at full opacity, other original subway tracks at 34%, unrelated transit markers/labels at 58%. Preserve land, water, parks and adaptive label density. Remove the inline strict-hiding guard; focus-only synthetic shared segments remain hidden unless explicitly selected. Dimmed tracks remain tappable, and clearing focus restores the network.
- Nine individually mapped services retain exact path selection; other services use a clearly labeled same-color family emphasis until their individual geometry is verified. Their selected route badge and station list remain specific; do not claim exact route geography for these services. No changes to SVG or live data. Bumped both line-explorer asset versions. Browser/device and Pages publication require separate verification.

## Readable station selection (2026-12-07)
- Station menu names now 16px (15px on narrow devices), minimum 44px targets, larger headings and selected-row state. Live board enlarges station title, destination, direction controls, countdown and metadata; retains four trains and scrolls within a capped height.
- Added one noninteractive, fixed-screen-size teal station ring anchored in source map coordinates, not to adaptive moving text. Known 26 schematic stop coordinates take precedence; expanded catalog uses original label bounds and snaps to nearby source station circles only when unambiguous, otherwise a dashed ring marks the label. Unknown anchors do not show a false position. Menu selection pans to reserve room for the live board; ring follows zoom/pan and subsequent selection. No SVG, live feeds, GPS or route mapping changes. Exact snap/label positioning and responsive rendering remain to be visually audited. Asset versions bumped.

## Station-dot correction and integrated route chip (2026-12-07)
- Original Illustrator map uses path[id^=circle] for most station dots; index those as well as native circles/ellipses, exclude legend/defs and oversized symbols. Resolve East 180th Street and Carroll Street to reviewed original path IDs; other expanded anchors use proximity to original label bounds and selected-route track geometry, with ambiguous candidates failing closed. Never display a selection ring on label text; approximate label positioning may still be used to pan, with an explicit notice for uncertain locations. Citywide individual dot association remains provisional. No source SVG changes.
- Replace nested square buttons in route chip with one segmented pill, single boundary, flat buttons and subtle dividers. Explicit chip selectors override historical-theme button borders, radii and inset shadows. Same-color family caveat remains in station drawer and route-segment accessible label/tooltip. Syntax checks and source path references verified; deployed visual QA pending.
