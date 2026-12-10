# Line 7 station verification

All 22 catalog parents have a confirmed local Line 7 glyph. This pilot adds 22 confirmations to PR #34's 188, for 210 of 495 parents (42.4%) and 302 of 755 catalog entries under the existing parent-based audit. Main at `7f1fa40` had 185 confirmed parents. The entry total does not measure separately reviewed platforms across all services.

## Run the workflow

Install the project's pinned Playwright dependency and Chromium once. Reuse the official local GTFS ZIP and station inventory described in the [station audit](STATION-AUDIT.md).

```sh
python -m pip install -r requirements-test.txt
python -m playwright install chromium
git show 2646a34:station-dot-crosswalk.js > before-line-7.js

python scripts/verify_stations.py 7 gtfs_subway.zip \
  --crosswalk before-line-7.js \
  --axis '~polyline2670' '~polyline2758' \
  --context polyline2760 line2676 line2800 polyline2648 polyline2646 polyline2628 polyline2640 \
  --sheet-stops 725 723 719 718 712 710 707 702 701 \
  --sheet line-7-diagnostic.html > line-7-review.json

python scripts/audit_stations.py stations.csv gtfs_subway.zip --unresolved unresolved.csv
```

For another route, choose its connected SVG axis from `line-explorer.js` and the source map. List those SVG IDs in traversal order and prefix each reversed element with `~`. Use `--segment FIRST LAST` for one branch, disconnected service or unresolved stretch at a time. If a service has parallel tracks, supply only the applicable SVG IDs with `--tracks` and render alternatives with `--context`. Omit `--crosswalk` to use the current associations.

The report lists GTFS parent sequences and trip counts, Persian label origins, SVG coordinates and ranked candidates. It scores distance to the selected tracks and label, rejects candidates already owned by another parent, and computes the lowest-cost assignment that preserves station order with confirmed neighboring anchors fixed. An inherited default far from the selected track stays visible for review. The SVG circle inventory uses a 1.5-unit tolerance. The HTML sheet draws source geometry and marks a proposal where the ordered ranking has a unique first choice. Review official names, transfer tracks and independent glyph order before editing `anchors`. Missing, tied or contradictory evidence belongs in the unresolved list.

## Line 7 evidence

- The pinned October 2026 MTA feed contains 658 complete 22-stop trips from Flushing to Hudson Yards. The opposite-direction patterns in this feed preserve order while skipping 52 St and 69 St. Both have Persian labels and local dots on the December 2025 source map. The catalog represents the map-era local service.
- The solid local paths `polyline2670` and `polyline2758` contain exactly 22 source circle glyphs within 1.5 SVG units of the centerline. The independent glyph inventory, Persian station names and ordered GTFS pattern identify the same 22 assignments. The largest proposed track offset is 0.92 SVG units at Court Sq.
- At Times Sq, Grand Central, Court Sq, Queensboro Plaza and 74 St, the local track and station order resolve nearby transfer candidates. At Woodside, Junction Blvd, Mets–Willets Point and Flushing, the solid local path resolves the separate glyphs on the parallel dashed express path. The [diagnostic sheet](diagnostics/line-7-stations.html) shows these cases using the pre-pilot crosswalk. The parallel express path is context for the local menu service.
- Six first candidates changed: Grand Central (`circle11992`), Woodside (`circle9530`), 74 St (`circle9424`), Junction Blvd (`circle9536`), Mets–Willets Point (`circle9558`) and Flushing (`circle9570`). No Line 7 local associations remain unresolved.

For the next batch, select the SVG paths per service before ranking and record any GTFS date or direction differences alongside the glyph evidence.
