#!/usr/bin/env python3
"""Audit the catalog against the MTA station CSV and static GTFS ZIP."""

import argparse
import csv
import io
import json
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
ROUTE_ALIASES = {"S": {"GS", "FS", "H"}, "SI": {"SI", "SIR"}}


def read_object(source, declaration):
    start = source.index(declaration) + len(declaration)
    return json.JSONDecoder().raw_decode(source[start:])[0]


def read_gtfs(path):
    with ZipFile(path) as archive:
        def rows(filename):
            with archive.open(filename + ".txt") as stream:
                yield from csv.DictReader(io.TextIOWrapper(stream, encoding="utf-8-sig"))

        dates = next(rows("feed_info"))
        stops = {row["stop_id"]: row for row in rows("stops")}
        trips = {row["trip_id"]: row["route_id"] for row in rows("trips")}
        service = defaultdict(set)
        for row in rows("stop_times"):
            stop = stops[row["stop_id"]]
            service[stop["parent_station"] or stop["stop_id"]].add(trips[row["trip_id"]])
    return dates, stops, service


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stations", type=Path, help="MTA Subway Stations CSV (39hk-dx4f)")
    parser.add_argument("gtfs", type=Path, help="Official MTA static subway GTFS ZIP")
    parser.add_argument("--catalog", type=Path, default=ROOT / "station-catalog.js")
    parser.add_argument("--crosswalk", type=Path, default=ROOT / "station-dot-crosswalk.js")
    parser.add_argument("--unresolved", type=Path, help="Write the unresolved glyph list as CSV")
    args = parser.parse_args()

    with args.stations.open(newline="", encoding="utf-8-sig") as stream:
        inventory = {row["gtfs_stop_id"]: row for row in csv.DictReader(stream)}
    dates, stops, service = read_gtfs(args.gtfs)
    source = args.catalog.read_text(encoding="utf-8")
    sequences = read_object(source, "const sequences=")
    bindings = read_object(source, "const bindings=")
    crosswalk = read_object(args.crosswalk.read_text(encoding="utf-8"), "window.MetroStationDotCrosswalk=")
    root = ET.parse(ROOT / "map.svg").getroot()
    nodes = {node.get("id"): node for node in root.iter() if node.get("id")}
    parents = {stop for sequence in sequences.values() for stop in sequence.split()}
    reviewed = set()
    unresolved = []
    errors = []
    exceptions = []
    labels = defaultdict(set)
    owners = defaultdict(set)
    preferred = defaultdict(set)
    for route, sequence in sequences.items():
        ids = sequence.split()
        inventory_route = "SIR" if route == "SI" else route
        if route != "S":
            for stop, row in inventory.items():
                if inventory_route in row["daytime_routes"].split() and stop not in ids:
                    exceptions.append(f"{route} {stop} absent from the catalog but listed in daytime inventory")
        for stop, count in Counter(ids).items():
            if count > 1:
                errors.append(f"{route} repeats {stop}")
            if route != "S" and inventory_route not in inventory.get(stop, {}).get("daytime_routes", "").split():
                exceptions.append(f"{route} {stop} outside the MTA daytime inventory")
            accepted_routes = ROUTE_ALIASES.get(route, {route})
            if not accepted_routes.intersection(service[stop]):
                exceptions.append(f"{route} {stop} absent from GTFS trip stop times")

    for stop in sorted(parents | crosswalk.keys()):
        row = inventory.get(stop)
        if not row or stops.get(stop, {}).get("location_type") != "1":
            errors.append(f"{stop} missing from the official inventories as a parent stop")
            continue
        if not all(stops.get(stop + direction, {}).get("parent_station") == stop for direction in "NS"):
            errors.append(f"{stop} missing a directional GTFS child")
        entry = crosswalk.get(stop, {})
        label = entry.get("label")
        dots = entry.get("dots", [])
        anchors = entry.get("anchors", {})
        node = nodes.get(label)
        if node is None or node.get("data-kind") not in {"major", "station"} or not node.get("aria-label"):
            errors.append(f"{stop} missing a Persian SVG station label")
        labels[label].add(stop)
        for dot in set(dots) | set(anchors.values()):
            if dot not in nodes or nodes[dot].tag.rsplit("}", 1)[-1] not in {"path", "circle", "ellipse"}:
                errors.append(f"{stop} missing candidate SVG glyph {dot}")
        if anchors or entry.get("reviewed"):
            reviewed.add(stop)
            confirmed = set(anchors.values()) if anchors else set(dots[:1])
            for dot in confirmed:
                owners[dot].add(stop)
            for route, dot in anchors.items():
                if route != "default" and stop not in sequences.get(route, "").split():
                    errors.append(f"{stop} has a {route} override outside its catalog sequence")
                if dot not in dots:
                    errors.append(f"{stop} confirmed glyph {dot} is missing from its candidate list")
        else:
            unresolved.append((stop, row["stop_name"], label, " ".join(dots)))
        if dots and (entry.get("preferred") or entry.get("reviewed")):
            preferred[dots[0]].add(stop)

    for suffix, ids in bindings.items():
        label = next((prefix + suffix for prefix in ("fa-g", "fa-path", "fa-") if prefix + suffix in nodes), None)
        labels[label].update(ids)
    for label, ids in labels.items():
        complexes = {inventory.get(stop, {}).get("complex_id") for stop in ids}
        if len(complexes) > 1:
            errors.append(f"{label} links different MTA complexes: {', '.join(sorted(ids))}")
    for dot, ids in owners.items():
        if len(ids) > 1:
            errors.append(f"{dot} has multiple confirmed parents: {', '.join(sorted(ids))}")
    for dot, ids in preferred.items():
        if len({inventory[stop]["complex_id"] for stop in ids if stop in inventory}) > 1:
            exceptions.append(f"{dot} preferred by unrelated stops: {', '.join(sorted(ids))}")

    if args.unresolved:
        with args.unresolved.open("w", newline="", encoding="utf-8") as output:
            writer = csv.writer(output)
            writer.writerow(("gtfs_stop_id", "mta_stop_name", "svg_label", "candidate_glyphs"))
            writer.writerows(unresolved)

    total = sum(len(v.split()) for v in sequences.values())
    entries_reviewed = sum(stop in reviewed for v in sequences.values() for stop in v.split())
    print(f'GTFS {dates["feed_version"]}, {dates["feed_start_date"]} to {dates["feed_end_date"]}')
    print(f"{total} route entries, {len(parents)} distinct parents, {len(sequences)} routes")
    print(f"Reviewed glyphs: {len(reviewed & parents)}/{len(parents)} parents, {entries_reviewed}/{total} entries")
    print(f"Unresolved glyphs: {len(unresolved)}")
    for stop in sorted(inventory.keys() - parents):
        print(f'Inventory-only station: {stop} {inventory[stop]["stop_name"]}')
    for message in sorted(exceptions):
        print(f"Review: {message}")
    for message in sorted(errors):
        print(f"Error: {message}")
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(main())
