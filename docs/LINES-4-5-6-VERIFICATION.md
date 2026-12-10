# Lines 4, 5 and 6 station verification

The review adds 74 distinct confirmed parents to the 210 on PR #35 at `fca192e`. Lines 4, 5 and 6 gain 21, 29 and 37 confirmed catalog entries respectively, Eight of those parents are shared by Lines 4 and 5, including five also served by Line 6. All their catalog parents now have verified route glyphs. The parent-based audit counts 284/495 parents and 408/755 entries across the network.

## Evidence and reproduction

Use the same MTA inventory and static GTFS ZIP checksums listed in the [station audit](STATION-AUDIT.md) and the pinned Playwright dependency. Export the pre-review crosswalk with `git show fca192e:station-dot-crosswalk.js > before-456.js`. For each row run `python scripts/verify_stations.py ROUTE gtfs_subway.zip --crosswalk before-456.js` with the indicated `--axis` and `--segment`. The trip counts are from contiguous catalog-order subsequences in either direction.

| Route and section | Axis north to south | Segment | Matching trips |
| --- | --- | --- | ---: |
| 4 Jerome Avenue | `polyline2648` | `401 416` | 837 |
| 5 Dyre and White Plains Road | `polyline2694` | `501 416` | 542 |
| 6 Pelham local | `~polyline2646` | `601 621` | 888 |
| 4 Lexington express | `polyline2648` | `621 640` | 811 |
| 5 Lexington express | `polyline2648` | `621 640` | 626 |
| 6 Lexington local | `~polyline2646` | `621 640` | 1,096 |
| 4 Fulton to Wall | `~polyline2796` | `418 419` | 902 |
| 5 Fulton to Borough Hall | `~polyline2796` | `418 423` | 252 |
| 4 Bowling Green to Borough Hall | `~polyline2794` | `420 423` | 898 |
| 4 Brooklyn to Utica | `~polyline2794 polyline2626` | `423 250` | 706 |
| 5 Brooklyn to Flatbush | `~polyline2796 polyline2798` | `423 247` | 228 |

Use `--label-limit 180` for the two Fulton runs. The shared Persian label is 137.6 SVG units from `circle9610`, the sole glyph on the 4/5 track between Brooklyn Bridge and the confirmed Wall St glyph. The other labeled Fulton platforms sit on separate tracks. Keep Lexington and the lower trunk as separate axis runs at the offset SVG path join.

- **Bronx.** Jerome and Pelham use the ordered solid-track glyphs, with Grand Concourse and Lexington/125 St as confirmed anchors. Middletown Rd uses `path10944`, a station glyph drawn as a path. Dyre runs through the confirmed East 180 St Line 5 glyph, then parallels `polyline2678` on White Plains Road. Nine shared parents from West Farms Sq (214) through 149 St–Grand Concourse (222) use a Line 5 override and the parallel red glyph as default. At 149 St, `circle12014` and `circle12012` belong to 222, while `circle12016` stays with the separate Jerome parent 415. The nine additional daytime 5 stops north of East 180 St in the later MTA inventory represent the separate Nereid peak pattern and remain outside the map-era Line 5 menu.
- **Lexington.** The 4 and 5 share the express glyphs at 86 St, 59 St, Grand Central, Union Sq and Brooklyn Bridge. The respective Line 6 overrides are `circle10010`, `circle11966`, `circle11984`, `circle9576` and `circle9612`. Their track offsets are zero at the reported precision, with 10 SVG units between the local and express glyphs. The established 125 St association stays fixed.
- **Lower Manhattan and Brooklyn.** Fulton and Wall have a common 4/5 glyph. Bowling Green uses `circle9582` for 4 and `circle9580` for 5. Nevins uses `circle11292` for 4 and `circle11276` for 5. President St through Flatbush share GTFS parents with Line 2, with separate map glyphs on `polyline2798` and `path2738`. Utica uses `circle11860` for 4, alongside the red glyph on `polyline2770`. Confirmed Borough Hall, Atlantic Av and Franklin Av associations stay fixed. Identical circles at a single point in Brooklyn are one station glyph. The review uses the highest-painted complete circle ID at each of those points.

Compact diagnostic sheets were inspected for the Bronx junction, the parallel Lexington tracks, Fulton and Bowling Green, and the stacked Brooklyn glyphs. To reproduce them, use `--sheet` and `--sheet-stops` with representative IDs `213 222 416`, `629 631 635`, `418 419 420` and `234 241 247` in the relevant runs. Use `--context` for the adjacent paths, including `polyline2678`, `polyline2646`, `polyline2794`, `polyline2796`, `polyline2736` and `path2738` as applicable.
