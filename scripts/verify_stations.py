#!/usr/bin/env python3
"""Rank station glyphs along one continuous route segment for manual review."""

import argparse
import csv
import io
import json
import math
from collections import Counter, defaultdict
from html import escape
from itertools import pairwise
from pathlib import Path
from zipfile import ZipFile

from audit_stations import ROOT, ROUTE_ALIASES, read_object


def scheduled_patterns(feed, route):
    with ZipFile(feed) as archive:
        def rows(name):
            with archive.open(name + ".txt") as stream:
                yield from csv.DictReader(io.TextIOWrapper(stream, encoding="utf-8-sig"))

        version = next(rows("feed_info"))["feed_version"]
        stops = {row["stop_id"]: row for row in rows("stops")}
        routes = ROUTE_ALIASES.get(route, {route})
        trips = {
            row["trip_id"]: [] for row in rows("trips") if row["route_id"] in routes
        }
        for row in rows("stop_times"):
            if row["trip_id"] in trips:
                stop = stops[row["stop_id"]]
                trips[row["trip_id"]].append(
                    (int(row["stop_sequence"]), stop["parent_station"] or stop["stop_id"])
                )
        patterns = Counter(tuple(stop for _, stop in sorted(trip)) for trip in trips.values())
    return version, stops, patterns


def geometry(track_ids, label_ids, dot_ids):
    # Let the browser resolve source transforms, path curves and bounding boxes
    # in the same coordinate system as the app. No application JS is loaded.
    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page()
        page.goto((ROOT / "map.svg").as_uri())
        return page.evaluate("""({tracks, labels, dots}) => {
            const map = document.documentElement;
            const inverse = map.getScreenCTM().inverse();
            const node = id => {
                const element = document.getElementById(id);
                if (!element) throw new Error('Missing SVG element: ' + id);
                return element;
            };
            const point = (m, x, y) => {
                const p = new DOMPoint(x, y).matrixTransform(m);
                return [p.x, p.y];
            };
            const matrix = element => inverse.multiply(element.getScreenCTM());
            const circles = [...map.querySelectorAll('[id^="circle"]')]
                .filter(n => n instanceof SVGGeometryElement && !n.closest('defs,.metro-legend-part'))
                .map(n => n.id);
            return {
                circles,
                tracks: Object.fromEntries(tracks.map(id => {
                    const n = node(id), m = matrix(n), length = n.getTotalLength();
                    const steps = Math.max(1, Math.ceil(length / 2));
                    return [id, Array.from({length: steps + 1}, (_, i) => {
                        const p = n.getPointAtLength(length * i / steps);
                        return point(m, p.x, p.y);
                    })];
                })),
                labels: Object.fromEntries(labels.map(id => {
                    const n = node(id);
                    return [id, [n.getAttribute('aria-label'), point(matrix(n), 0, 0)]];
                })),
                dots: Object.fromEntries([...new Set([...dots, ...circles])].map(id => {
                    const n = node(id), b = n.getBBox();
                    return [id, point(matrix(n), b.x + b.width / 2, b.y + b.height / 2)];
                }))
            };
        }""", {"tracks": track_ids, "labels": label_ids, "dots": dot_ids})


class Track:
    def __init__(self, points):
        self.segments = []
        distance = 0
        for (x, y), (end_x, end_y) in pairwise(points):
            dx, dy = end_x - x, end_y - y
            length = math.hypot(dx, dy)
            if length:
                self.segments.append((x, y, dx, dy, length, distance))
                distance += length

    def project(self, point):
        px, py = point
        nearest = (math.inf, 0)
        for x, y, dx, dy, length, offset in self.segments:
            t = min(1, max(0, ((px - x) * dx + (py - y) * dy) / length**2))
            d = (px - x - t * dx)**2 + (py - y - t * dy)**2
            nearest = min(nearest, (d, offset + t * length))
        return math.sqrt(nearest[0]), nearest[1]


def ordered_costs(rows, reverse=False):
    """Cheapest strictly ordered prefix (or suffix) through each candidate."""
    costs = {}
    previous = None
    for index in (reversed(range(len(rows))) if reverse else range(len(rows))):
        current = {}
        for dot, candidate in rows[index].items():
            position = candidate["along"] * (-1 if reverse else 1)
            prior = 0 if previous is None else min(
                (cost for old_position, cost in previous.values() if old_position + 0.5 < position),
                default=math.inf,
            )
            current[dot] = position, prior + candidate["local_cost"]
        costs[index] = {dot: cost for dot, (_, cost) in current.items()}
        previous = current
    return costs


def confirmed(entry, route):
    anchors = entry.get("anchors", {})
    return anchors.get(route) or anchors.get("default") or (
        entry["dots"][0] if entry.get("reviewed") and not anchors else None
    )


def rank(ids, crosswalk, route, data, axis_points, tracks, track_limit, label_limit):
    label_points = [data["labels"][crosswalk[stop]["label"]][1] for stop in ids]
    axis = Track(axis_points)
    if axis.project(label_points[0])[1] > axis.project(label_points[-1])[1]:
        axis = Track(axis_points[::-1])
    owners = defaultdict(set)
    for stop, entry in crosswalk.items():
        for dot in set(entry.get("anchors", {}).values()) | {confirmed(entry, route)}:
            if dot:
                owners[dot].add(stop)
    projections = {
        dot: (axis.project(point)[1], min(track.project(point)[0] for track in tracks))
        for dot, point in data["dots"].items()
    }
    existing = [confirmed(crosswalk[stop], route) for stop in ids]
    # An inherited default can belong to a different service at a split
    # platform. Keep it visible in the report without forcing it into the order.
    fixed = [
        dot if dot and (route in crosswalk[stop].get("anchors", {}) or projections[dot][1] <= 2)
        else None
        for stop, dot in zip(ids, existing)
    ]
    owned_points = [(data["dots"][dot], parents) for dot, parents in owners.items()]
    rows = []
    for i, (stop, point) in enumerate(zip(ids, label_points)):
        previous = next((dot for dot in reversed(fixed[:i]) if dot), None)
        following = next((dot for dot in fixed[i + 1:] if dot), None)
        pool = [fixed[i]] if fixed[i] else data["dots"]
        row = {}
        for dot in pool:
            along, track = projections[dot]
            label = math.dist(point, data["dots"][dot])
            if not fixed[i]:
                if track > track_limit or label > label_limit:
                    continue
                if any(parents - {stop} and math.dist(center, data["dots"][dot]) <= 0.25
                       for center, parents in owned_points):
                    continue
            penalty = max(0, projections[previous][0] - along) if previous else 0
            penalty += max(0, along - projections[following][0]) if following else 0
            row[dot] = {
                "along": along, "track": track, "label": label, "anchor_penalty": penalty,
                "local_cost": 4 * track + label + 4 * penalty,
                "listed": dot in crosswalk[stop]["dots"],
            }
        rows.append(row)
    prefix, suffix = ordered_costs(rows), ordered_costs(rows, reverse=True)
    results = []
    for i, (stop, row) in enumerate(zip(ids, rows)):
        for dot, candidate in row.items():
            cost = prefix[i][dot] + suffix[i][dot] - candidate["local_cost"]
            candidate["ordered_cost"] = round(cost, 2) if math.isfinite(cost) else None
            candidate["dot"] = dot
            candidate["xy"] = data["dots"][dot]
        ranked = sorted(row.values(), key=lambda c: (
            c["ordered_cost"] is None, c["ordered_cost"] or 0, c["local_cost"], c["dot"]
        ))
        proposed = None
        if ranked and ranked[0]["ordered_cost"] is not None:
            if len(ranked) == 1 or ranked[0]["ordered_cost"] != ranked[1]["ordered_cost"]:
                proposed = ranked[0]["dot"]
        results.append({
            "stop": stop, "confirmed": fixed[i], "existing": existing[i], "proposed": proposed,
            "label_id": crosswalk[stop]["label"],
            "persian": data["labels"][crosswalk[stop]["label"]][0], "label_xy": label_points[i],
            "candidates": ranked,
        })
    return results


def diagnostic(report, tracks, selected):
    output = [
        '<!doctype html><meta charset="utf-8"><title>Station verification</title>',
        '<style>body{font:15px system-ui;margin:1.5rem;color:#172235}'
        'main{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:12px}'
        'section{border:1px solid #acb8ca;padding:10px;break-inside:avoid}'
        'h2,p{margin:0 0 6px}h2{font-size:16px}svg{width:100%;height:180px;background:#f3f5fa}'
        'ol{margin:4px 0;padding-left:25px}small{color:#465469}</style>',
        f'<h1>Line {escape(report["route"])} glyph review</h1>',
        f'<p>GTFS {escape(report["feed"])} · {report["exact_trips"]} full-order trips '
        '(checked in either direction)</p>',
        '<p>Purple shows scored tracks. Gray shows context tracks. '
        'The diamond marks the Persian label origin. Numbered dots are ranked candidates. '
        'A green ring marks a unique first-ranked ordered proposal.</p><main>',
    ]
    for row in report["stations"]:
        if selected and row["stop"] not in selected:
            continue
        candidates = row["candidates"][:4]
        lx, ly = row["label_xy"]
        points = [(lx, ly)] + [c["xy"] for c in candidates]
        x, y = min(p[0] for p in points) - 18, min(p[1] for p in points) - 18
        w, h = max(p[0] for p in points) + 18 - x, max(p[1] for p in points) + 18 - y
        output.extend([
            '<section>',
            f'<h2>{row["stop"]} {escape(row["official"])}</h2>',
            f'<p dir="rtl">{escape(row["persian"])}</p>',
            f'<svg viewBox="{x:.2f} {y:.2f} {w:.2f} {h:.2f}">',
        ])
        for track_id, track in tracks.items():
            color = "#814591" if track_id in report["tracks"] else "#8892a5"
            commands = []
            previous = None
            for a, b in pairwise(track):
                if (max(a[0], b[0]) < x or min(a[0], b[0]) > x + w
                    or max(a[1], b[1]) < y or min(a[1], b[1]) > y + h):
                    continue
                if a != previous:
                    commands.append(f"M{a[0]:.2f},{a[1]:.2f}")
                commands.append(f"L{b[0]:.2f},{b[1]:.2f}")
                previous = b
            output.append(f'<path d="{"".join(commands)}" fill="none" stroke="{color}" stroke-width="2"/>')
        output.append(f'<rect x="{lx-2:.2f}" y="{ly-2:.2f}" width="4" height="4" '
                      f'transform="rotate(45 {lx:.2f} {ly:.2f})" fill="#c16b00"/>')
        for j, candidate in enumerate(candidates, 1):
            cx, cy = candidate["xy"]
            if candidate["dot"] == row["proposed"]:
                output.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="5" fill="none" stroke="#007a58"/>')
            output.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="2.2" fill="#172235"/>'
                          f'<text x="{cx+3:.2f}" y="{cy-3:.2f}" font-size="7">{j}</text>')
        output.append('</svg><ol>')
        for candidate in candidates:
            condition = "" if candidate["ordered_cost"] is not None else " · outside ordered assignment"
            output.append(f'<li><code>{escape(candidate["dot"])}</code> '
                          f'<small>track {candidate["track"]:.1f} · label {candidate["label"]:.1f}'
                          f'{condition}</small></li>')
        output.append('</ol></section>')
    return "\n".join(output + ['</main>\n'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("route")
    parser.add_argument("gtfs", type=Path)
    parser.add_argument("--axis", nargs="+", required=True,
                        help="Connected SVG track IDs in traversal order, prefix reversed IDs with ~")
    parser.add_argument("--tracks", nargs="+", help="SVG IDs for tracks eligible for this service")
    parser.add_argument("--track-limit", type=float, default=12, help="Maximum track distance in SVG units")
    parser.add_argument("--label-limit", type=float, default=110, help="Maximum label distance in SVG units")
    parser.add_argument("--context", nargs="+", default=[], help="Other SVG tracks to draw")
    parser.add_argument("--segment", nargs=2, metavar=("FIRST", "LAST"),
                        help="Inclusive catalog range for a branch or disconnected shuttle")
    parser.add_argument("--sheet-stops", nargs="+", help="Limit the visual sheet to these station IDs")
    parser.add_argument("--sheet", type=Path)
    parser.add_argument("--crosswalk", type=Path, default=ROOT / "station-dot-crosswalk.js")
    args = parser.parse_args()
    catalog = read_object((ROOT / "station-catalog.js").read_text(), "const sequences=")
    if args.route not in catalog:
        parser.error(f"unknown route {args.route}")
    ids = catalog[args.route].split()
    if args.segment:
        first, last = args.segment
        if first not in ids or last not in ids or ids.index(first) >= ids.index(last):
            parser.error("--segment must be in catalog order")
        ids = ids[ids.index(first):ids.index(last) + 1]
    if set(args.sheet_stops or []) - set(ids):
        parser.error("--sheet-stops must belong to the selected catalog range")
    crosswalk = read_object(args.crosswalk.read_text(),
                            "window.MetroStationDotCrosswalk=")
    feed, stops, patterns = scheduled_patterns(args.gtfs, args.route)
    if any(not stops.get(stop) for stop in ids):
        parser.error("GTFS is missing one or more catalog parents")
    target = tuple(ids)
    exact = sum(
        count for pattern, count in patterns.items()
        if any(pattern[i:i + len(target)] in (target, target[::-1])
               for i in range(len(pattern) - len(target) + 1))
    )
    axes = [key.removeprefix("~") for key in args.axis]
    eligible = args.tracks or axes
    dot_ids = {dot for entry in crosswalk.values()
               for dot in entry["dots"] + list(entry.get("anchors", {}).values())}
    data = geometry(list(dict.fromkeys(axes + eligible + args.context)),
                    sorted({crosswalk[stop]["label"] for stop in ids}), sorted(dot_ids))
    axis_points = []
    for key, direction in zip(axes, args.axis):
        points = data["tracks"][key]
        if direction.startswith("~"):
            points = points[::-1]
        if axis_points and math.dist(axis_points[-1], points[0]) > 2:
            parser.error(f"axis is disconnected before {key}; use a connected segment")
        axis_points.extend(points)
    tracks = [Track(data["tracks"][key]) for key in eligible]
    results = rank(ids, crosswalk, args.route, data, axis_points, tracks,
                   args.track_limit, args.label_limit)
    inventory = []
    for dot in sorted(data["circles"]):
        point = data["dots"][dot]
        distance = min(track.project(point)[0] for track in tracks)
        if distance <= 1.5:
            inventory.append({"dot": dot, "xy": point, "track_distance": round(distance, 2)})
    for row in results:
        row["official"] = stops.get(row["stop"], {}).get("stop_name", "")
    report = {
        "route": args.route, "feed": feed, "tracks": eligible, "axis": args.axis,
        "exact_trips": exact,
        "gtfs_patterns": [{"stops": pattern, "trips": count}
                          for pattern, count in sorted(patterns.items())],
        "stations": results, "near_track_circles": inventory,
    }
    if args.sheet:
        args.sheet.write_text(diagnostic(report, data["tracks"], args.sheet_stops), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
