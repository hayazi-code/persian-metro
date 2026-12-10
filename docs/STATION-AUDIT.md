# December 2025 map station audit

Issue [#3](https://github.com/hayazi-code/persian-metro/issues/3) covers the station catalog, SVG label and glyph associations, and arrival-board stop IDs. The source map attributes its service pattern to December 2025. The October 2026 MTA static feed describes later scheduled service, so each discrepancy was checked against the map's own route paths and station glyphs before changing the catalog.

## Evidence and coverage

- MTA [Subway Stations](https://data.ny.gov/Transportation/MTA-Subway-Stations/39hk-dx4f) station, complex and daytime-route inventory, downloaded 2026-12-09. CSV SHA-256 `f450ace944fb383ead5f18f25a27eca001d1bd2a2434c07e081b8ea0642edfc6`.
- MTA [static subway GTFS](https://rrgtfsfeeds.s3.amazonaws.com/gtfs_subway.zip), including Staten Island Railway and all three shuttles, downloaded 2026-12-09. Feed version `20261028-fall-2026-pick-with-long-term-supplements`, effective 2026-11-01 to 2027-05-15. ZIP SHA-256 `acb122715bd90aeacf61f4559722ccf0b7de9c63317200a6dd7480246488f1e6`.
- Baseline `6332dd4` had 750 route entries, 495 unique GTFS parents and four previously reviewed glyphs. All 495 parent IDs and both directional children matched the official data before and after. All shared source labels resolve within one MTA transfer complex.
- Candidate glyphs were checked against source SVG IDs. For the 1, G, J, L, SI and contiguous Brooklyn sections of the C and R, station circles were ordered along the source tracks and checked against the stop sequence and labels. Identical source glyphs at the same coordinate count as one point. Separate track glyphs were checked at the remaining confirmed interchanges. The review covers 185 of 495 parents (37.4%, up from 0.8%) and 274 of 755 catalog rows (36.3%, up from 6 of 750, or 0.8%). Row coverage counts a verified glyph for that parent and can include a shared glyph serving several routes.
- The review changed 48 default glyph centers and recorded 39 route-specific glyph overrides. It resolved four cross-complex candidate collisions at Court St/Jay St, 5 Av/53 St/Rockefeller Center, Jamaica Center/Sutphin Blvd and Ralph Av/Rockaway Av. The transfer labels at Atlantic Av, Borough Hall and Franklin Av can retain their legitimate transfer parents, while menus and individual confirmed platform dots send one GTFS parent to the arrival board.

## Regular service corrections

| Service | Catalog change |
| --- | --- |
| B | Added 135 St and Church Av. |
| D | Removed DeKalb Av from the regular pattern. Changed Atlantic Av from Brighton `D24` to Fourth Avenue `R31`. |
| F | Added Broadway–Lafayette St. |
| N | Added 49 St and removed DeKalb Av from the regular pattern. |
| Z | Removed Cypress Hills. Added Norwood, Van Siclen, Chauncey and Gates using both the skip-stop glyphs and the official peak-direction sequences. |

DeKalb appears on scheduled D/N variations in the later feed. The regular D/N bridge tracks on this map bypass its platform. The 5 retains its main Dyre Avenue pattern. The nine Nereid branch stops reported by today's daytime inventory belong to the map's separate peak pattern. The later inventory also lists E at 75 Av and Briarwood. The catalog retains the map-era express menu pattern pending dated schedule confirmation at those two stops.

## Unresolved records

211 catalog parents still have candidate-only associations. Follow-up review confirmed 149 St–Grand Concourse (415), 138 St–Grand Concourse (416), and 125 St–Lexington Av (621) against the source station labels, ordered glyph pairs and the 4/5/6 path geometry. The 4 at 149 St uses circle12016; at 138 St the 4 and 5 use circle9492 and circle9494 respectively; at 125 St the shared 4/5 track uses circle10004 and the 6 uses circle10006. That follow-up brought coverage to 188/495. The [Line 7 pilot](LINE-7-VERIFICATION.md) confirmed 22 more local glyphs, bringing coverage to 210/495 parents and 302/755 route entries under the audit’s parent-based counting rule. The [Lines 4, 5 and 6 review](LINES-4-5-6-VERIFICATION.md) confirmed 74 more parents, bringing coverage to 284/495 parents (57.4%) and 408/755 route entries. Unresolved parents remain available through labels and menus. A provisional ring is dashed, and its glyph requires confirmation before it can open a board directly. The MTA inventory additionally includes `H01` Aqueduct Racetrack, a northbound-only stop in the official schedule. No distinct source label and glyph pairing was verified for it, so it remains outside the catalog. The existing `H02` record represents Aqueduct–North Conduit Av.

To list every unresolved parent with its official name, SVG label and candidates, run the audit with local copies of the two official inputs.

```sh
python scripts/audit_stations.py stations.csv gtfs_subway.zip --unresolved unresolved.csv
```

For a baseline run, export `station-catalog.js` and `station-dot-crosswalk.js` from `6332dd4` and pass their paths with `--catalog` and `--crosswalk`. The audit reports route differences for date review and fails on invalid parents, duplicate route entries, invalid source references, labels shared across unrelated complexes or multiple parents claiming one confirmed glyph.
