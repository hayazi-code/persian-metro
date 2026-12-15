# Product, design and language standards

## Mission
An immersive alternate-reality Persian-speaking New York subway map, not a navigation replacement. Prioritize idiomatic contemporary Persian transit language accessible to Persian speakers across national communities, coherent visual identity, exploration and delight. Keep practical live transit information complementary.

## Non-negotiable
- Preserve established SVG cartography, route colors, station dots and map geometry. Do not redraw the whole map for isolated UI fixes.
- Persian passenger-facing text, route badges, numbers, controls, errors and announcements; no English fallback. Natural Persian terminology without nationality-exclusive interface labels, RTL, correct نیم‌فاصله and ezafe; Estedad UI and selective readable Nastaliq. Use دانشگاه rather than کالج for college station names; preserve approved spellings. Do not introduce new transliterations without checking the approved catalog.
- Approved civic terminology: City Hall = عمارت شهرداری; Brooklyn Bridge–City Hall = پل بروکلین ـ عمارت شهرداری (preserve the existing Chambers Street prefix for the combined station complex); City Hall Park = بوستان شهرداری if displayed.
- Geographic hierarchy: neighborhood labels use regular Noto Naskh Arabic at approximately 80% of their former scale, with subdued theme-specific ink and original vector lettering as a font-load fallback. Keep station names, boroughs, parks and borough-boundary annotations distinct; preserve existing anchors and adaptive collision priority.
- Selected service is emphasized, other lines remain dimmed but visible and tappable. No wrong-service emphasis or misleading shared-color claims. Clearing restores network. Preserve station priority during tap vs pan/pinch.
- Station ring anchored to true SVG glyph, never moving label text. If mapping is uncertain, fail closed or explicitly indicate uncertainty.
- Line-first navigation with individual Persian roundels grouped by route-color family, no repeated visible route labels in the route picker, reversible station sequence, no search, separate station tab, guide, planner or export UI unless user reinstates them. Optional map legend. Arrival display separates directions with four predictions maximum per selected direction; distinguish stale/unavailable/no-trains.
- On phones (up to 700 CSS px), line/station browsing uses a dedicated full-width panel. Map overlays and focus targets must be hidden while it is open; keep a single route heading, clear return to map, and expandable caveats/attribution. Preserve the side-by-side tablet/desktop layout.
- Five themes and automatic zoom-dependent label detail, without a manual density setting; functional masthead without decorative header art or redundant map status footer; center the title optically on the roundel. Preserve safe areas, true fullscreen, iOS home-screen mode, progressive label density and pinch zoom. Minimum touch targets ~44px; desktop Chrome, iPhone Safari, iPad portrait/landscape.
- Opt-in client-only location; do not represent schematic station anchoring as accurate GPS. No fake live data or exposed secrets.
- Independent unofficial project; review base-map attribution/licensing before broad distribution.
