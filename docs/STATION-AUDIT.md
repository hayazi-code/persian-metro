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

## Citywide glyph review

The latest review starts from `97f3f8e` and confirms the remaining 211 catalog parents. The audit reports **495/495 parents and 755/755 route entries** across all 24 services. The route-entry statistic counts by parent. The glyph review separately compares each service's effective glyph with its route track, including at stations whose parent was already confirmed.

| Review group | Newly confirmed parents | Cumulative coverage |
| --- | ---: | ---: |
| Broadway–Seventh Avenue express and branches (2/3) | 33 | 317/495 |
| Eighth Avenue, Rockaways and shuttles (A/C/E/S) | 60 | 377/495 |
| Sixth Avenue and Queens Boulevard (B/D/F/M) | 75 | 452/495 |
| Broadway, Astoria, Sea Beach and Brighton (N/Q/R/W) | 43 | 495/495 |

Candidate review reused the verifier's Chromium SVG coordinate extraction, Persian label origins and ordered track projections. The route focus path IDs in `line-explorer.js` distinguish the source tracks and their shared portions. Candidate ranking uses distance to the relevant track and label, excludes glyph centers owned by other confirmed parents, and treats duplicates at one coordinate as a single point. For multiple close matches, compare adjacent verified glyphs and the ordered GTFS stop sequence. Exact GTFS trip matches in either direction cover 22 catalog services. A and S need separate runs because their catalog menus comprise multiple branches or shuttles.

| Selected GTFS evidence | Contiguous catalog ranges | Matching trips |
| --- | --- | ---: |
| 2 and 3 | Full route, respectively | 712 / 631 |
| A | `A02–A65`, `H02–H11`, `H12–H15` | 325 / 462 / 10 |
| C and E | Full route, respectively | 534 / 257 |
| S | `901–902`, `S01–D26`, `H04–H15` | 1190 / 714 / 480 |
| B, D, F and M | Full route, respectively | 132 / 520 / 237 / 230 |
| N, Q, R and W | Full route, respectively | 186 / 733 / 577 / 187 |

- The 2/3 share express glyphs at six Manhattan stops where the 1 uses a parallel local glyph. White Plains Road and the New Lots branch required order checks at Gun Hill, Pelham Parkway and Pennsylvania Avenue, where the nearest label-to-glyph match could jump a station.
- On Eighth Avenue, A and C diverge at the local/express platform pairs, and C and E share their respective local glyphs. The A/C and G use different glyphs for the same Hoyt–Schermerhorn parent. At Jay St, A/C share one glyph and F uses the parallel glyph. E and the Sixth Avenue services use separate Queens Boulevard and 53rd Street glyphs where shown.
- The Far Rockaway projection contains six successive glyphs from `circle9406` to `circle9412`. Matching the six consecutive GTFS stops in order resolves the overlapping candidate lists for Beach 67 through Beach 25. The Rockaway Park A and S glyphs form parallel sets. At Aqueduct, the downstream `circle10446` matches the North Conduit Av label and its order before Howard Beach.
- Concourse local and express tracks are distinct on the source. At 155 St, the prior B/D assignments were reversed relative to `polyline2672` and the D track. Broadway and Brighton likewise separate the N, Q, and R/W Manhattan tracks and the B/Q Brighton platform pairs. N and Q share the bridge Canal St glyph, while R/W use the Broadway-local glyph for the separate catalog parent.
- Browser hit testing found overpainted source glyphs at identical centers. Confirmed anchors at those coordinates now use the top-painted ID, with earlier IDs retained as candidates. There are no confirmed centers shared by different catalog parents within 0.25 SVG units.

To reproduce a compact diagnostic for the ambiguous Far Rockaway labels:

```sh
git show 97f3f8e:station-dot-crosswalk.js > before-citywide.js
python scripts/verify_stations.py A gtfs_subway.zip --axis polyline2680 \
  --segment H06 H11 --track-limit 1.5 --crosswalk before-citywide.js \
  --sheet rockaway.html --sheet-stops H06 H08 H10
```

## Unresolved records

There are **no candidate-only catalog parents**. The official inventory also includes `H01`, Aqueduct Racetrack, a northbound-only scheduled stop. The source has an upstream dot at `circle12134` in the expected track order, but a distinct Persian station label was not verified. H01 remains outside the 495-parent catalog. `H02` represents Aqueduct–North Conduit Av.

Run the official audit with the checked MTA inputs to regenerate the unresolved list:

```sh
python scripts/audit_stations.py stations.csv gtfs_subway.zip --unresolved unresolved.csv
```

For comparison against the start of the citywide review, export the crosswalk from `97f3f8e` and pass it with `--crosswalk`. The audit reports map-era service differences and fails on invalid parents, duplicate route entries, invalid source references, labels shared across unrelated complexes or multiple parents claiming one confirmed glyph.
